"""Run Google Magenta's MT3 (JAX / T5X) on audio files and write notes as JSON.

Runs in WSL, in the environment made by setup_wsl.sh:
  ~/mt3work/venv/bin/python run.py OUT_DIR AUDIO... [--model mt3|ismir2021] [--mode whole|window]
                                   [--hop 0.5] [--lookahead 0.25]
Paths are Linux paths (/mnt/c/...).

Inference follows the official Colab (InferenceModel). Modes:
  whole  : consecutive 2.048 s segments, as in the Colab
  window : the live-engine simulation, a 2.048 s window every `hop` seconds, keeping only
           notes whose onset lies in [t - lookahead - hop, t - lookahead)

Output per file: OUT_DIR/<stem>.json with notes [onset, offset, pitch, program, is_drum].
"""

import os

os.environ.setdefault("XLA_PYTHON_CLIENT_PREALLOCATE", "false")  # share the GPU with other runs
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")

import argparse  # noqa: E402
import functools  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import gin  # noqa: E402
import jax  # noqa: E402
import librosa  # noqa: E402
import numpy as np  # noqa: E402
import seqio  # noqa: E402
import t5  # noqa: E402
import t5x  # noqa: E402
import tensorflow.compat.v2 as tf  # noqa: E402

from mt3 import metrics_utils, models, network, note_sequences, preprocessors, spectrograms, vocabularies  # noqa: E402

tf.config.set_visible_devices([], "GPU")  # TensorFlow only feeds data; JAX gets the GPU

WORK = Path.home() / "mt3work"
SAMPLE_RATE = 16000


