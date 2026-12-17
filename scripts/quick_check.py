"""Every check of the chord, key, loop and rhythm code that needs no audio, no model and no GPU, in one command.

For the minute after an edit: the checks run side by side on the CPU and each gets one line, with the
last line of its own output; a check that fails also prints the end of its output. They are the checks
CLAUDE.md asks for before and after a change to theory code:

  types       scripts/types_test.py: the typed modules of pyproject.toml, by ty and ruff, as strict as mypy's strict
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
  tree        scripts/tree_page_test.py: the harmony trees page's own logic (docs/tree.html: the trees read, the line
              of text, where the tree, arcs and bands are drawn) run in Node against the Python (says so and passes
              when Node is not installed)
  npm         scripts/npm_test.py: the browser files' types (TypeScript over their JSDoc, tsconfig.json) and the
              Vitest tests (scripts/*.test.mjs, among them the order of notions along the guides, a ratchet:
              scripts/term_order.test.mjs), from node_modules/ (says so and passes when Node is not installed;
              fails, saying to run `npm ci`, when the tools are not installed)
  scorers     scripts/scorer_snapshot.py --check: what the scorers and the run statistics return on
              made-up inputs, against the committed digests (a change there moves every score)

What this does not tell: accuracy on audio. A change that passes here still needs the scores
(scripts/scorecard.py: `run --only keys` and `--only reference-midi` need no GPU either, the rest does).

Only the checks a change concerns (--changed, --push). Each check watches files: the Python files its script
imports, followed through hearsight/ and scripts/ (read from their import lines, so a new import is watched at once),
and the other files it reads, listed by hand in WATCH (the pages, the browser code, the Exquis files, the spec, its
digests). A check runs when a file it watches changed; a change to this script, the hooks or the pinned dependencies
(pyproject.toml, uv.lock, package.json, package-lock.json) runs them all. The pre-push hook passes --push: git hands
it what is pushed, and each branch is compared with what the remote already has (a new branch with its merge base on
origin/main). A push to main runs them all, as does anything it cannot compare, and HEARSIGHT_ALL_CHECKS=1.
Before a milestone, a merge or when in doubt: run it with no option (all 15).

Not again what already passed (--changed, --push). A check that passes is noted in out/quick_check_passed.json with
a digest of what it read: the content of every file it watches (as above, in the working tree), of the files that
run every check, and the Python, Node and Lean found. With --changed or --push, a check concerned by the change whose
digest is still the one noted is not run again ("same as when it last passed"): a second push after a small fix runs
only what the fix touches. A run with no option runs every check whatever is noted (and notes those that pass);
--fresh does so with --changed or --push too. What it cannot see: a file a check reads that is neither imported nor
in WATCH (then add it there), and packages installed by hand at other versions than the lock files'.

Usage:
  uv run scripts/quick_check.py [--only NAME ...] [--one-by-one]
      exit code: the number of checks that fail
  uv run scripts/quick_check.py --changed [REV]
      only the checks concerned by the files changed since REV (default: the merge base with origin/main), the
      working tree's changes and new files included
  uv run scripts/quick_check.py --push [--dry-run] < (git's pre-push lines)
      the pre-push hook's: only the checks concerned by what is pushed (--dry-run: say which, run none)
  --fresh with either: run also the checks whose files are as when they last passed
  python3 scripts/quick_check.py --listed .github/workflows/quick-checks.yml
      whether the workflow's jobs name every check once (its own job; needs no package)
"""

import argparse
import ast
import fnmatch
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECKS = {
    "types": ["scripts/types_test.py"],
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
    "tree": ["scripts/tree_page_test.py"],
    "npm": ["scripts/npm_test.py"],
    "scorers": ["scripts/scorer_snapshot.py", "--check"],
}
# The files each check reads besides the Python its script imports (found from the import lines, `imports`): globs
# (fnmatch: * crosses folders), a path ending in / for everything under it
WATCH = {
    "types": ["*.py"],
    "properties": ["docs/", "exquis/", "models/"],
    "spec": ["spec/"],
    "libraries": [],
    "loop shape": [],
    "scale": [],
    "snapshot": ["exquis/", "models/", "scripts/theory_snapshot.digests.json"],
    "theory js": ["hearsight/webui/", "spec/"],
    "page": ["hearsight/webui/", "scripts/page_test.js", "exquis/"],
    "exquis": ["exquis/"],
    "guide": ["docs/", "hearsight/webui/", "scripts/guide_taps.mjs", "scripts/page_test.js", "scripts/sound_world.js", "exquis/"],
    "sketch": ["docs/", "hearsight/webui/"],
    "tree": ["docs/tree.html", "hearsight/webui/"],
    "npm": ["docs/", "hearsight/webui/", "scripts/*.mjs", "scripts/*.js", "scripts/term_order_baseline.json", "*.json",
            "*.mjs", "tsconfig*.json"],
    "scorers": ["scripts/scorer_snapshot.digests.json"],
}
# A change to these runs every check: how they are run, and what they run with
EVERYTHING = ["scripts/quick_check.py", ".githooks/", "pyproject.toml", "uv.lock", "package.json", "package-lock.json"]
PATHS = [ROOT, ROOT / "scripts", ROOT / "models" / "band", ROOT / "models" / "sep"]   # where `import x` finds ours
PASSED = ROOT / "out" / "quick_check_passed.json"   # {check: the digest of what it read when it last passed}
ZERO = "0" * 40   # git's name for no commit (a branch created or deleted)
COUNT = re.compile(r"(\d+)/(\d+) as expected")  # a count a script prints: short of its total, the check fails
TAIL = 25  # lines of a failing check's output shown
HEAVY_PARALLEL = {"properties", "spec", "snapshot", "theory js", "guide"}


