"""MIDI tracks rendered with the study page's recorded instruments, for listening files (timed_score.py --listen).

The page plays notes with pre-rendered General MIDI samples, one mp3 per note from A0 to C8
(gleitz/midi-js-soundfonts: Fluid R3 GM, CC BY 3.0, and Musyng Kite, CC BY-SA 3.0). The same files are used
here, with the page's choices: Fluid's piano for the keys (its electric piano for programs 4-5), Musyng Kite
for every other track at its own program, and the page's default for a track whose program doesn't fit its
family (a bass tab saved as piano plays a finger bass). Each note is its sample from the onset, held to the
note's end, then faded in SAMPLE_FADE, at the page's loudness for its velocity. A note held past its sample (3.1 s)
loops the sample's second half, crossfaded (a held string chord; a piano's loop is its quiet tail). Drums aren't sampled (the
page doesn't play them): callers render them apart.

Each instrument is fetched once (2 to 3 MB) into data/sounds/gleitz/ and its notes decoded once (ffmpeg).

Usage (a check: renders a MIDI's pitched tracks to a wav):
  uv run scripts/sampled_render.py <private>/songs/my_song/timed.mid <private>/out/listen/my_song.samples.wav
"""

import base64
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight import reference  # noqa: E402

SOUNDFONTS = {"fluid": "https://gleitz.github.io/midi-js-soundfonts/FluidR3_GM/",
              "musyng": "https://gleitz.github.io/midi-js-soundfonts/MusyngKite/"}
CACHE = ROOT / "data" / "sounds" / "gleitz"
SR = 44100
SAMPLE_LEVEL = 0.5      # the page's: a sample's level before the velocity
SAMPLE_FADE = 0.2       # s: the fade at the note's end (samples ring for seconds)
LOOP_FADE = 0.1         # s: the crossfade where a held note's loop starts again
DEFAULT = {"bass": ("musyng", "electric_bass_finger"), "guitar": ("musyng", "electric_guitar_clean"),
           "voice": ("musyng", "choir_aahs")}      # the page's first choice for these families
LETTERS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def names():
    """The 128 General MIDI instrument file names, by program."""
    f = CACHE / "names.json"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(urllib.request.urlopen(SOUNDFONTS["musyng"] + "names.json").read())
    return json.loads(f.read_text())


def instrument(prog, name, exact=False):
    """(soundfont, file) for a track, as the page would play it; exact: its program's own sound, whatever its family."""
    if exact and prog is not None:
        return "musyng", names()[prog]
    fam = reference.family(prog, name)
    if fam == "piano" or prog is None:
        return "fluid", "electric_piano_1" if prog in (4, 5) else "acoustic_grand_piano"
    want = {"bass": range(32, 40), "guitar": range(24, 32), "voice": range(52, 55)}.get(fam)
    if want is not None and prog not in want:
        return DEFAULT[fam]
    return "musyng", names()[prog]


def pitch_of(note_name):
    """"Bb4" -> 70 (C4 = 60, flats as the files name them)."""
    letter, rest = note_name[0], note_name[1:]
    flat = rest.startswith("b")
    return 12 * (int(rest[1:] if flat else rest) + 1) + LETTERS[letter] - flat


def samples(sf, file):
    """{pitch: mono float32 at SR} of one instrument, fetched and decoded once."""
    npz = CACHE / sf / f"{file}.npz"
    if npz.exists():
        with np.load(npz) as z:
            return {int(k): z[k].astype(np.float32) for k in z.files}
    js = CACHE / sf / f"{file}-mp3.js"
    if not js.exists():
        js.parent.mkdir(parents=True, exist_ok=True)
        js.write_bytes(urllib.request.urlopen(f"{SOUNDFONTS[sf]}{file}-mp3.js").read())
    text = js.read_text(encoding="utf-8")     # MIDI.Soundfont.x = {"A0": "data:audio/mp3;base64,...", ...}: read, not run
    out = {}
    for key, b64 in re.findall(r'"([A-G]b?-?\d)"\s*:\s*"data:audio/mp3;base64,([^"]+)"', text):
        mp3 = base64.b64decode(b64)
        pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "pipe:0", "-f", "f32le", "-ac", "1", "-ar", str(SR),
                              "pipe:1"], input=mp3, capture_output=True, check=True).stdout
        out[pitch_of(key)] = np.frombuffer(pcm, np.float32)
    np.savez_compressed(npz, **{str(k): v.astype(np.float16) for k, v in out.items()})   # half floats: enough to listen
    return out


def held(s, n):
    """A sample made n long: past its end, its second half again and again, crossfaded over LOOP_FADE."""
    x, loop = min(int(LOOP_FADE * SR), len(s) // 4), s[len(s) // 2:]
    ramp = np.linspace(0, 1, x, dtype=np.float32)
    out = s
    while len(out) < n:
        out = np.concatenate([out[:-x], out[-x:] * (1 - ramp) + loop[:x] * ramp, loop[x:]])
    return out[:n]


def render(tracks, length, exact=False, ring=0.0, gains=None):
    """Mono float32 at SR, `length` seconds, of the pitched tracks [(name, program, [(on s, off s, pitch, velocity)])];
    tracks named drums are left out. exact: each track (or those named in a set) on its program's own sound (instrument); ring: seconds each
    note sounds at least before its fade (a pluck rings on past a short written note); gains: {track name: dB}."""
    gains = gains or {}
    mix = np.zeros(int(length * SR) + 1, np.float32)
    for name, prog, notes in tracks:
        if "drums" in name.lower():
            continue
        bank = samples(*instrument(prog, name, exact if isinstance(exact, bool) else name in exact))
        gain = 10 ** (gains.get(name, 0.0) / 20)
        for a, b, p, v in notes:
            s = bank.get(p)
            if s is None or a >= length:
                continue
            hold, fade = int(max(b - a, ring, 0.0) * SR), int(SAMPLE_FADE * SR)
            n = min(hold + fade, len(mix) - int(a * SR))
            s = held(s, n) if n > len(s) else s
            env = np.ones(n, np.float32)
            if n > hold:
                env[hold:] = np.linspace(1, 0, n - hold, dtype=np.float32)[: n - hold]
            level = gain * SAMPLE_LEVEL * 0.15 * (0.4 + 0.6 * min(1.0, (v or 90) / 110))   # the page's notePeak
            i = int(a * SR)
            mix[i:i + n] += level * s[:n] * env
    return mix


def main():
    import soundfile as sf
    sys.stdout.reconfigure(encoding="utf-8")
    sys.path.insert(0, str(ROOT / "scripts"))
    import timed_score
    tracks = timed_score.read_tracks(Path(sys.argv[1]))
    end = max(n[1] for _, _, ns in tracks for n in ns) + 1
    for name, prog, _ in tracks:
        print(f"{name:24s} program {prog}  ->  {'/'.join(instrument(prog, name)) if 'drums' not in name.lower() else 'drums (not sampled)'}")
    sf.write(sys.argv[2], render(tracks, end), SR)


if __name__ == "__main__":
    main()
