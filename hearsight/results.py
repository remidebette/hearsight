"""The results store: every measurement the test scripts make, kept in one place to compare runs.

Files in results/ of the private folder (`HEARSIGHT_PRIVATE`, default `data/`: hearsight/paths.py): they hold
the real-song results, so they are committed to the private repository only, never to Hearsight:

  results.jsonl.gz   one measurement per line, gzipped at rest (289,000 rows: 105 MB plain, 2 MB gzipped, under
                     GitHub's file limit). Each record() call appends its rows as one more gzip member; a file
                     of several members reads as one (load()). Read it by hand with gzip.open(path, "rt"):
      {"date", "commit", "label", "set", "song", "mode", "area", "metric", "value", "n",
       "tempo", "options", "reference", "tool"}
    label      the run: "current" for scripts/scorecard.py's full run, or an experiment's tag
    set        the test material: "maestro" (real piano), "rendered" (solo instruments from real
               performances), "progressions" (chord_test), "band-rendered" (render_band.py),
               "reference-midi" (the songs' MIDIs as perfect notes), "reference-render" (those
               MIDIs rendered to audio), "real" (the captures)
    song       a song or piece, or "*" for the set as a whole
    mode       "keys" (piano model + Analyzer), "band" (band models), "logic" (the Analyzer on
               perfect notes), or a model name for note tests
    area       "notes", "chords", "key", "tempo", "beats", "loops", "display", "delay"
    metric     the score's name in its tool (root, triad, f1, beat_f, tempo_right, lines_per_change...),
               a share in 0-1 or seconds
    tempo      "auto" or "given" (the tempo set by the user)
    reference  what it is scored against: "midi", "chart", "sections", "score", "score names",
               "score notes", "labels", "labels unsure", "answer key"...
    code       the hash of the engine's files by stage (engine()): a score made with another
               hash is stale. Rescoring old dumps after a scorer change keeps their code:
               BAND_DUMPS names the folder holding them (BAND_DUMPS_RENDERED for the rendered songs': its
               <song>.json in place of <private>/out/reference_render/<song>/band.json, e.g. a replay with another
               option), SCORED_CODE (JSON) the code they were made with
    options    how the scored run was made; BAND_ARGS (environment) adds options to every band-mode
               run the scorers start (band_live(), e.g. "--wsl"), and band rows then carry them
               here. The dumps keep their names

  experiments.jsonl  one change tried per line, with its measured effect:
      {"date", "title", "area", "mode", "set", "metric", "before", "after", "kept", "note", "source"}

  gaps.json  what a run couldn't score and why: {"<set>/<song>": reason}

Saved outputs (band mode's dumps and notes, renders, keys mode's logs) carry a note of what made them,
<output>.made: their program's code (fingerprint(): the file and every repository file it imports), their
input files, their options (stamp()). keep() reuses one only when all three are today's when the battery
runs with REMAKE=changed (scorecard.py run's default), and retires the others to before/<time>/.

Labels: a run under "baseline-..." or "current" is official: what `scorecard.py show` shows, with
the backfill "plan" under it. Any other label (a change being tried, "try-...") stays apart until
asked for or compared.

    from hearsight import results
    results.record(label, rows)          # rows: dicts with the fields above (date and commit added)

Standard library only: imported from every model environment.
"""

import gzip
import hashlib
import json
import os
import statistics
import subprocess
import time
from pathlib import Path

from hearsight import paths

ROOT = Path(__file__).resolve().parent.parent
FOLDER = paths.RESULTS
RESULTS = FOLDER / "results.jsonl.gz"
EXPERIMENTS = FOLDER / "experiments.jsonl"
GAPS = FOLDER / "gaps.json"
FIELDS = ("set", "song", "mode", "area", "metric", "value", "n", "tempo", "options", "reference", "tool")


def commit():
    """The code's commit, with "+" when the working tree has changes."""
    try:
        head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT,
                               capture_output=True, text=True).stdout.strip()
        return head + ("+" if dirty else "")
    except OSError:
        return None


# ---------- the code behind a score or a saved output ----------
# What each stage of the engine starts from; a score is stale when its stage's code changed. The stage's code is these
# files and every file of the repository they import (code_files): a file a stage comes to import counts by itself.
# The lock files stand for the packages (torch, the models' libraries).
STAGES = {"notes": ("scripts/live_piano.py", "hearsight/live_piano.py", "models/band/notes.py", "models/band/piano_notes.py",
                    "uv.lock", "models/band/uv.lock"),
          "chords": ("hearsight/analysis.py",),
          "band": ("models/band/live.py", "models/band/uv.lock")}
