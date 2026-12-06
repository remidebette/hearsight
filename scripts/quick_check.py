"""Every check of the chord, key, loop and rhythm code that needs no audio, no model and no GPU, in one command.

For the minute after an edit: the checks run side by side on the CPU and each gets one line, with the
last line of its own output; a check that fails also prints the end of its output. They are the checks
CLAUDE.md asks for before and after a change to theory code:

  types       uv run mypy: the typed modules of pyproject.toml, strict
  properties  scripts/theory_props_test.py: laws that hold for every input, and the guide's tables
  spec        scripts/spec_test.py: the Lean proofs build, and the Python tables equal the spec's
              (says so and passes when Lean is not installed)
  libraries   scripts/theory_libs_test.py: our chord tables against music21 and pychord
  loop shape  scripts/loop_shape_test.py: loops with known shapes
  scale       scripts/scale_test.py: the scale shown with the key, on note shares with known answers
              (it always ends with code 0: it fails here when one of its "n/m as expected" counts is short)
  snapshot    scripts/theory_snapshot.py --check: what the helpers, the live analyser on made-up notes
              and the file readers return, against the committed digests
  theory js   scripts/theory_js_test.py: the browser's music theory (hearsight/webui/theory.js, the one copy the
              live page and the guides run) in Node against the Python and the spec's tables, on every input
              where they are finite (says so and passes when Node is not installed)
  page        scripts/page_test.py: the live page's own JavaScript (numerals, pads, chord triangles, the
              Exquis lights) run in Node against the Python (says so and passes when Node is not installed)
  exquis      scripts/exquis_files_test.py: the Exquis app's layout and scale files in exquis/ against
              pads.py, scales.py and exquis/README.md
  guide       scripts/guide_page_test.py: the chord moves guide's own JavaScript (docs/moves.html: chord
              names, numerals, note names, voicings, the half steps of each move) run in Node against
              hearsight/moves.py, and the guides' Exquis lights and key through the instrument panel
              (hearsight/webui/exquis_link.js) against a stand-in device (says so and passes when Node
              is not installed)
  sketch      scripts/sketch_page_test.py: the sketchpad's own logic (docs/sketch.html: the loop's edits, the map's
              path, the moves between the chords, the readings, what to try, the line of text, the kept sketches)
              run in Node against the Python (says so and passes when Node is not installed)
  npm         scripts/npm_test.py: the browser files' types (TypeScript over their JSDoc, tsconfig.json) and the
              Vitest tests (scripts/*.test.mjs, among them the order of notions along the guides, a ratchet:
              scripts/term_order.test.mjs), from node_modules/ (says so and passes when Node is not installed;
              fails, saying to run `npm ci`, when the tools are not installed)
  scorers     scripts/scorer_snapshot.py --check: what the scorers and the run statistics return on
              made-up inputs, against the committed digests (a change there moves every score)

What this does not tell: accuracy on audio. A change that passes here still needs the scores
(scripts/scorecard.py: `run --only keys` and `--only reference-midi` need no GPU either, the rest does).

Usage:
  uv run scripts/quick_check.py [--only NAME ...] [--one-by-one]
      exit code: the number of checks that fail
"""

import argparse
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECKS = {
    "types": ["-m", "mypy"],
    "properties": ["scripts/theory_props_test.py"],
    "spec": ["scripts/spec_test.py"],
    "libraries": ["scripts/theory_libs_test.py"],
    "loop shape": ["scripts/loop_shape_test.py"],
    "scale": ["scripts/scale_test.py"],
    "snapshot": ["scripts/theory_snapshot.py", "--check"],
    "theory js": ["scripts/theory_js_test.py"],
    "page": ["scripts/page_test.py"],
    "exquis": ["scripts/exquis_files_test.py"],
    "guide": ["scripts/guide_page_test.py"],
    "sketch": ["scripts/sketch_page_test.py"],
    "npm": ["scripts/npm_test.py"],
    "scorers": ["scripts/scorer_snapshot.py", "--check"],
}
COUNT = re.compile(r"(\d+)/(\d+) as expected")  # a count a script prints: short of its total, the check fails
TAIL = 25  # lines of a failing check's output shown


def run(name):
    """-> (name, passed, seconds, the line that sums it up, output lines)"""
    start = time.perf_counter()
    done = subprocess.run([sys.executable, *CHECKS[name]], cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    said = [line for line in done.stdout.splitlines() if line.strip()]
    counts = [line.strip() for line in said if COUNT.search(line)]
    short = any(m[1] != m[2] for line in counts for m in COUNT.finditer(line))
    summary = "; ".join(counts) or (said[-1].strip() if said else "")
    lines = said + [line for line in done.stderr.splitlines() if line.strip()]
    return name, done.returncode == 0 and not short, time.perf_counter() - start, summary, lines


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--only", nargs="+", choices=list(CHECKS), metavar="NAME", help="some of: " + ", ".join(CHECKS))
    ap.add_argument("--one-by-one", action="store_true", help="one check at a time (the times are then each check's own)")
    args = ap.parse_args()
    names = args.only or list(CHECKS)
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=1 if args.one_by_one else len(names)) as pool:
        results = list(pool.map(run, names))
    fails = 0
    for name, passed, seconds, summary, lines in results:
        fails += not passed
        print(f"{'ok  ' if passed else 'FAIL'} {name:<11}{seconds:>6.1f} s  {summary}")
        if not passed:
            print("\n".join("       " + line for line in lines[-TAIL:]))
    print(f"{len(names) - fails}/{len(names)} checks pass ({time.perf_counter() - start:.0f} s)")
    sys.exit(fails)


if __name__ == "__main__":
    main()
