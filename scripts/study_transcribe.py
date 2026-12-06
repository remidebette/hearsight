"""Study mode's raw material: a recording transcribed by MuScriptor into a MIDI file, one track per
instrument, and read by SheetSage2 for its key, beats, sections and chords.

For songs with no tab or score. The best notes measured (PLAN.md, "Models considered"), in about
half the song's length on the GPU: study mode, not live. MuScriptor also
tracks the beats, so the MIDI follows the recording's tempo, and scripts/study_report.py --transcribed
makes the page. A transcription has wrong and missing notes: it is a draft to learn from, not a
reference to score other models against. MuScriptor's weights are CC BY-NC (see models/muscriptor/run.py).

The page's key, beats, sections and chords come from the audio, not the transcribed notes: SheetSage2 is
the best measured on them (PLAN.md, "Models considered") and takes under a tenth of the song's length. It
has its own environment (models/sheetsage2/run.py) and runs here before MuScriptor takes the GPU.

Usage:
  uv run --project models/muscriptor scripts/study_transcribe.py my_song [...] [--size large] [--out DIR]
SONG is a song name (<private>/songs/SONG/capture.wav, hearsight/songs.py) or an audio file. Writes NAME.mid,
NAME.lead.json and SheetSage2's NAME/ folder; what exists is kept unless --force. MIDI has no pickup bar, so
MuScriptor starts the file on a bar line up to a bar before the recording, and every note comes that
much later than in the recording: `lead` in NAME.lead.json, in seconds.
"""

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

from muscriptor import TranscriptionModel
from muscriptor.utils.midi import ExportOptions, timeline_for

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight import paths, songs  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("songs", nargs="+")
    ap.add_argument("--size", default="large", choices=["small", "medium", "large"])
    ap.add_argument("--out", type=Path, default=paths.OUT / "study" / "transcribed")
    ap.add_argument("--force", action="store_true", help="transcribe again even if the MIDI exists")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    args.out.mkdir(parents=True, exist_ok=True)
    audio = {}
    for song in args.songs:
        path = Path(song) if Path(song).exists() else songs.file(song, "capture.wav")
        audio[path.stem if Path(song).exists() else song] = path
    unread = [name for name in audio if args.force or not (args.out / name / "chord.lab").exists()]
    if unread:
        run = ROOT / "models" / "sheetsage2"
        subprocess.run(["uv", "run", "--project", str(run), str(run / "run.py"), str(args.out), *(str(audio[n]) for n in unread),
                        "--names", *unread], check=True)
    model = None
    for name, path in audio.items():
        out = args.out / f"{name}.mid"
        if args.force or not out.exists():
            # Half-precision weights: about 1.5 times faster on CUDA than the package's default, notes as good
            # but not the same ones (PLAN.md, "MuScriptor large, made faster").
            model = model or TranscriptionModel.load_model(args.size, dtype="float16")
            t0 = time.perf_counter()
            midi, grid = model.transcribe_and_postprocess(str(path), export=ExportOptions(tempo_map=True))
            out.write_bytes(midi)
            lead = -float(timeline_for(grid, -grid.onset_delay).seconds_at(0)) if grid else 0.0
            (args.out / f"{name}.lead.json").write_text(json.dumps({"lead": lead}))
            print(f"{name}: {time.perf_counter() - t0:.0f} s, {'beats tracked' if grid else 'no beats found'}, MIDI {lead:.2f} s later", flush=True)


if __name__ == "__main__":
    main()
