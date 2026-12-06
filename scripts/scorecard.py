"""Where we stand, song by song and mode by mode: runs the tests and shows the results store.

Every test script can save its scores in the results store (hearsight/results.py, <private>/results/,
local only) with --record LABEL. This script runs the battery under one label, then shows:

  show        per test set and mode, each song's latest scores by area (notes, chords, key, tempo,
              beats, loops, display) and the mean over songs; "given" rows are with the tempo set by the user
  code        the files behind each stage's hash and each saved output's note (found from the imports)
  diff        two runs score by score: what differs at all (no statistics), for checks that should change nothing
  compare     two runs on the songs both have: each score's mean before and after, the change
              with its 95% interval, the sign-flip test corrected for the number of scores read
              (hearsight/evalstats.py), the smallest change these songs could show, and a verdict:
              better, worse, no evidence, or too few songs. Songs set aside aren't read (--holdout
              reads them instead, and is logged: keep it for milestones)
  status      for each stage (note recognition, chords from notes, band mode), the headline
              scores with their intervals, and whether the code changed since they were made
  watch       runs what needs no GPU whenever the chord code changes, and compares it to the baseline
  coverage    per song, what is scored, per test set, mode and area, and why the rest isn't
  history     the changes tried (experiments.jsonl): what each did to which score, kept or not
  runs        the runs in the store: date, code, how many scores
  html        all of it as a page (<private>/out/scorecard.html, local: it names the songs)

show and html read the official runs (labels "baseline-..." and "current", with the backfill "plan"
under them), newest first. A label such as "try-my-change" stays apart: `compare current
try-my-change` and `show --label try-my-change` read it. Scores on a placed score whose placement
fails results.placement_problem are left out, whenever they were made, and so are the beat scores
of one whose beats scripts/grid_check.py can't confirm (results.grid_problem). A score made with
other engine code than today's is counted as stale in the header.

How to judge a change (reusing what a run costs nothing to reuse):
  uv run scripts/scorecard.py run --label try-x --only keys            keys mode, no GPU, ~5 min
  uv run scripts/scorecard.py run --label try-x --only real --songs my_song other_song
  uv run scripts/scorecard.py run --label try-x --quick                the songs of <private>/results/quick.txt
  uv run scripts/scorecard.py compare baseline-2026-10-30 try-x

Usage:
  uv run scripts/scorecard.py run [--label current] [--only ...] [--songs ...] [--quick] [--reuse | --remake all] [--band-args=--wsl]
      --only: reference-midi (the logic on perfect notes, no GPU), real (both modes on the captures),
      keys (the same, keys mode alone, on its logged notes: no GPU), rendered (the references as
      audio), band-given (band mode with the tempo set), band-notes (its notes). Default: reference-midi real.
      --band-args=--wsl (with "=", as the value starts with "--"): options added to every band-mode
      run (BAND_ARGS, hearsight/results.py) and noted in the band rows' options.
      Saved outputs (band mode's dumps and notes, the renders and keys mode's logs on them) are remade only
      when what made them changed: the code of their program and all it imports (results.fingerprint), their
      audio, their options; each carries a note of it (<output>.made, results.stamp). A run after a change
      to band mode's display remakes the band dumps (~1 h for all) and keeps the notes (~3 h) and the renders.
      --remake all remakes every one (a milestone, or a doubt about what the fingerprints follow: models
      loaded by path, third-party code, the WSL environment's packages); the reference-MIDI part (no GPU)
      runs alongside, into <private>/out/scorecard/<label>.reference-midi.log. --reuse keeps every output, whatever
      made it, to rescore after changing a scorer. Dumps set aside in before/<time> are rescored the same way
      with BAND_DUMPS set to that folder and SCORED_CODE to the code they were made with (results.py);
      the rendered songs' with BAND_DUMPS_RENDERED (<song>.json each).
  uv run scripts/scorecard.py show [--set real] [--mode keys] [--label current]
  uv run scripts/scorecard.py compare LABEL_A LABEL_B [--set real] [--area chords] [--mode band] [--metric form] [--holdout]
  uv run scripts/scorecard.py diff LABEL_A LABEL_B [--limit 30]
  uv run scripts/scorecard.py code
  uv run scripts/scorecard.py status
  uv run scripts/scorecard.py watch [--baseline LABEL]
  uv run scripts/scorecard.py coverage
  uv run scripts/scorecard.py history [--area chords]
  uv run scripts/scorecard.py runs
  uv run scripts/scorecard.py html
"""

import argparse
import html
import json
import os
import subprocess
import sys
import threading
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight import chordfile, evalstats, paths, results as store, songs  # noqa: E402

AREAS = ("notes", "chords", "key", "tempo", "beats", "loops", "display", "delay")
# The scores shown per area (the store keeps every metric; these make the tables)
HEADLINE = {"notes": ("notes_f1", "notes_precision", "notes_recall", "notes_piano_f1", "notes_piano_recall", "bass_f1", "f1", "keys_f1",
                      "melody_f1", "melody_precision", "melody_recall", "melody_f1_offset", "melody_f1_octave"), "chords": ("root", "chord", "triad", "root_real_time", "seventh", "seventh_plain", "change_on_beat", "change_near"),
            "key": ("key_right", "key_any", "same_notes", "scale_right", "key_final", "key_lag_s", "key", "key_relative",
                    "form_precision", "form_coverage", "form_wrong", "form_overclaim"),
            "tempo": ("tempo_right", "tempo_double", "tempo_half", "tempo_one_half", "tempo_metrical"),
            "beats": ("beat_cmlt", "beat_amlt", "beat_f", "downbeat_f", "bar_ok", "beat_in_bar", "beat_place", "bar_number"),
            "loops": ("loop_found", "loop_kind", "loop_kind_any", "loop_slots", "loop_slots_any", "loop_sections"), "display": ("lines_per_bar", "lines_per_change"),
            "delay": ("new_root_s", "chord_lag_s", "chord_lag_fast_s", "note_lag_s", "note_lag_fast_s")}
