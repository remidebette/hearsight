"""BTC and Beat This! in Google's LiteRT format (.tflite), for native Android runtimes: LiteRT on the
CPU (XNNPACK), the GPU (its OpenCL delegate, which computes in 16 bits by default) and the NPU
(NNAPI). Converted from PyTorch by litert-torch (Google's converter, formerly ai-edge-torch;
onnx2tf, from the ONNX files, transposes BTC's attention mask as if it were an image and fails).
Each is checked against PyTorch on a random input.

Runs in WSL, in a venv with litert-torch, CPU PyTorch, beat-this, rotary-embedding-torch, einops,
pyyaml and numpy<2.2 (~/phonework/aet):
  ~/phonework/aet/bin/python phone/to_tflite.py REPO BEAT_THIS_CKPT
    REPO: the checkout holding models/band/btc and data/ (WSL path)
    BEAT_THIS_CKPT: beat_this-final0.ckpt (torch hub's cache on Windows, as a WSL path)
Writes REPO/data/phone/btc_large.tflite and beat_this_final0.tflite.
"""

import sys
from pathlib import Path

import litert_torch
import numpy as np
import torch
import yaml

for _name, _type in (("float", float), ("int", int), ("bool", bool)):  # BTC (2019) uses aliases NumPy 2 removed
    if not hasattr(np, _name):
        setattr(np, _name, _type)


class BTCLogits(torch.nn.Module):  # as in phone/export.py
    def __init__(self, model):
        super().__init__()
        self.model = model

    def forward(self, feats):
        out, _ = self.model.self_attn_layers(feats)
        return self.model.output_layer.output_projection(out)


class BeatLogits(torch.nn.Module):
    def __init__(self, model):
        super().__init__()
        self.model = model

    def forward(self, spect):
        out = self.model(spect)
        return out["beat"], out["downbeat"]


def btc(repo):
    sys.path.insert(0, str(repo / "models" / "band" / "btc"))
    from btc_model import BTC_model
    from utils.hparams import HParams
    with open(repo / "models" / "band" / "btc" / "run_config.yaml") as f:
        config = HParams(**yaml.safe_load(f))
    config.model["num_chords"] = 170
    model = BTC_model(config=config.model).eval()
    state = torch.load(repo / "models" / "band" / "btc" / "test" / "btc_model_large_voca.pt", map_location="cpu", weights_only=False)
    model.load_state_dict(state["model"])
    # BTC keeps its position signal and attention mask as plain tensors and casts them with
    # `.type_as(x.data)`, which torch.export can't trace: the masks become buffers, and the two
    # forwards that use them are the same computations without the casts (both are float32)
    for m in model.modules():
        for attr in ("timing_signal", "bias_mask"):
            v = m.__dict__.get(attr)
            if isinstance(v, torch.Tensor):
                del m.__dict__[attr]
                m.register_buffer(attr, v, persistent=False)
    type(model.self_attn_layers).forward = _layers_forward
    for m in model.modules():
        if type(m).__name__ == "MultiHeadAttention":
            type(m).forward = _attention_forward
    return BTCLogits(model).eval(), torch.randn(1, 108, 144)


def _layers_forward(self, inputs):  # btc_model.bi_directional_self_attention_layers.forward
    x = self.embedding_proj(self.input_dropout(inputs))
    x = x + self.timing_signal[:, :inputs.shape[1], :]
    y, weights_list = self.self_attn_layers((x, []))
    return self.layer_norm(y), weights_list


def _attention_forward(self, queries, keys, values):  # utils.transformer_modules.MultiHeadAttention.forward
    queries = self._split_heads(self.query_linear(queries)) * self.query_scale
    keys = self._split_heads(self.key_linear(keys))
    values = self._split_heads(self.value_linear(values))
    logits = torch.matmul(queries, keys.permute(0, 1, 3, 2))
    if self.bias_mask is not None:
        logits = logits + self.bias_mask[:, :, :logits.shape[-2], :logits.shape[-1]]
    weights = self.dropout(torch.nn.functional.softmax(logits, dim=-1))
    outputs = self.output_linear(self._merge_heads(torch.matmul(weights, values)))
    return (outputs, weights) if self.attention_map is True else outputs


def beat_this(ckpt):
    # Beat This! and its rotary embeddings turn autocast off around some steps; torch.export can't
    # convert autocast regions, and on the CPU in float32 they change nothing: they are removed
    import rotary_embedding_torch.rotary_embedding_torch as rot
    for owner, name in ((rot, "apply_rotary_emb"), (rot.RotaryEmbedding, "forward")):
        f = getattr(owner, name)
        setattr(owner, name, getattr(f, "__wrapped__", f))
    torch.amp.is_autocast_available = lambda device_type: False
    from beat_this.inference import load_model
    return BeatLogits(load_model(str(ckpt), "cpu")).eval(), torch.randn(1, 501, 128)


def main():
    repo, ckpt = Path(sys.argv[1]), Path(sys.argv[2])
    out = repo / "data" / "phone"
    for name, (module, x) in (("btc_large", btc(repo)), ("beat_this_final0", beat_this(ckpt))):
        # Beat This!'s einops calls only export through torch.export's strict (Dynamo) tracing
        edge = litert_torch.convert(module, (x,), strict_export=True)
        path = out / f"{name}.tflite"
        edge.export(str(path))
        with torch.no_grad():
            want = module(x)
        want = want if isinstance(want, tuple) else (want,)
        got = edge(x)
        got = got if isinstance(got, tuple) else (got,)
        err = max(float(np.abs(np.asarray(g) - w.numpy()).max()) for g, w in zip(got, want))
        agree = ""
        if name == "btc_large":
            agree = f", same chord on {100 * np.mean(np.asarray(got[0]).argmax(-1) == want[0].numpy().argmax(-1)):.1f}% of frames"
        print(f"{path.name}: {path.stat().st_size / 1e6:.1f} MB, max |diff| vs PyTorch {err:.2e}{agree}", flush=True)


if __name__ == "__main__":
    main()
