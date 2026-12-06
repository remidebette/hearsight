"""A song's tab or score -> MIDI, one track per instrument: the song's reference.mid.

Guitar Pro tabs are exact transcriptions: every note with its string, fret and rhythm.
- .gp3/.gp4/.gp5 are read here (PyGuitarPro) and played out in time order: repeats and alternate
  endings expanded, tied notes merged into one, tempo changes from the mix table kept as a MIDI
  tempo map. Pitch = open string + fret (+ the track's transposition); drum tracks keep their GM
  drum notes on channel 10. Dead notes and rests are skipped. Limits: bends, slides and grace
  notes are written as the plain fretted note; D.S./coda directions are not followed.
- .gp (Guitar Pro 7+), .gpx (6), .mscz (MuseScore) and MusicXML go through MuseScore Studio's command line
  (`MuseScore4.exe -o out.mid in`, installed from MuseHub), which also plays out repeats.
- .ptb (Power Tab) becomes a Guitar Pro 5 file beside it (<name>_from_ptb.gp5, read as above, and found first from
  then on), through TuxGuitar 2.1.1's own Power Tab reader and GP5 writer, called by reflection from
  tools/ptb_convert/PtbToGp5.java (TuxGuitar's classes are built for Java 21, the class for 17: it is compiled once
  by a JDK's javac into data/tools/ptb_convert/ and run on TuxGuitar's own Java). TuxGuitar is a download you
  install (README, Setup). Its GP5 writer puts tracks past the fourth on one channel with one program (fingered
  bass): the notes are right, the sounds need setting for listening (hints.json "sounds").

Usage (main environment):
  uv run scripts/gp_to_midi.py my_song [--gp FILE | --ptb FILE] [--out FILE] [--tuxguitar DIR]
      reads the song's sheets/ (.gp5/.gp4/.gp3 first, then .gp/.mscz/.mxl/.musicxml, then .ptb),
      writes the song's reference.mid
"""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

import guitarpro
import mido

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight import songs  # noqa: E402
from hearsight.reference import gp_play_order, parse_gp  # noqa: E402

TPQ = guitarpro.Duration.quarterTime  # Guitar Pro ticks per quarter note (960)
OWN = ("*.gp5", "*.gp4", "*.gp3")
VIA_MUSESCORE = ("*.gp", "*.gpx", "*.mscz", "*.mxl", "*.musicxml")  # tabs before scores
MUSESCORE = Path(r"C:\Program Files\MuseScore 4\bin\MuseScore4.exe")
POWER_TAB = ("*.ptb",)   # last: converted to a .gp5 beside it, found first from then on
PTB_SOURCE = ROOT / "tools" / "ptb_convert" / "PtbToGp5.java"
PTB_BUILD = ROOT / "data" / "tools" / "ptb_convert"   # the compiled class: a build output
TUXGUITAR = ROOT / "data" / "tools" / "tuxguitar"     # TuxGuitar 2.1.1 unpacked here (README, Setup)


def convert(path):
    """-> mido.MidiFile with a tempo track and one track per Guitar Pro track."""
    song = parse_gp(path)
    order = gp_play_order(song.measureHeaders)
    # played start tick of each played measure (measures keep their written length)
    starts, t = [], 0
    for i in order:
        starts.append(t)
        t += song.measureHeaders[i].length
    tempos = {0: song.tempo}
    tracks = []
    for track in song.tracks:
        notes, open_ = [], {}  # open_: string -> index in notes, for ties
        tune = {s.number: s.value for s in track.strings}
        for pos, i in enumerate(order):
            measure = track.measures[i]
            offset = starts[pos] - measure.header.start
            for voice in measure.voices:
                for beat in voice.beats:
                    on = beat.start + offset
                    mix = beat.effect.mixTableChange
                    if mix and mix.tempo and mix.tempo.value > 0:
                        tempos[on] = mix.tempo.value
                    for note in beat.notes:
                        if note.type == guitarpro.NoteType.dead or note.type == guitarpro.NoteType.rest:
                            continue
                        if track.isPercussionTrack:
                            pitch = note.value
                        else:
                            pitch = tune[note.string] + note.value + track.offset
                        length = beat.duration.time
                        if note.type == guitarpro.NoteType.tie and note.string in open_:
                            j = open_[note.string]
                            notes[j][1] = on + length - notes[j][0]
                            continue
                        open_[note.string] = len(notes)
                        notes.append([on, length, pitch, note.velocity])
        tracks.append((track, notes))

    mid = mido.MidiFile(ticks_per_beat=TPQ)
    meta = mido.MidiTrack()
    last = 0
    for at, bpm in sorted(tempos.items()):
        meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm), time=at - last))
        last = at
    mid.tracks.append(meta)
    channel = 0
    for track, notes in tracks:
        if not notes:
            continue
        ch = 9 if track.isPercussionTrack else channel
        if not track.isPercussionTrack:
            channel = channel + 1 + (channel + 1 == 9)
        events = []
        for on, length, pitch, vel in notes:
            if 0 <= pitch < 128:
                events.append((on, 1, mido.Message("note_on", channel=ch, note=pitch, velocity=max(1, min(127, vel)))))
                events.append((on + max(1, length), 0, mido.Message("note_off", channel=ch, note=pitch, velocity=0)))
        mt = mido.MidiTrack()
        mt.append(mido.MetaMessage("track_name", name=track.name))
        if not track.isPercussionTrack:
            mt.append(mido.Message("program_change", channel=ch, program=track.channel.instrument))
        last = 0
        for at, _, msg in sorted(events, key=lambda e: (e[0], e[1])):
            mt.append(msg.copy(time=at - last))
            last = at
        mid.tracks.append(mt)
    return mid, song, order