class InferenceModel:
    """Adapted from the MT3 Colab notebook."""

    def __init__(self, model_type="mt3", batch_size=8):
        if model_type == "ismir2021":  # piano only, with velocity
            num_velocity_bins = 127
            self.encoding_spec = note_sequences.NoteEncodingSpec
            self.inputs_length = 512
        else:  # multi-instrument
            num_velocity_bins = 1
            self.encoding_spec = note_sequences.NoteEncodingWithTiesSpec
            self.inputs_length = 256
        gin_files = [str(WORK / "mt3" / "mt3" / "gin" / "model.gin"), str(WORK / "mt3" / "mt3" / "gin" / f"{model_type}.gin")]
        self.batch_size = batch_size
        self.outputs_length = 1024
        self.sequence_length = {"inputs": self.inputs_length, "targets": self.outputs_length}
        self.partitioner = t5x.partitioning.PjitPartitioner(num_partitions=1)
        self.spectrogram_config = spectrograms.SpectrogramConfig()
        self.codec = vocabularies.build_codec(vocab_config=vocabularies.VocabularyConfig(num_velocity_bins=num_velocity_bins))
        self.vocabulary = vocabularies.vocabulary_from_codec(self.codec)
        self.output_features = {
            "inputs": seqio.ContinuousFeature(dtype=tf.float32, rank=2),
            "targets": seqio.Feature(vocabulary=self.vocabulary),
        }
        gin_bindings = [
            "from __gin__ import dynamic_registration",
            "from mt3 import vocabularies",
            "VOCAB_CONFIG=@vocabularies.VocabularyConfig()",
            "vocabularies.VocabularyConfig.num_velocity_bins=%NUM_VELOCITY_BINS",
        ]
        with gin.unlock_config():
            gin.parse_config_files_and_bindings(gin_files, gin_bindings, finalize_config=False)
        module = network.Transformer(config=gin.get_configurable(network.T5Config)())
        self.model = models.ContinuousInputsEncoderDecoderModel(
            module=module,
            input_vocabulary=self.output_features["inputs"].vocabulary,
            output_vocabulary=self.output_features["targets"].vocabulary,
            optimizer_def=t5x.adafactor.Adafactor(decay_rate=0.8, step_offset=0),
            input_depth=spectrograms.input_depth(self.spectrogram_config))
        self._restore(str(WORK / "checkpoints" / model_type))

    @property
    def window_samples(self):
        return self.inputs_length * self.spectrogram_config.hop_width

    def _restore(self, checkpoint_path):
        input_shapes = {"encoder_input_tokens": (self.batch_size, self.inputs_length),
                        "decoder_input_tokens": (self.batch_size, self.outputs_length)}
        init = t5x.utils.TrainStateInitializer(
            optimizer_def=self.model.optimizer_def, init_fn=self.model.get_initial_variables,
            input_shapes=input_shapes, partitioner=self.partitioner)
        restore_cfg = t5x.utils.RestoreCheckpointConfig(path=checkpoint_path, mode="specific", dtype="float32")
        axes = init.train_state_axes

        def predict(params, batch, decode_rng):
            return self.model.predict_batch_with_aux(params, batch, decoder_params={"decode_rng": None})

        self._predict_fn = self.partitioner.partition(
            predict, in_axis_resources=(axes.params, t5x.partitioning.PartitionSpec("data"), None),
            out_axis_resources=t5x.partitioning.PartitionSpec("data"))
        self._train_state = init.from_checkpoint_or_scratch([restore_cfg], init_rng=jax.random.PRNGKey(0))

    def _tokens(self, batch):
        prediction, _ = self._predict_fn(self._train_state.params, batch, jax.random.PRNGKey(0))
        return self.vocabulary.decode_tf(prediction).numpy()

    def _segments_dataset(self, segments, starts):
        """Equal-length audio segments -> preprocessed dataset, one example per segment."""
        fps = self.spectrogram_config.frames_per_second
        frames = np.stack([spectrograms.split_audio(s, self.spectrogram_config) for s in segments])
        times = np.stack([st + np.arange(self.inputs_length) / fps for st in starts])
        ds = tf.data.Dataset.from_tensor_slices({"inputs": frames, "input_times": times})
        ds = preprocessors.add_dummy_targets(ds)
        return preprocessors.compute_spectrograms(ds, spectrogram_config=self.spectrogram_config)

    def _predict(self, ds):
        model_ds = self.model.FEATURE_CONVERTER_CLS(pack=False)(ds, task_feature_lengths=self.sequence_length)
        model_ds = model_ds.batch(self.batch_size)
        tokens = []
        for batch in model_ds.as_numpy_iterator():
            n = len(batch["encoder_input_tokens"])
            if n < self.batch_size:  # keep a fixed shape: pad the last batch
                batch = {k: np.concatenate([v, np.repeat(v[-1:], self.batch_size - n, 0)]) for k, v in batch.items()}
            tokens += list(self._tokens(batch)[:n])
        preds = []
        for example, tok in zip(ds.as_numpy_iterator(), tokens):
            tok = np.array(tok, np.int32)
            if vocabularies.DECODED_EOS_ID in tok:
                tok = tok[:np.argmax(tok == vocabularies.DECODED_EOS_ID)]
            start = example["input_times"][0]
            start -= start % (1 / self.codec.steps_per_second)
            preds.append({"est_tokens": tok, "start_time": start, "raw_inputs": []})
        return preds

    def _to_notes(self, preds):
        ns = metrics_utils.event_predictions_to_ns(preds, codec=self.codec, encoding_spec=self.encoding_spec)["est_ns"]
        return [[n.start_time, n.end_time, n.pitch, -1 if n.is_drum else n.program, bool(n.is_drum)] for n in ns.notes]

    def whole(self, audio):
        w = self.window_samples
        n = int(np.ceil(len(audio) / w))
        padded = np.pad(audio, (0, n * w - len(audio)))
        segments = [padded[i * w:(i + 1) * w] for i in range(n)]
        return self._to_notes(self._predict(self._segments_dataset(segments, [i * w / SAMPLE_RATE for i in range(n)])))

    def window(self, audio, hop_s, look_s):
        w = self.window_samples
        hop, look = round(hop_s * SAMPLE_RATE), round(look_s * SAMPLE_RATE)
        ext = np.concatenate([np.zeros(w), audio, np.zeros(look + 2 * hop)]).astype(np.float32)
        times = list(range(hop, len(audio) + look + 2 * hop, hop))
        kept = []
        chunk = 64 * self.batch_size  # bounded memory for long files
        for c in range(0, len(times), chunk):
            ts = times[c:c + chunk]
            # Decode each window from time 0 and shift (the first windows start before 0)
            preds = self._predict(self._segments_dataset([ext[t:t + w] for t in ts], [0.0] * len(ts)))
            for t, pred in zip(ts, preds):
                start = (t - w) / SAMPLE_RATE
                lo, hi = (t - look - hop) / SAMPLE_RATE, (t - look) / SAMPLE_RATE
                kept += [[on + start, off + start, *rest] for on, off, *rest in self._to_notes([pred])
                         if lo <= on + start < hi]
        return kept

    def time_one_batch(self, runs=5):
        w = self.window_samples
        segs = [np.random.randn(w).astype(np.float32) * 0.05 for _ in range(self.batch_size)]
        ds = self._segments_dataset(segs, [0.0] * self.batch_size)
        self._predict(ds)
        ts = []
        for _ in range(runs):
            t0 = time.perf_counter()
            self._predict(ds)
            ts.append((time.perf_counter() - t0) * 1000)
        return float(np.median(ts))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("audio", type=Path, nargs="+")
    ap.add_argument("--model", choices=["mt3", "ismir2021"], default="mt3")
    ap.add_argument("--mode", choices=["whole", "window"], default="whole")
    ap.add_argument("--hop", type=float, default=0.5)
    ap.add_argument("--lookahead", type=float, default=0.25)
    ap.add_argument("--batch", type=int, default=8)
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    print("JAX devices:", jax.devices(), flush=True)
    model = InferenceModel(args.model, batch_size=args.batch)
    single = InferenceModel(args.model, batch_size=1)
    ms1 = single.time_one_batch()
    msb = model.time_one_batch()
    del single
    print(f"one {model.window_samples / SAMPLE_RATE:.3f} s window: {ms1:.0f} ms alone, "
          f"{msb / args.batch:.0f} ms each in a batch of {args.batch}", flush=True)

    for path in args.audio:
        audio, _ = librosa.load(str(path), sr=SAMPLE_RATE, mono=True)
        t0 = time.perf_counter()
        notes = model.whole(audio) if args.mode == "whole" else model.window(audio, args.hop, args.lookahead)
        elapsed = time.perf_counter() - t0
        result = {
            "model": args.model, "mode": args.mode, "file": str(path), "hop": args.hop,
            "lookahead": args.lookahead, "window": model.window_samples / SAMPLE_RATE,
            "infer_ms_per_window": ms1, "seconds": elapsed, "notes": notes,
        }
        (args.out_dir / f"{path.stem}.json").write_text(json.dumps(result))
        print(f"{path.name}: {len(notes)} notes in {elapsed:.1f} s", flush=True)


if __name__ == "__main__":
    main()