MODEL_MODE = {"piano": "keys", "yourmt3": "band"}  # the note model each mode runs, in the overview
SECONDS = {"key_lag_s", "lines_per_bar", "lines_per_change", "new_root_s","chord_lag_s", "chord_lag_fast_s", "note_lag_s", "note_lag_fast_s",
           "key_changes", "root_changes_per_bar"}
LOWER_BETTER = SECONDS | {"tempo_double", "tempo_half", "tempo_one_half", "form_wrong", "form_overclaim", "seventh_plain", "change_early", "change_late"}
PHASE = ("beat_f", "beat_cmlt", "beat_amlt", "beat_place", "bar_number")   # what depends on where a score's beats fall
QUICK = store.FOLDER / "quick.txt"
SETS = (("real", "real recording"), ("reference-render", "rendered MIDI"))
GRID = ("notes", "chords", "key", "scale", "tempo", "beats")


def official(label):
    return label == "current" or label.startswith("baseline")


def uv(*cmd, project=None, log=None):
    """Run a script with uv from the root; `log`: an open file for its output (else the terminal)."""
    full = ["uv", "run"] + (["--project", project] if project else []) + list(cmd)
    print("  $", " ".join(full), flush=True, file=log or sys.stdout)
    return subprocess.run(full, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT if log else None).returncode


def set_aside(files):
    """Earlier dumps {name: file} go to before/<time>, so each song is replayed once with today's code."""
    old = store.band_dump("x").parent / "before" / time.strftime("%Y%m%d-%H%M")
    for name, f in files.items():
        if f.exists():
            old.mkdir(parents=True, exist_ok=True)
            f.replace(old / name)
        if store.made_file(f).exists():   # what it was made from (results.stamp)
            store.made_file(f).replace(old / (name + ".made"))


def run(args):
    label, only = args.label, set(args.only or ["real", "reference-midi"])
    if args.band_args:
        os.environ["BAND_ARGS"] = args.band_args   # read by every scorer this run starts
    remake = "reuse" if args.reuse else args.remake
    if remake == "changed":   # the scorers keep what was made from today's code, inputs and options (results.keep)
        os.environ["REMAKE"] = "changed"
    names = list(args.songs or [])
    if args.quick:
        names = QUICK.read_text(encoding="utf-8").split()
    keep = (lambda d: d.name in names) if names else (lambda d: True)
    every = [d for d in songs.need() if keep(d)]
    side = None
    if "reference-midi" in only:   # no GPU: alongside the rest, into its own log
        log_file = paths.OUT / "scorecard" / f"{label}.reference-midi.log"
        log_file.parent.mkdir(parents=True, exist_ok=True)
        def reference_midi():
            with open(log_file, "w", encoding="utf-8") as log:
                side_codes.append(uv("scripts/midi_analysis.py", *names, "--systems", "live", "--record", label, log=log))
                side_codes.append(uv("scripts/loop_eval.py", *names, "--systems", "logic", "--record", label, log=log))
        side_codes = []
        side = threading.Thread(target=reference_midi)
        side.start()
    if "real" in only or "keys" in only:
        keys_only = "real" not in only
        systems = ["keys"] if keys_only else ["keys", "band"]
        # One band-mode run per song, shared by the scorers (<private>/out/chart_eval/band_live/<song>.json)
        if remake == "all" and not keys_only:
            set_aside({f"{d.name}.json": store.band_dump(d.name) for d in every})
        uv("scripts/score_eval.py", *names, "--reuse", "--systems", *systems, "--record", label)
        for d in every:
            if not (d / "capture.wav").exists():
                continue
            if chordfile.has_chart(d) and not keys_only:
                uv("scripts/chart_eval.py", d.name, "--systems", "keys", "band-live", "--reuse", "--record", label)
            if any(s["chords"] for s in chordfile.sections(d)):
                uv("scripts/section_eval.py", d.name, "--systems", "band-live", "keys", "--reuse", "--record", label)
        uv("scripts/key_eval.py", *names, "--record", label)
        if not keys_only:
            uv("scripts/loop_eval.py", *names, "--systems", "band", "--record", label)
    if "rendered" in only:
        uv("scripts/score_eval.py", "--rendered", *names, *(["--reuse"] if remake != "all" else []), "--record", label)
        uv("scripts/key_eval.py", "--rendered", *names, "--record", label)
    if "band-given" in only:
        if remake == "all":    # --reuse below keeps the renders: the replays with the tempo set are redone
            set_aside({**{f"{d.name}.tempo_given.json": store.band_dump(d.name, False, True) for d in every},
                       **{f"{d.name}.rendered_given.json": store.band_dump(d.name, True, True) for d in every}})
        uv("scripts/score_eval.py", *names, "--reuse", "--systems", "band-given", "--record", label)
        uv("scripts/score_eval.py", "--rendered", *names, "--reuse", "--systems", "band-given", "--record", label)
        uv("scripts/key_eval.py", *names, "--band-given", "--record", label)
        uv("scripts/key_eval.py", "--rendered", *names, "--band-given", "--record", label)
    if "band-notes" in only:
        if remake == "all":   # the worker keeps its notes per song: without this (or REMAKE), old code's notes pass for today's
            set_aside({**{f"{d.name}.notes.json": paths.OUT / "chart_eval" / "band_notes" / f"{d.name}.json" for d in every},
                       **{f"{d.name}.rendered_notes.json": store.band_dump(d.name, True).with_name("band_notes.json") for d in every}})
        uv("scripts/midi_eval.py", "--rendered", *names, "--record", label, project="models/band")
        uv("scripts/midi_eval.py", "--placed", *names, "--record", label, project="models/band")
    if side:
        side.join()
        print(f"reference-midi (alongside): exit {side_codes}, log {log_file.relative_to(ROOT)}", flush=True)


