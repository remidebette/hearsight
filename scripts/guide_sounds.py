"""The guides' instrument sounds as small files, for a guide published where it cannot fetch them itself.

The guides (docs/start.html and the other tabs of the journey, docs/layouts.html) play their chords through
docs/guide_sound.js, on recorded instruments, the samples the live page uses:
Fluid R3 GM (CC BY 3.0), pre-rendered one mp3 per note by gleitz/midi-js-soundfonts. Opened from the
repository, a page fetches an instrument from that site the first time it must sound (2 to 3 MB) and the
browser keeps it. A page published as a hosted artifact may not fetch other sites: there the page first
looks for `sounds/<name>.js` beside itself, and this script builds those files, cut down to the notes the
pages play: C2 to G5 by default (the older guides play their bass from C2). The single-file guides
(scripts/build_guides.mjs, `npm run guides`) copy them from out/guide_sounds/ to sounds/ beside themselves: they stay
separate files, 2.1 to 2.9 MB each, rather than inside each guide, which would then carry all of them on opening.

Each source file is a script setting MIDI.Soundfont.<instrument> = {"A0": "data:audio/mp3;base64,...", ...}:
it is read as JSON, never run, and every note kept is checked to be base64 of an mp3. The files are fetched
once into data/soundfonts/ (ignored by git). A file written here sets
GUIDE_SOUNDS[name] = {midi note: base64 mp3}; nothing of it is committed.

Usage:
  uv run scripts/guide_sounds.py                      # piano, electric piano, strings, trumpet, clean guitar -> out/guide_sounds/
  uv run scripts/guide_sounds.py --low 21 --high 108  # the notes kept, the default (MIDI numbers; C4 = 60)
  uv run scripts/guide_sounds.py --out DIR --sounds piano
"""

import argparse
import base64
import json
import re
import sys
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://gleitz.github.io/midi-js-soundfonts/FluidR3_GM/"
KEPT = ROOT / "data" / "soundfonts"
# The page's name for a sound -> its General MIDI instrument in the soundfont (as in hearsight/webui/index.html); the
# gritty guitar plays the clean one's file (docs/guide_sound.js, CUTS)
SOUNDS = {"piano": "acoustic_grand_piano", "epiano": "electric_piano_1", "strings": "string_ensemble_1",
          "trumpet": "trumpet", "clean": "electric_guitar_clean"}
# The soundfont's note names: flats, 12 to the octave, C4 = MIDI note 60
NAMES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]
PREFIX = "data:audio/mp3;base64,"


def source(instrument: str) -> str:
    """The soundfont's file for an instrument, fetched the first time and kept in data/soundfonts/."""
    path = KEPT / f"{instrument}-mp3.js"
    if not path.exists():
        url = f"{SITE}{instrument}-mp3.js"
        print(f"fetching {url}")
        KEPT.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(url, timeout=60) as r:
            path.write_bytes(r.read())
    return path.read_text(encoding="utf-8")


def table(text: str) -> dict[str, str]:
    """{note name: data URI} of a soundfont file, read as JSON (a trailing comma isn't JSON)."""
    at = text.index("MIDI.Soundfont.")
    body = text[text.index("{", at): text.rindex("}") + 1]
    notes: dict[str, str] = json.loads(re.sub(r",\s*}$", "}", body))
    return notes


def cut(notes: dict[str, str], low: int, high: int) -> dict[int, str]:
    """{midi: base64 mp3} for the notes low..high the soundfont has (a missing one is left out: the player plays it on
    the nearest one, retuned), each checked to decode to an mp3."""
    kept = {}
    for midi in range(low, high + 1):
        uri = notes.get(NAMES[midi % len(NAMES)] + str(midi // len(NAMES) - 1))
        if uri is None:
            continue
        if not uri.startswith(PREFIX):
            raise ValueError(f"note {midi}: not an mp3 data URI")
        data = uri[len(PREFIX):]
        raw = base64.b64decode(data, validate=True)
        if not (raw[:3] == b"ID3" or (raw[0] == 0xFF and raw[1] & 0xE0 == 0xE0)):
            raise ValueError(f"note {midi}: not an mp3")
        kept[midi] = data
    return kept


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=ROOT / "out" / "guide_sounds")
    # the whole soundfont (A0 to C8), for the game's moved grid; the pages decode 36 to 79 when they load
    # (docs/guide_sound.js KEPT), and the player plays a note up to an octave past either end on the nearest one, retuned
    ap.add_argument("--low", type=int, default=21)
    ap.add_argument("--high", type=int, default=108)
    ap.add_argument("--sounds", nargs="+", choices=sorted(SOUNDS), default=sorted(SOUNDS))
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for name in args.sounds:
        notes = cut(table(source(SOUNDS[name])), args.low, args.high)
        text = (f"// {SOUNDS[name]}: Fluid R3 GM soundfont (CC BY 3.0), pre-rendered by gleitz/midi-js-soundfonts; "
                f"MIDI notes {args.low} to {args.high}\n"
                "window.GUIDE_SOUNDS = window.GUIDE_SOUNDS || {};\n"
                f"window.GUIDE_SOUNDS[{json.dumps(name)}] = {json.dumps(notes, separators=(',', ':'))};\n")
        path = args.out / f"{name}.js"
        path.write_text(text, encoding="utf-8", newline="\n")
        print(f"{name}: {len(notes)} notes ({min(notes)} to {max(notes)}), {len(text) // 1024} KB -> {path}")


if __name__ == "__main__":
    main()