# What makes each kind of saved output the scorers reuse (keep()): its program and what that imports
PRODUCERS = {"band": STAGES["band"],                                         # band mode's dump (live.py --dump)
             "keys": ("scripts/live_piano.py", "uv.lock"),                    # keys mode's note log (live_piano.py --log)
             "render": ("scripts/render_band.py", "uv.lock"),                 # a reference MIDI as audio (FluidSynth)
             "band-notes": ("scripts/notes_compare.py", "models/band/notes.py", "models/band/uv.lock")}  # band mode's notes
SEARCH = ("models/band", "scripts")  # the folders scripts put on sys.path: what they import there by bare name


def _imported(name, here):
    """The repository file a module name imported from a file in `here` is, as a list (empty: not ours)."""
    parts = name.split(".")
    if parts[0] == "hearsight":
        base = ROOT.joinpath(*parts)
        return [p for p in (base.with_suffix(".py"), base / "__init__.py", ROOT / "hearsight" / "__init__.py") if p.exists()]
    if len(parts) == 1:
        for d in (here, *(ROOT / s for s in SEARCH)):
            if (d / f"{name}.py").exists():
                return [d / f"{name}.py"]
    return []


def code_files(*entries):
    """The repository's files behind `entries` (paths from the root): them and every Python file they import from the
    repository, transitively (hearsight.*, and bare module names beside the importer or in SEARCH), and the scripts
    started by file name beside them (a worker such as "notes_worker.py"). Imports inside functions count; a module
    built from a string or loaded from another folder by path does not, nor does third-party code (models/band/btc,
    the packages: the lock files in the entries stand for them)."""
    import ast
    seen, todo = set(), [ROOT / e for e in entries]
    while todo:
        f = todo.pop()
        if f in seen or not f.exists():
            continue
        seen.add(f)
        if f.suffix != ".py":
            continue
        for node in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                todo += [p for a in node.names for p in _imported(a.name, f.parent)]
            elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
                todo += _imported(node.module, f.parent)
                todo += [p for a in node.names for p in _imported(f"{node.module}.{a.name}", f.parent)]
            elif isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.endswith(".py") \
                    and "/" not in node.value and (f.parent / node.value).exists():
                todo.append(f.parent / node.value)
    return sorted(seen)


_FINGERPRINTS = {}


def fingerprint(*entries):
    """A hash of the code behind `entries` (code_files): each file's path and text, line endings aside."""
    if entries not in _FINGERPRINTS:
        h = hashlib.sha1()
        for f in code_files(*entries):
            h.update(f.relative_to(ROOT).as_posix().encode() + b"\0" + f.read_bytes().replace(b"\r\n", b"\n") + b"\0")
        _FINGERPRINTS[entries] = h.hexdigest()
    return _FINGERPRINTS[entries]


def engine():
    """Short hashes of the code of each stage: {"notes": ..., "chords": ..., "band": ...}."""
    return {stage: fingerprint(*files)[:6] for stage, files in STAGES.items()}


# ---------- saved outputs remade only when what made them changed ----------
_IDS = {}


def file_id(f):
    """A file's size and content hash (kept per size and time for the run)."""
    f = Path(f)
    st = f.stat()
    key = (str(f), st.st_size, st.st_mtime_ns)
    if key not in _IDS:
        h = hashlib.sha1()
        with open(f, "rb") as fh:
            for block in iter(lambda: fh.read(1 << 20), b""):
                h.update(block)
        _IDS[key] = f"{st.st_size}:{h.hexdigest()}"
    return _IDS[key]


def made_file(path):
    """Where what a saved output was made from is noted: <output>.made beside it."""
    return Path(path).with_name(Path(path).name + ".made")


def _made(producer, inputs, options):
    return {"producer": producer, "code": fingerprint(*PRODUCERS[producer]),
            "inputs": {Path(f).name: file_id(f) for f in inputs}, "options": [str(o) for o in options]}


def stamp(path, producer, inputs=(), options=()):
    """Note what `path`, just made, was made from: the producer's code (PRODUCERS), its input files, its options."""
    made_file(path).write_text(json.dumps(_made(producer, inputs, options), indent=1), encoding="utf-8")


def fresh(path, producer, inputs=(), options=()):
    """Whether `path` was made from today's code of its producer and these inputs and options (options None: any)."""
    note = made_file(path)
    if not Path(path).exists() or not note.exists():
        return False
    was, now = json.loads(note.read_text(encoding="utf-8")), _made(producer, inputs, options or ())
    if options is None:
        was["options"] = now["options"]
    return was == now


def retire(path):
    """Move an output that won't do (and its note) to before/<time>/ beside it, for the record."""
    path = Path(path)
    old = path.parent / "before" / time.strftime("%Y%m%d-%H%M")
    for f in (path, made_file(path)):
        if f.exists():
            old.mkdir(parents=True, exist_ok=True)
            f.replace(old / f.name)