def placement_problems():
    out = {}
    for d in songs.every():
        f = d / "aligned.align.json"
        if store.trust(d)[0] == "timed":     # heard against the recording: score_eval reads timed.mid
            out[d.name] = ""
        elif f.exists():
            a = json.loads(f.read_text())
            out[d.name] = store.placement_problem(a) if isinstance(a, dict) else "an old placement without a time map (place it again)"
    return out


def grid_problems():
    out = {}
    for d in songs.every():
        f = d / "aligned.align.json"
        if store.trust(d)[0] == "timed":     # its beats were set on the attacks and heard
            out[d.name] = ""
        elif f.exists():
            a = json.loads(f.read_text())
            out[d.name] = store.grid_problem(a) if isinstance(a, dict) else ""
    return out


def left_out(r, bad, grid):
    """A score on a placed score that can't be trusted: the placement, or where its beats fall."""
    return r["set"] == "real" and r["tool"] in ("score_eval", "midi_eval") and (bad.get(r["song"]) or (r["metric"] in PHASE and grid.get(r["song"])))


def latest(rows, label=None):
    """The newest value per (set, song, mode, metric, tempo, tool), of one run or the official
    ones. Newer official rows take over from older ones, whatever their reference was then."""
    bad, grid = placement_problems(), grid_problems()
    out = {}
    for r in sorted(rows, key=lambda r: r["label"] != "plan"):   # the backfill first: anything measured replaces it
        if label and r["label"] != label:
            continue
        if not label and not (official(r["label"]) or r["label"] == "plan"):
            continue
        if left_out(r, bad, grid):
            continue
        out[(r["set"], r["song"], r["mode"], r["metric"], r["tempo"], r["tool"])] = r
    return list(out.values())


def fmt(metric, v):
    if v is None:
        return "-"
    return f"{v:.2f}" if metric in SECONDS else f"{100 * v:.0f}%"


def table(rows):
    """{(set, mode): {song: {column: value}}}, columns 'area metric [tempo given] (reference)'."""
    t = defaultdict(lambda: defaultdict(dict))
    for r in rows:
        if r["metric"] not in HEADLINE.get(r["area"], ()):
            continue
        col = f"{r['metric']}" + (" given" if r["tempo"] == "given" else "") + (f" ({short(r['reference'])})" if r["reference"] else "")
        t[(r["set"], r["mode"])][r["song"]][(AREAS.index(r["area"]), col)] = r["value"]
    return t


def short(reference):
    return reference.split(" (")[0]


def counted_twice(r):
    """On rendered songs key_eval and score_eval both score the tempo against the MIDI: a song is one
    unit, so means and tests read score_eval's, against the local tempo."""
    return r["set"] == "reference-render" and r["area"] == "tempo" and r["tool"] == "key_eval"


def overview(rows):
    """Mean over songs per (area, metric, set, reference, tempo) and mode: [(key, {mode: (mean, songs, 95% interval)})]."""
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["metric"] in HEADLINE.get(r["area"], ()) and r["mode"] != "score" and r["value"] is not None and not counted_twice(r):
            by[(AREAS.index(r["area"]), r["metric"], r["set"], short(r["reference"]), r["tempo"])][
                MODEL_MODE.get(r["mode"], r["mode"])].append(r["value"])
    return [(k, {m: (sum(v) / len(v), len(v), evalstats.mean_ci(v)) for m, v in modes.items()}) for k, modes in sorted(by.items())]


def stale(rows):
    """(scores made with other engine code than today's, scores with a code at all, today's code)."""
    now = store.engine()
    coded = [r for r in rows if isinstance(r.get("code"), dict) and r["set"] in dict(SETS)]
    return sum(r["code"] != now for r in coded), len(coded), now


def header(rows):
    old, n, now = stale(rows)
    return (f"{old} of {n} scores were made with other engine code (see scorecard.py status)" if old else "every score is current")


def cell_text(metric, entry):
    """Mean, songs and interval, as '84% ±6 (5)'."""
    mean, n, ci = entry
    half = "" if ci is None else f" ±{(ci[1] - ci[0]) / 2:.2f}" if metric in SECONDS else f" ±{50 * (ci[1] - ci[0]):.0f}"
    return f"{fmt(metric, mean)}{half} ({n})"