def tuxguitar(home=None):
    """TuxGuitar's folder: `home`, else the one under data/tools/tuxguitar (or that folder itself) with its Power Tab
    plugin."""
    found = [Path(home)] if home else [p.parents[2] for p in sorted(TUXGUITAR.glob("**/share/plugins/tuxguitar-ptb.jar"))]
    if not found or not (found[0] / "share" / "plugins" / "tuxguitar-ptb.jar").exists():
        raise SystemExit(f"a .ptb needs TuxGuitar 2.1.1 unpacked in {TUXGUITAR} (README, Setup), or --tuxguitar DIR")
    return found[0]


def ptb_to_gp5(ptb, gp5, home=None):
    """A Power Tab file -> a Guitar Pro 5 file, through TuxGuitar (tools/ptb_convert/PtbToGp5.java, compiled into
    data/tools/ptb_convert/ when missing or older than its source)."""
    tg = tuxguitar(home)
    built = PTB_BUILD / "PtbToGp5.class"
    if not built.exists() or built.stat().st_mtime < PTB_SOURCE.stat().st_mtime:
        javac = shutil.which("javac") or (shutil.which(str(Path(os.environ["JAVA_HOME"]) / "bin" / "javac")) if os.environ.get("JAVA_HOME") else None)
        if javac is None:
            raise SystemExit(f"a .ptb needs a JDK's javac (17 or later, on the PATH or in JAVA_HOME) once, to build {PTB_SOURCE}")
        PTB_BUILD.mkdir(parents=True, exist_ok=True)
        subprocess.run([javac, "--release", "17", "-d", str(PTB_BUILD), str(PTB_SOURCE)], check=True)
    java = next((str(p) for p in (tg / "jre" / "bin" / "java.exe", tg / "jre" / "bin" / "java") if p.exists()), shutil.which("java"))
    if java is None:
        raise SystemExit(f"no Java to run TuxGuitar's classes: none in {tg / 'jre'}, none on the PATH (21 or later)")
    classes = os.pathsep.join([str(tg / "lib" / "*"), str(tg / "share" / "plugins" / "*"), str(PTB_BUILD)])
    subprocess.run([java, "-cp", classes, "PtbToGp5", str(ptb), str(gp5)], check=True, capture_output=True)
    return gp5


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("song", help="song name (songs/<song>/ in the private folder) or folder")
    ap.add_argument("--gp", type=Path, help="Guitar Pro file (default: the one in the song's sheets/)")
    ap.add_argument("--ptb", type=Path, help="Power Tab file: converted to <name>_from_ptb.gp5 beside it, then read")
    ap.add_argument("--tuxguitar", type=Path, help="TuxGuitar's folder, for a .ptb (default: under data/tools/tuxguitar)")
    ap.add_argument("--out", type=Path, help="MIDI to write (default: the song's reference.mid)")
    args = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    if args.gp and args.ptb:
        ap.error("--gp or --ptb, not both")
    folder = songs.folder(args.song)
    if folder is None:
        raise SystemExit(f"{args.song}: no such song folder")
    gp = args.gp or args.ptb or next((p for ext in OWN + VIA_MUSESCORE + POWER_TAB for p in sorted((folder / "sheets").glob(ext))), None)
    if gp is None:
        raise SystemExit(f"no Guitar Pro, MuseScore, MusicXML or Power Tab file in {folder / 'sheets'}")
    if gp.suffix.lower() == ".ptb":
        ptb, gp = gp, ptb_to_gp5(gp, gp.with_name(gp.stem + "_from_ptb.gp5"), args.tuxguitar)
        print(f"{ptb.name}: converted by TuxGuitar -> {gp.name}")
    out = args.out or folder / "reference.mid"
    if any(gp.match(ext) for ext in OWN):
        mid, song, order = convert(gp)
        mid.save(out)
        print(f"{gp.name}: {len(song.measureHeaders)} bars written, {len(order)} played, {song.tempo} bpm at the start, "
              f"{mid.length:.0f} s -> {out.name}")
    else:
        if not MUSESCORE.exists():
            raise SystemExit(f"{gp.suffix} needs MuseScore Studio ({MUSESCORE}); install it from MuseHub")
        subprocess.run([str(MUSESCORE), "-o", str(out), str(gp)], check=True, capture_output=True)
        mid = mido.MidiFile(out)
        print(f"{gp.name}: converted by MuseScore, {mid.length:.0f} s -> {out.name}")
    for track in mid.tracks:
        n = sum(1 for m in track if m.type == "note_on" and m.velocity > 0)
        if n:
            print(f"  {track.name:<24}{n:>6} notes")


if __name__ == "__main__":
    main()