def keep(path, producer, inputs=(), options=(), reuse=False):
    """Whether a scorer can use the saved output `path` instead of making it again. With REMAKE=changed in the
    environment (scorecard.py run's default) when it was made from today's code, inputs and options (fresh), and
    otherwise it is retired; else, as before, with `reuse` whenever it exists. A scorer that makes it stamps it."""
    if os.environ.get("REMAKE") == "changed":
        if fresh(path, producer, inputs, options):
            return True
        retire(path)
        return False
    return reuse and Path(path).exists()


def split():
    """{song: "dev" or "holdout"} (results/split.json, made once and never changed). One song
    in three is set aside: tuning on every test song and reading its score there would measure
    how well the tuning fits these songs, not how well it works. Songs are dealt in hash order
    within groups of what can be scored on them, so both sides hold a share of each. With no
    songs (a public clone) it is empty, and not written."""
    f = FOLDER / "split.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    from hearsight import chordfile, songs
    groups = {}
    folders = songs.every()
    if not folders:
        return {}
    for d in folders:
        if d.is_dir():
            kind = (chordfile.has_chart(d), (d / "capture.wav").exists(), bool(chordfile.sections(d)), (d / "reference.mid").exists())
            groups.setdefault(kind, []).append(d.name)
    out = {}
    for names in groups.values():
        for i, song in enumerate(sorted(names, key=lambda n: hashlib.sha1(n.encode()).hexdigest())):
            out[song] = "holdout" if i % 3 == 2 else "dev"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(dict(sorted(out.items())), indent=1), encoding="utf-8")
    return out


def band_dump(song, rendered=False, given=False):
    """Where band mode's dump (models/band/live.py --dump) of a song is kept."""
    if rendered:
        if os.environ.get("BAND_DUMPS_RENDERED"):   # replays set aside: <song>.json, <song>.tempo_given.json
            return Path(os.environ["BAND_DUMPS_RENDERED"]) / f"{song}{'.tempo_given' if given else ''}.json"
        return paths.OUT / "reference_render" / song / ("band_given.json" if given else "band.json")
    folder = Path(os.environ.get("BAND_DUMPS") or paths.OUT / "chart_eval" / "band_live")
    return folder / f"{song}{'.tempo_given' if given else ''}.json"


def band_args():
    """Options BAND_ARGS adds to every band-mode run, as a list."""
    return os.environ.get("BAND_ARGS", "").split()


def band_live(wav, dump, *options):
    """The command running band mode on a file into a dump (models/band/live.py --file --dump)."""
    return ["uv", "run", "--project", "models/band", "models/band/live.py", "--file", str(wav), "--dump", str(dump),
            *options, *band_args()]


def gap(set_, song, reason):
    """Note why a song couldn't be scored (None: it could)."""
    gaps = json.loads(GAPS.read_text(encoding="utf-8")) if GAPS.exists() else {}
    key = f"{set_}/{song}"
    if reason:
        gaps[key] = reason
    elif key in gaps:
        del gaps[key]
    else:
        return
    GAPS.parent.mkdir(parents=True, exist_ok=True)
    GAPS.write_text(json.dumps(gaps, ensure_ascii=False, indent=1), encoding="utf-8")


def placement_problem(al):
    """Why a placed score's time map can't be trusted, or "" (al: its aligned.align.json). A
    record's tempo is nearly the tab's, so a bar far from the median stretch, or a median far
    from 1, is a map that squeezed or stretched the score to fit: whatever is scored on it is
    noise. Bars past the map's ends (a partial MIDI, stretch 0) are left out. Chroma can't show a
    slip by a whole loop of the same chords: that stays possible on a map that passes."""
    if al.get("unreliable"):
        return al["unreliable"]
    if "map" not in al or len(al.get("bars", [])) < 3:
        return "an old placement without a time map (place it again)"
    stretch = [(b - a) / (d - c) for a, b, c, d in zip(al["bars"], al["bars"][1:], al["bars_midi"], al["bars_midi"][1:])]
    stretch = [x for x in stretch if x > 1e-3]
    mid = statistics.median(stretch)
    off = sum(abs(x / mid - 1) > 0.15 for x in stretch) / len(stretch)
    if not 0.78 < mid < 1.28:
        return f"the score is stretched {mid:.2f}x to fit: another version of the song"
    if off > 0.25:
        return f"{off:.0%} of its bars are squeezed or stretched off the song's tempo"
    return ""


def grid_problem(al):
    """Why a placed score's beats can't be read for their phase, or "" (scripts/grid_check.py stores
    what the attacks of the recording say in aligned.align.json, "grid"). The tempo and the chords
    on such a score still count: only the scores that ask where the beat falls are left out."""
    if "grid" not in al:
        return "beats not checked on the recording (scripts/grid_check.py --write)"
    return "" if al["grid"]["confirmed"] else "the score's beats aren't confirmed on the recording's attacks"