def show(args):
    rows = latest(store.load(), args.label)
    if args.set:
        rows = [r for r in rows if r["set"] == args.set]
    if args.mode:
        rows = [r for r in rows if r["mode"] == args.mode]
    print(header(rows) + "\n")
    print(f"{'area':<9}{'score':<18}{'test set':<18}{'reference':<22}{'tempo':<7}{'keys':>15}{'band':>15}{'logic':>15}")
    for (a, metric, set_, ref, tempo), modes in overview(rows):
        cell = lambda m: cell_text(metric, modes[m]) if m in modes else "-"
        print(f"{AREAS[a]:<9}{metric:<18}{set_:<18}{ref[:21]:<22}{tempo:<7}{cell('keys'):>15}{cell('band'):>15}{cell('logic'):>15}")
    for (set_, mode), by_song in sorted(table(rows).items()):
        cols = sorted({c for v in by_song.values() for c in v})
        print(f"\n== {set_} · {mode}  ({len(by_song)} songs)")
        print(f"{'song':<24}" + "".join(f"{c[1][:16]:>17}" for c in cols))
        for song in sorted(by_song):
            print(f"{song[:23]:<24}" + "".join(f"{fmt(c[1].split()[0], by_song[song].get(c)):>17}" for c in cols))
        means = [[v[c] for v in by_song.values() if v.get(c) is not None] for c in cols]
        print(f"{'mean':<24}" + "".join(f"{fmt(c[1].split()[0], sum(m) / len(m) if m else None):>17}" for c, m in zip(cols, means)))


def compared(a, b, set_=None, area=None, mode=None, holdout=False, metric=None):
    """Runs a and b on the songs both have, the dev songs or those set aside: one dict per score."""
    all_rows = store.load()
    side = store.split()
    keep = lambda r: r["metric"] in HEADLINE.get(r["area"], ()) and r["mode"] != "score" and not counted_twice(r) and (not set_ or r["set"] == set_) \
        and (not area or r["area"] == area) and (not mode or r["mode"] == mode) and (not metric or r["metric"].startswith(metric))
    pick = lambda label: {(r["set"], r["song"], r["mode"], r["metric"], r["tempo"], r["tool"]): r
                          for r in all_rows if r["label"] == label and keep(r)}
    ra, rb = pick(a), pick(b)
    bad, grid = placement_problems(), grid_problems()
    by = defaultdict(list)
    for k in ra.keys() & rb.keys():
        x, y = ra[k], rb[k]
        if left_out(x, bad, grid):
            continue
        if (side.get(k[1]) == "holdout") != holdout:   # a song added after the split is a dev song
            continue
        by[(AREAS.index(x["area"]), x["metric"], k[0], short(y["reference"]), k[2], k[4])].append((k[1], x["value"], y["value"]))
    out = []
    for (ar, metric, s, ref, m, tempo), v in sorted(by.items()):
        out.append({"area": AREAS[ar], "metric": metric, "set": s, "reference": ref, "mode": m, "tempo": tempo,
                    "before": sum(x for _, x, _ in v) / len(v), "after": sum(y for _, _, y in v) / len(v),
                    "moved": sorted(v, key=lambda e: -abs(e[2] - e[1]))[:3],
                    **evalstats.paired([x for _, x, _ in v], [y for _, _, y in v])})
    for r, p in zip(out, evalstats.holm([r["p"] for r in out])):
        r["adjusted"], r["verdict"] = p, evalstats.verdict(p, r["diff"], r["n"], r["metric"] in LOWER_BETTER)
    return out


def code(args):
    """What each stage's hash and each saved output's note follow: the files found from the imports."""
    for kind, table in (("stage", store.STAGES), ("output", store.PRODUCERS)):
        for name, entries in table.items():
            files = store.code_files(*entries)
            print(f"{kind} {name}: {store.fingerprint(*entries)[:6]}, {len(files)} files")
            print("   " + " ".join(f.relative_to(ROOT).as_posix() for f in files))


def diff(args):
    """Score by score, what differs between two runs on the dev songs: any change, however small, without
    statistics. For a check that should change nothing (a rescore after a refactor; a run that reused saved outputs
    against one that remade them). Exit code 1 when a score differs or is missing from one run."""
    rows, side = store.load(), store.split()
    pick = lambda label: {(r["set"], r["song"], r["mode"], r["metric"], r["tempo"], r["tool"], r["reference"]): r["value"]
                          for r in rows if r["label"] == label and side.get(r["song"]) != "holdout"}
    a, b = pick(args.a), pick(args.b)
    same = lambda x, y: x == y or (x is not None and y is not None and abs(x - y) <= 1e-9)
    both = sorted(a.keys() & b.keys(), key=str)
    moved = [k for k in both if not same(a[k], b[k])]
    only = {args.a: sorted(a.keys() - b.keys(), key=str), args.b: sorted(b.keys() - a.keys(), key=str)}
    print(f"{len(both)} scores in both runs: {len(both) - len(moved)} the same, {len(moved)} differ; "
          + "; ".join(f"only in {label}: {len(keys)}" for label, keys in only.items()))
    for k in moved[:args.limit]:
        print(f"  {k[0]:<16} {k[1]:<24} {k[2]:<5} {k[3]:<20} {k[4]:<5} {k[5]:<12} {fmt(k[3], a[k])} -> {fmt(k[3], b[k])}")
    for label, keys in only.items():
        for k in keys[:args.limit]:
            print(f"  only in {label}: {' '.join(str(x) for x in k[:6])}")
    if moved or any(only.values()):
        sys.exit(1)