def run(name, shared_jobs=None):
    """-> (name, passed, seconds, the line that sums it up, output lines)"""
    start = time.perf_counter()
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    if shared_jobs is not None:
        env.setdefault("HEARSIGHT_JOBS", shared_jobs)
        env.setdefault("SNAPSHOT_WORKERS", shared_jobs)
    done = subprocess.run([sys.executable, *CHECKS[name]], cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", env=env)
    said = [line for line in done.stdout.splitlines() if line.strip()]
    counts = [line.strip() for line in said if COUNT.search(line)]
    short = any(m[1] != m[2] for line in counts for m in COUNT.finditer(line))
    summary = "; ".join(counts) or (said[-1].strip() if said else "")
    lines = said + [line for line in done.stderr.splitlines() if line.strip()]
    return name, done.returncode == 0 and not short, time.perf_counter() - start, summary, lines


def module_file(name):
    """The repository's file of a module imported as `name`, or None for one from elsewhere: hearsight's modules and
    packages, and the neighbours of the scripts and of the models' runners imported by their bare names (the folders
    the scripts put on their path). (No module here imports with dots.)"""
    for base in PATHS:
        path = base.joinpath(*name.split("."))
        for f in (path.with_suffix(".py"), path / "__init__.py"):
            if f.is_file():
                return f
    return None


def imports(script):
    """The repository's Python files `script` runs: itself, every module it imports, and theirs (any import line, also
    one inside a function), as paths from the root with /."""
    seen, todo = set(), [ROOT / script]
    while todo:
        f = todo.pop()
        if f in seen:
            continue
        seen.add(f)
        try:
            tree = ast.parse(f.read_text(encoding="utf-8"))
        except (OSError, SyntaxError, ValueError):
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
                names = [node.module] + [f"{node.module}.{a.name}" for a in node.names]   # a module, or one of its own
            else:
                continue
            todo += [m for m in map(module_file, names) if m]
    return {f.relative_to(ROOT).as_posix() for f in seen}


def watched(pattern, path):
    return path.startswith(pattern) if pattern.endswith("/") else fnmatch.fnmatch(path, pattern)


def everything(changed):
    """The first of the files `changed` that runs every check (EVERYTHING), or None."""
    return next((f for f in changed for p in EVERYTHING if watched(p, f)), None)


def concerned(changed):
    """The checks that the files `changed` (paths from the root, with /) concern, in CHECKS' order, and why each runs:
    {name: the first file it watches that changed}."""
    if everything(changed):
        return {name: everything(changed) for name in CHECKS}
    why = {}
    for name, args in CHECKS.items():
        own = imports(args[0])
        hit = next((f for f in changed if f in own or any(watched(p, f) for p in WATCH[name])), None)
        if hit:
            why[name] = hit
    return why


def git(*args):
    """git's answer, its lines, or None when it fails (not a repository, a commit it does not have)."""
    done = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return done.stdout.splitlines() if done.returncode == 0 else None


def merge_base(rev):
    base = git("merge-base", rev, "origin/main")
    return base[0] if base else None


def changed_since(rev):
    """The files changed since `rev` (default: the merge base with origin/main), the working tree's and new files
    included; None when there is nothing to compare with."""
    base = rev or merge_base("HEAD")
    files = base and git("diff", "--name-only", base)
    new = git("ls-files", "--others", "--exclude-standard")
    return None if files is None or new is None else sorted(set(files) | set(new))


def pushed(lines):
    """The files changed by what is pushed, from git's pre-push lines ("<local ref> <local sha> <remote ref> <remote
    sha>"), or None when every check is to run: a push to main, or a branch it cannot compare (its remote commit not
    here, no origin/main to start a new branch from)."""
    files = set()
    for line in lines:
        parts = line.split()
        if len(parts) != 4:
            continue
        _, local, remote_ref, remote = parts
        if local == ZERO:          # a branch deleted: nothing to check
            continue
        if remote_ref == "refs/heads/main":
            return None
        base = remote if remote != ZERO and git("cat-file", "-e", f"{remote}^{{commit}}") is not None else merge_base(local)
        diff = base and git("diff", "--name-only", base, local)
        if diff is None:
            return None
        files.update(diff)
    return sorted(files)


def digests(names):
    """{check: a digest of what it reads now}: the content of each file of the working tree it watches (its script's
    imports and WATCH) or that runs every check, with its path, and the tools found (this Python, node, lake). None
    for all when git cannot list the files."""
    files = git("ls-files", "--cached", "--others", "--exclude-standard")
    if files is None:
        return dict.fromkeys(names)
    tools = f"{sys.version}|{shutil.which('node')}|{shutil.which('lake')}"
    content: dict[str, bytes] = {}

    def of(path):
        if path not in content:
            try:
                content[path] = hashlib.sha256((ROOT / path).read_bytes()).digest()
            except OSError:   # listed but deleted in the working tree
                content[path] = b"gone"
        return content[path]
    out = {}
    for name in names:
        own = imports(CHECKS[name][0])
        h = hashlib.sha256(tools.encode())
        for f in sorted(set(files)):
            if f in own or any(watched(p, f) for p in WATCH[name] + EVERYTHING):
                h.update(f.encode() + b"\0" + of(f))
        out[name] = h.hexdigest()
    return out


def noted():
    """What PASSED holds, {} when it is missing or unreadable."""
    try:
        got = json.loads(PASSED.read_text(encoding="utf-8"))
        return got if isinstance(got, dict) else {}
    except (OSError, ValueError):
        return {}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--only", nargs="+", choices=list(CHECKS), metavar="NAME", help="some of: " + ", ".join(CHECKS))
    ap.add_argument("--one-by-one", action="store_true", help="one check at a time (the times are then each check's own)")
    ap.add_argument("--changed", nargs="?", const="", metavar="REV",
                    help="only the checks concerned by the files changed since REV (default: the merge base with origin/main)")
    ap.add_argument("--push", action="store_true", help="the pre-push hook's: git's lines on stdin, only the checks concerned")
    ap.add_argument("--dry-run", action="store_true", help="with --changed or --push: say which checks would run, run none")
    ap.add_argument("--fresh", action="store_true", help="with --changed or --push: run also what passed on the same files")
    ap.add_argument("--listed", type=Path, metavar="WORKFLOW",
                    help="say whether every check is named once on the `checks:` lines of a workflow file, and stop")
    args = ap.parse_args()
    if args.listed:
        words = re.findall(r'"([^"]+)"|([\w-]+)', " ".join(m[1] for m in re.finditer(
            r"^[ \t]*checks:[ \t]*(\S.*)$", args.listed.read_text(encoding="utf-8"), re.M)).replace("'", " "))
        found = sorted(a or b for a, b in words)
        print(f"{args.listed}: {len(found)} checks named" + ("" if found == sorted(CHECKS) else
              f", not each of the {len(CHECKS)} once (missing: {sorted(set(CHECKS) - set(found))}, "
              f"unknown or twice: {sorted(x for x in found if x not in CHECKS or found.count(x) > 1)})"))
        sys.exit(found != sorted(CHECKS))
    names = args.only or list(CHECKS)
    now = digests(names)   # before anything runs: what the checks are about to read
    if (args.changed is not None or args.push) and not os.environ.get("HEARSIGHT_ALL_CHECKS"):
        files = pushed(sys.stdin.read().splitlines()) if args.push else changed_since(args.changed or None)
        if files is None:
            print("every check: a push to main, or nothing to compare the changes with")
        elif everything(files):
            print(f"every check: {everything(files)} changed")
        else:
            why = concerned(files)
            names = [n for n in names if n in why]
            skipped = [n for n in CHECKS if n not in why]
            print(f"{len(names)} of {len(CHECKS)} checks concern the {len(files)} files changed"
                  + (f" (skipped: {', '.join(skipped)})" if skipped else ""))
            for n in names:
                print(f"     {n:<11}{why[n]}")
        if not args.fresh:
            before = noted()
            same = [n for n in names if now[n] and before.get(n) == now[n]]
            names = [n for n in names if n not in same]
            if same:
                print(f"same as when it last passed, not run again: {', '.join(same)}")
        if args.dry_run or not names:
            sys.exit(0)
    start = time.perf_counter()
    workers = 1 if args.one_by_one else min(len(names), max(4, os.cpu_count() or 4))
    shared_jobs = str(max(2, (os.cpu_count() or 4) // 2)) if (not args.one_by_one and sum(n in HEAVY_PARALLEL for n in names) > 1) else None
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(lambda n: run(n, shared_jobs), names))
    fails = 0
    for name, passed, seconds, summary, lines in results:
        fails += not passed
        print(f"{'ok  ' if passed else 'FAIL'} {name:<11}{seconds:>6.1f} s  {summary}")
        if not passed:
            print("\n".join("       " + line for line in lines[-TAIL:]))
    after = digests(names)   # a file edited during the run: its check's pass is not noted
    ok = {name: now[name] for name, passed, *_ in results if passed and now[name] and after[name] == now[name]}
    kept = {n: d for n, d in noted().items() if n in CHECKS and n not in names}
    PASSED.parent.mkdir(exist_ok=True)
    PASSED.write_text(json.dumps({**kept, **ok}, indent=1) + "\n", encoding="utf-8")
    print(f"{len(names) - fails}/{len(names)} checks pass ({time.perf_counter() - start:.0f} s)")
    sys.exit(fails)


if __name__ == "__main__":
    main()