def trust(folder, notes=False):
    """What a real song's scores read, from songs/<song>/trust.json (written from listening):
    {"placement": "timed" (timed.mid, scripts/timed_score.py, heard against the recording) or "aligned"
    (aligned.mid, the default), "exclude": [[from s, to s, why]]: recording spans not scored, where the
    score lacks the music or its placed notes were heard off; [from, to, why, "notes"]: left out of the
    note scores only, where the score's notes aren't the recording's but its beats and chords are (a part
    arranged otherwise), "missing_parts": [[from s, to s, low pitch, high pitch, why]]: a part the recording
    plays and the score lacks (missing_parts(): the models' notes it may explain are left out of the note
    scores, until a track is added)}. notes: the spans for the note scores. -> (placement, [(from, to, why)])."""
    f = Path(folder) / "trust.json"
    t = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    return t.get("placement", "aligned"), [tuple(x[:3]) for x in t.get("exclude", []) if notes or x[3:] != ["notes"]]


def missing_parts(folder):
    """The parts a real song's recording plays that its score lacks, from trust.json's "missing_parts" (heard):
    [(from s, to s, low MIDI pitch, high MIDI pitch, why)] in recording time. Rendered songs have none."""
    f = Path(folder) / "trust.json"
    t = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    return [(float(a), float(b), int(lo), int(hi), why) for a, b, lo, hi, why in t.get("missing_parts", [])]


def unmissed(est, parts, ref, tol=0.08):
    """The estimated notes est [(onset, pitch, ...)] that can be scored against ref [(onset, pitch, ...)], a score
    lacking the parts [(from, to, low, high, ...)]: a note whose onset falls in a part's span and whose pitch is in
    its range is left out, unless a ref note of the same pitch starts within tol (the scorers' onset tolerance).
    Only notes no ref note could match go, so the matches, and recall, stay the same; precision is taken over
    the notes the score can check."""
    if not parts:
        return list(est)
    starts = {}
    for n in ref:
        starts.setdefault(n[1], []).append(n[0])
    explained = lambda t, p: any(abs(s - t) <= tol for s in starts.get(p, ()))
    return [n for n in est if not any(a <= n[0] <= b and lo <= n[1] <= hi for a, b, lo, hi, *_ in parts) or explained(n[0], n[1])]


def piano_parts(folder):
    """The score tracks a song's trust.json names as the record's piano ("piano_parts": [track name, ...]), heard
    as such; None when it doesn't say (the track names decide: scripts/score_eval.py, piano_tracks)."""
    f = Path(folder) / "trust.json"
    return json.loads(f.read_text(encoding="utf-8")).get("piano_parts") if f.exists() else None


def without(spans, exclude):
    """The spans [(from, to)] with the excluded ones [(from, to, ...)] cut out."""
    for x in exclude:
        a, b = x[0], x[1]
        spans = [s for f, t in spans for s in ((f, min(t, a)), (max(f, b), t)) if s[1] > s[0]]
    return spans


def _open(path: Path, mode: str):
    """A results file in text mode, through gzip when its name ends in .gz (the store; tests may pass a plain one)."""
    return gzip.open(path, mode + "t", encoding="utf-8") if path.suffix == ".gz" else open(path, mode, encoding="utf-8")


def record(label, rows, path=RESULTS):
    """Append measurements under a run label. Missing fields get their defaults."""
    if not label or not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    code = json.loads(os.environ["SCORED_CODE"]) if os.environ.get("SCORED_CODE") else engine()
    stamp = {"date": time.strftime("%Y-%m-%d %H:%M"), "commit": commit(), "code": code, "label": label}
    with _open(path, "a") as f:
        for r in rows:
            row = {**stamp, "song": "*", "tempo": "auto", "options": "", "reference": "", "n": None, **r}
            if row.get("value") is None:
                continue
            if row.get("mode") == "band" and band_args():
                row["options"] = " ".join([row["options"] or "", *band_args()]).strip()
            f.write(json.dumps({k: row.get(k) for k in ("date", "commit", "code", "label") + FIELDS}, ensure_ascii=False) + "\n")


def load(path=RESULTS):
    if not path.exists():
        return []
    with _open(path, "r") as f:
        return [json.loads(line) for line in f if line.strip()]


def row(set_, song, mode, area, metric, value, n=None, **kw):
    """One measurement as a dict, for record()."""
    return {"set": set_, "song": song, "mode": mode, "area": area, "metric": metric,
            "value": None if value is None else round(float(value), 4), "n": n, **kw}