def compare(args):
    holdout = getattr(args, "holdout", False)
    rows = compared(args.a, args.b, args.set, args.area, args.mode, holdout, getattr(args, "metric", None))
    if not rows:
        print(f"no score in common between {args.a} and {args.b}")
        return
    if holdout:
        with open(store.FOLDER / "holdout_log.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps({"date": time.strftime("%Y-%m-%d %H:%M"), "a": args.a, "b": args.b}) + "\n")
    print(f"{args.a} -> {args.b}, {'songs set aside' if holdout else 'dev songs'}, the {len(rows)} scores tested together (Holm)\n")
    print(f"{'area':<8}{'score':<17}{'set':<18}{'reference':<14}{'mode':<6}{'tempo':<7}{'songs':>5}{'before':>8}{'after':>8}{'change':>20}{'can show':>9}{'p adj':>7}  verdict")
    order = {"worse": 0, "better": 1, "no evidence": 2, "too few songs": 3}
    for r in sorted(rows, key=lambda r: (order[r["verdict"]], r["area"])):
        m, unit = r["metric"], (1 if r["metric"] in SECONDS else 100)
        change = f"{unit * r['diff']:+.1f} [{unit * r['low']:+.1f},{unit * r['high']:+.1f}]"
        big = ", ".join(f"{s} {fmt(m, p)}>{fmt(m, q)}" for s, p, q in r["moved"] if abs(q - p) > 0.02)
        print(f"{r['area']:<8}{m:<17}{r['set']:<18}{r['reference'][:13]:<14}{r['mode']:<6}{r['tempo']:<7}{r['n']:>5}{fmt(m, r['before']):>8}"
              f"{fmt(m, r['after']):>8}{change:>20}{unit * r['detectable']:>8.1f} {r['adjusted']:>6.3f}  {r['verdict']}" + (f"  ({big})" if big else ""))
    print("\nchange: after - before in points (or seconds), with its 95% interval; can show: the change these songs would catch 8 times in 10")


# Each stage's headline scores: (set, mode, area, metric, what it says)
STAGE_SCORES = {
    "notes": ("Note recognition: audio to notes", (("maestro", "keys", "notes", "f1", "piano model on real piano"),
                                                   ("reference-render", "keys", "notes", "notes_f1", "piano model on rendered songs"),
                                                   ("reference-render", "band", "notes", "notes_f1", "band mode's notes on rendered songs"),
                                                   ("real", "band", "notes", "notes_f1", "band mode's notes on placed scores (compare runs, not the level)"))),
    "chords": ("Chords from notes (the Analyzer)", (("reference-midi", "logic", "chords", "root", "perfect notes: the logic alone"),
                                                    ("reference-midi", "logic", "chords", "triad", "perfect notes, triad kind"),
                                                    ("reference-midi", "logic", "key", "key", "perfect notes, key"),
                                                    ("reference-render", "keys", "chords", "root", "recognised notes, rendered songs"),
                                                    ("real", "keys", "chords", "root", "recognised notes, real songs"))),
    "band": ("Band mode: audio to chords", (("reference-render", "band", "chords", "root", "rendered songs"),
                                            ("real", "band", "chords", "root", "real songs"),
                                            ("real", "band", "beats", "beat_cmlt", "beats, real songs"),
                                            ("real", "band", "key", "key_right", "key, real songs"))),
}


def status(args):
    rows = latest(store.load())
    now = store.engine()
    for stage, (name, scores) in STAGE_SCORES.items():
        coded = [r for r in rows if isinstance(r.get("code"), dict) and r["code"].get(stage)]
        old = sum(r["code"].get(stage) != now[stage] for r in coded)
        print(f"\n{name}  (code {now[stage]}{f': {old} scores made with older code' if old else ''})")
        for set_, mode, area, metric, what in scores:
            by_ref = defaultdict(list)
            for r in rows:
                if r["set"] == set_ and r["mode"] == mode and r["area"] == area and r["metric"] == metric and r["tempo"] == "auto":
                    by_ref[short(r["reference"])].append(r["value"])
            if not by_ref:
                print(f"  {what:<38}not measured yet")
            for ref, v in sorted(by_ref.items()):
                print(f"  {what:<38}{cell_text(metric, (sum(v) / len(v), len(v), evalstats.mean_ci(v))):<18}{ref}")


def watch(args):
    """Rescores what needs no GPU when the chord code has settled for 5 minutes. The GPU stages are
    left alone (band mode's live test shares the card): `status` says they are stale."""
    done, seen, since = None, None, 0.0
    while True:
        code = store.engine()["chords"]
        if code != seen:
            seen, since = code, time.time()
        if code != done and time.time() - since > 300:
            label = f"auto-{code}"
            print(f"{time.strftime('%H:%M')} chord code {code}: running {label}", flush=True)
            uv("scripts/midi_analysis.py", "--systems", "live", "--record", label)
            uv("scripts/score_eval.py", "--all", "--reuse", "--systems", "keys", "--record", label)
            uv("scripts/key_eval.py", "--record", label)
            args.a, args.b, args.set, args.area, args.mode = args.baseline, label, None, None, None
            with open(paths.OUT / "scorecard_auto.txt", "w", encoding="utf-8") as f:
                out, sys.stdout = sys.stdout, f
                compare(args)
                sys.stdout = out
            done = code
        time.sleep(30)


def coverage_rows(rows=None):
    rows = latest(store.load()) if rows is None else rows
    have = defaultdict(set)   # (set, song, mode) -> {area, ("area", "given")}
    for r in rows:
        area = "scale" if r["metric"] == "scale_right" else r["area"]
        have[(r["set"], r["song"], r["mode"])].add((area, r["tempo"]))
    gaps = json.loads(store.GAPS.read_text(encoding="utf-8")) if store.GAPS.exists() else {}
    bad, grid = placement_problems(), grid_problems()
    out = []
    for d in songs.need():
        cap, mid = (d / "capture.wav").exists(), (d / "reference.mid").exists()
        placed = "" if d.name in bad and bad[d.name] else "yes" if d.name in bad else ""
        nsec = sum(bool(s["chords"]) for s in chordfile.sections(d))
        lab = d / "labels.json"
        lab = json.loads(lab.read_text(encoding="utf-8")) if lab.exists() else {}
        chart = chordfile.has_chart(d)
        info = {"song": d.name, "capture": cap, "reference": mid, "chart": chart, "sections": nsec, "label": lab,
                "placed": "yes" if placed == "yes" else (f"no: {bad[d.name]}" if d.name in bad else "-"), "cells": {}}

        def why(set_, mode, area):
            if set_ == "real":
                if not cap:
                    return "no capture"
                if area == "notes" and mode == "band":
                    return "band mode's notes not run on a placed score" if placed == "yes" else "needs a placed score"
                if area == "beats" and placed == "yes" and grid.get(d.name):
                    return grid[d.name]
                if area in ("notes", "beats") or (area == "tempo" and not lab.get("tempo")):
                    return "needs a placed score: " + (bad.get(d.name) or "not placed" if d.name in bad or not mid else "not placed") if placed != "yes" else "not run"
                if area == "chords":
                    return "no chart, sections or placed score" if placed != "yes" else "not run"
                if area in ("key", "scale"):
                    return "no key label" if not lab.get("tonic") else "not run"
                return "not run"
            if not mid:
                return "no reference MIDI"
            return gaps.get(f"{set_}/{d.name}", "not run")

        for set_, _ in SETS:
            for mode in ("keys", "band"):
                for area in GRID:
                    done = have.get((set_, d.name, mode), set())
                    tempos = [t for t in ("auto", "given") if (area, t) in done]
                    info["cells"][(set_, mode, area)] = (tempos, None if tempos else why(set_, mode, area))
        out.append(info)
    return out


def coverage(args):
    yes = lambda b: "yes" if b else "-"
    cov = coverage_rows()
    print(f"{'song':<24}{'capture':>8}{'MIDI':>6}{'chart':>6}{'sections':>9}  {'key':<8}placed score")
    for c in cov:
        lab = c["label"]
        state = "checked" if lab.get("checked") else "sure" if lab.get("sure") else "unsure" if lab.get("tonic") else "-"
        print(f"{c['song'][:23]:<24}{yes(c['capture']):>8}{yes(c['reference']):>6}{yes(c['chart']):>6}{c['sections'] or '-':>9}  {state:<8}{c['placed']}")
    for set_, name in SETS:
        print(f"\n== {name}: a = tempo found, g = tempo given, . = missing")
        print(f"{'song':<24}" + "".join(f"{m + ' ' + a:>13}" for m in ("keys", "band") for a in GRID))
        reasons = defaultdict(list)
        for c in cov:
            line = f"{c['song'][:23]:<24}"
            for m in ("keys", "band"):
                for a in GRID:
                    tempos, why = c["cells"][(set_, m, a)]
                    line += f"{''.join(t[0] for t in tempos) or '.':>13}"
                    if why:
                        reasons[why].append(c["song"])
            print(line)
        print("why missing:")
        for why, who in sorted(reasons.items(), key=lambda x: -len(x[1])):
            print(f"  {len(set(who)):>3} songs: {why}")


def decision(r):
    return "not run" if r.get("not_run") else "pending" if r.get("pending") else "kept" if r.get("kept") else "dropped"


def history(args):
    rows = store.load(store.EXPERIMENTS)
    if args.area:
        rows = [r for r in rows if r["area"] == args.area]
    for r in rows:    # some entries say "change" (and "setting") for the title, and keep no metric
        title = r.get("title") or r.get("change") or ""
        print(f"{r['date']}  {r['area']:<8} {r.get('mode', '-'):<6} {r.get('set', '-'):<16} {title[:60]:<60} "
              f"{r.get('metric', '-')}: {r.get('before')} -> {r.get('after')}  ({decision(r)})")


def runs_of():
    by = defaultdict(lambda: {"n": 0, "songs": set(), "first": None, "last": None, "code": set(), "commit": set()})
    for r in store.load():
        b = by[r["label"]]
        b["n"] += 1
        b["songs"].add(r["song"])
        b["first"] = b["first"] or r["date"]
        b["last"] = r["date"]
        code = r.get("code")
        if code:
            b["code"].add(" ".join(f"{k}:{v}" for k, v in code.items()) if isinstance(code, dict) else code)
        if r.get("commit"):
            b["commit"].add(r["commit"])
    return by


def runs(args):
    print(f"{'label':<28}{'first':<18}{'last':<18}{'scores':>7}{'songs':>6}  code")
    for label, b in runs_of().items():
        print(f"{label:<28}{b['first']:<18}{b['last']:<18}{b['n']:>7}{len(b['songs']):>6}  {' '.join(sorted(b['code']))}")


def write_html(args):
    rows = latest(store.load(), args.label)
    t = table(rows)
    esc = html.escape
    parts = []
    for (set_, mode), by_song in sorted(t.items()):
        cols = sorted({c for v in by_song.values() for c in v})
        head = "".join(f"<th title='{esc(c[1])}'>{esc(c[1])}</th>" for c in cols)
        body = ""
        for song in sorted(by_song):
            cells = ""
            for c in cols:
                v = by_song[song].get(c)
                metric = c[1].split()[0]
                good = None if v is None or metric in SECONDS else v
                style = f" style='--v:{good:.2f}'" if good is not None else ""
                cells += f"<td class='{'num' if good is not None else 'raw'}'{style}>{fmt(metric, v)}</td>"
            body += f"<tr><th>{esc(song)}</th>{cells}</tr>"
        parts.append(f"<section><h2>{esc(set_)} · {esc(mode)} <small>{len(by_song)} songs</small></h2>"
                     f"<div class='scroll'><table><tr><th>song</th>{head}</tr>{body}</table></div></section>")
    over = overview(rows)
    modes = ("keys", "band", "logic")
    over_html = ""
    for (a, metric, set_, ref, tempo), m in over:
        cells = ""
        for mode in modes:
            if mode in m:
                v, n, ci = m[mode]
                style = f" class='num' style='--v:{v:.2f}'" if metric not in SECONDS else ""
                half = "" if ci is None else f" ±{(ci[1] - ci[0]) / 2:.2f}" if metric in SECONDS else f" ±{50 * (ci[1] - ci[0]):.0f}"
                cells += f"<td{style}>{fmt(metric, v)}{half} <small>{n}</small></td>"
            else:
                cells += "<td></td>"
        over_html += (f"<tr><th>{esc(AREAS[a])}</th><td class='l'>{esc(metric)}</td><td class='l'>{esc(set_)}</td>"
                      f"<td class='l'>{esc(ref)}</td><td class='l'>{esc(tempo)}</td>{cells}</tr>")
    cov = coverage_rows(rows)
    cov_html = ""
    for c in cov:
        lab = c["label"]
        state = "checked" if lab.get("checked") else "sure" if lab.get("sure") else "unsure" if lab.get("tonic") else ""
        cov_html += (f"<tr><th>{esc(c['song'])}</th><td>{'✓' if c['capture'] else ''}</td><td>{'✓' if c['reference'] else ''}</td>"
                     f"<td>{'✓' if c['chart'] else ''}</td><td>{c['sections'] or ''}</td><td>{esc(state)}</td>"
                     f"<td class='note'>{esc(c['placed'])}</td></tr>")
    grids = ""
    for set_, name in SETS:
        reasons = defaultdict(set)
        head = "".join(f"<th>{m} {a}</th>" for m in ("keys", "band") for a in GRID)
        body = ""
        for c in cov:
            cells = ""
            for m in ("keys", "band"):
                for a in GRID:
                    tempos, why = c["cells"][(set_, m, a)]
                    if why:
                        reasons[why].add(c["song"])
                    mark = "+".join("found" if x == "auto" else "given" for x in tempos)
                    cells += f"<td class='{'has' if tempos else 'gap'}' title='{esc(why or mark)}'>{'✓' if 'auto' in tempos else ''}{'♩' if 'given' in tempos else ''}</td>"
            body += f"<tr><th>{esc(c['song'])}</th>{cells}</tr>"
        why_html = "".join(f"<li>{len(who)} songs: {esc(why)}</li>" for why, who in sorted(reasons.items(), key=lambda x: -len(x[1])))
        grids += (f"<h2>{esc(name)} <small>✓ tempo found, ♩ tempo given; hover a gap for why</small></h2><div class='scroll'><table>"
                  f"<tr><th>song</th>{head}</tr>{body}</table></div><ul class='why'>{why_html}</ul>")
    exp = store.load(store.EXPERIMENTS)
    exp_html = "".join(
        f"<tr class='{decision(e)}'><td>{esc(e['date'])}</td><td>{esc(e['area'])}</td><td>{esc(e['mode'])}</td>"
        f"<td>{esc(e['set'])}</td><td>{esc(e['title'])}</td><td>{esc(e['metric'])}</td><td>{esc(str(e['before']))}</td>"
        f"<td>{esc(str(e['after']))}</td><td>{decision(e)}</td><td class='note'>{esc(e.get('note', ''))}</td></tr>"
        for e in reversed(exp))
    runs_html = "".join(f"<tr><th>{esc(label)}{' <small>official</small>' if official(label) else ''}</th><td class='l'>{esc(b['first'])}</td>"
                        f"<td class='l'>{esc(b['last'])}</td><td>{b['n']}</td><td>{len(b['songs'])}</td><td class='l'>{esc(' '.join(sorted(b['code'])))}</td></tr>"
                        for label, b in reversed(list(runs_of().items())))
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Transcriptor scorecard</title><style>
:root {{ --bg:#f7f6f2; --panel:#fff; --ink:#1f1f23; --muted:#6b6b73; --line:#e3e1da; --good:22,163,74; --bad:220,38,38; }}
@media (prefers-color-scheme: dark) {{ :root {{ --bg:#141416; --panel:#1d1d21; --ink:#e8e8ec; --muted:#9a9aa3; --line:#2e2e34; }} }}
body {{ margin:0; padding:16px; background:var(--bg); color:var(--ink); font:14px/1.45 system-ui,sans-serif; }}
h1 {{ font-size:20px; margin:0 0 4px; }} h2 {{ font-size:15px; margin:18px 0 6px; }} small {{ color:var(--muted); font-weight:400; }}
nav button {{ font:inherit; padding:5px 12px; border:1px solid var(--line); background:var(--panel); color:var(--ink); border-radius:8px; cursor:pointer; }}
nav button.on {{ background:var(--ink); color:var(--panel); }}
.tab {{ display:none; }} .tab.on {{ display:block; }}
.scroll {{ overflow-x:auto; border:1px solid var(--line); border-radius:10px; background:var(--panel); }}
table {{ border-collapse:collapse; font-variant-numeric:tabular-nums; }}
th, td {{ padding:4px 9px; border-bottom:1px solid var(--line); text-align:right; white-space:nowrap; }}
th:first-child {{ text-align:left; position:sticky; left:0; background:var(--panel); }}
tr:first-child th {{ font-weight:600; color:var(--muted); font-size:12px; }}
td.num {{ background: rgba(var(--bad), calc((1 - var(--v)) * .28)); }}
td.num {{ background-image: linear-gradient(rgba(var(--good), calc(var(--v) * .30)), rgba(var(--good), calc(var(--v) * .30))); }}
td.note {{ text-align:left; color:var(--muted); white-space:normal; min-width:240px; }}
td.l {{ text-align:left; }}
td.has {{ text-align:center; color:rgb(var(--good)); }} td.gap {{ background:rgba(var(--bad), .08); }}
ul.why {{ color:var(--muted); margin:8px 0 0; }}
tr.dropped td {{ color:var(--muted); }}
p {{ color:var(--muted); max-width:860px; }}
</style></head><body>
<h1>Transcriptor scorecard</h1>
<p>{esc(header(rows))}. Latest score per song, mode and test set{(' (run ' + esc(args.label) + ')') if args.label else ''}. ± is the half-width of a 95% interval over songs. Shares: green is better; seconds and lines per bar are plain. "given": with the tempo set by the user. Chords against "score notes" are a weak reference: compare runs on it, read the absolute level on charts, score names and sections (those sections were found with band mode's own chords, which flatters it). notes_f1 on a real recording means something for solo piano only. Made by scripts/scorecard.py from <private>/results/.</p>
<nav><button data-t="overview" class="on">Overview</button> <button data-t="scores">Per song</button> <button data-t="coverage">Coverage</button> <button data-t="history">Changes tried</button> <button data-t="runs">Runs</button></nav>
<div id="overview" class="tab on"><h2>Mean over the songs measured <small>(the small number: how many)</small></h2><div class="scroll"><table><tr><th>area</th><th>score</th><th>test set</th><th>against</th><th>tempo</th><th>keys</th><th>band</th><th>logic (perfect notes)</th></tr>{over_html}</table></div></div>
<div id="scores" class="tab">{''.join(parts) or '<p>No results yet: run scripts/scorecard.py run.</p>'}</div>
<div id="coverage" class="tab"><h2>What each song has</h2><div class="scroll"><table><tr><th>song</th><th>capture</th><th>MIDI</th><th>chart</th><th>sections</th><th>key label</th><th>placed score</th></tr>{cov_html}</table></div>{grids}</div>
<div id="history" class="tab"><h2>Changes tried, newest first</h2><div class="scroll"><table><tr><th>date</th><th>area</th><th>mode</th><th>set</th><th>change</th><th>score</th><th>before</th><th>after</th><th></th><th>note</th></tr>{exp_html}</table></div></div>
<div id="runs" class="tab"><h2>Runs in the store</h2><div class="scroll"><table><tr><th>label</th><th>first</th><th>last</th><th>scores</th><th>songs</th><th>engine code</th></tr>{runs_html}</table></div></div>
<script>document.querySelectorAll("nav button").forEach(b => b.onclick = () => {{
  document.querySelectorAll("nav button, .tab").forEach(e => e.classList.remove("on"));
  b.classList.add("on"); document.getElementById(b.dataset.t).classList.add("on"); }});</script>
</body></html>"""
    out = paths.OUT / "scorecard.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print(f"wrote {out}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run")
    p.add_argument("--label", default="current")
    p.add_argument("--only", nargs="+", choices=["reference-midi", "real", "keys", "rendered", "band-given", "band-notes"])
    p.add_argument("--songs", nargs="+")
    p.add_argument("--quick", action="store_true", help="the songs of the private folder's results/quick.txt")
    p.add_argument("--reuse", action="store_true", help="keep every saved output (to rescore after a scorer change)")
    p.add_argument("--remake", choices=["changed", "all"], default="changed",
                   help="changed: remake a saved output only when its code, audio or options changed (results.keep); all: every one")
    p.add_argument("--band-args", default="", help='options added to every band-mode run, as --band-args=--wsl')
    for name in ("show", "html"):
        p = sub.add_parser(name)
        p.add_argument("--label")
        p.add_argument("--set")
        p.add_argument("--mode")
    p = sub.add_parser("compare")
    p.add_argument("a")
    p.add_argument("b")
    p.add_argument("--set")
    p.add_argument("--area", choices=AREAS)
    p.add_argument("--mode")
    p.add_argument("--metric", help="only the scores whose name starts with this: the tests corrected for fewer scores")
    p.add_argument("--holdout", action="store_true", help="read the songs set aside (logged: keep it for milestones)")
    sub.add_parser("code")
    p = sub.add_parser("diff")
    p.add_argument("a")
    p.add_argument("b")
    p.add_argument("--limit", type=int, default=30, help="lines listed of each kind")
    sub.add_parser("coverage")
    sub.add_parser("runs")
    sub.add_parser("status")
    p = sub.add_parser("watch")
    p.add_argument("--baseline", default="baseline-2026-10-31e")
    p = sub.add_parser("history")
    p.add_argument("--area")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    {"run": run, "show": show, "compare": compare, "diff": diff, "code": code, "status": status, "watch": watch, "coverage": coverage, "history": history, "runs": runs,
     "html": write_html}[args.cmd](args)


if __name__ == "__main__":
    main()
