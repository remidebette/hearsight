"""Check the harmony trees page (docs/tree.html) against the Python, outside the browser.

The page keeps no music theory of its own: its script `treeMusic` (the `tree-music` block, which needs no document)
reads every rule from hearsight/webui/theory.js. This script runs that function in Node on its examples and on
made-up progressions (seeded: 2 to 12 chords of every quality of the tables, slash chords now and then, lengths of a
quarter of a bar to four bars, 3 or 4 beats a bar, the 12 tonics major and minor, the rhythm and the pop steps on and off) and
checks what comes back against hearsight/, one line per kind:

  trees        the three readings: each chord read on the chain of fifths from its name in the key
               (waiting.chord_of), the strengths from the bars (harmony_tree.strengths), the cheapest trees
               (harmony_tree.trees, the rhythm's cost 0 when the rhythm is off) as brackets, costs and rules; the tree
               with the rhythm switched the other way; the chords no rule knows
  text         the line of a progression read back gives the same key and chords (every case above); typed lines
               with names not read, a key, lengths, separators; the start is the first example, in its own key
  drawing      where each view draws (tree, arcs, bands): every part of the tree once, inside the width, each chord
               after the one before by its bars; a join's node above its two parts; an arc from the chord before the
               cut (the one that waits) to the head, no higher than the most; bands of a row never overlapping
  edits        a chord's length changed (null when the same or not a length)
  forms        the two blues examples are the Blues tab's forms on C (shapes.BLUES_FORMS, then the first chord again),
               and what the rules make of them: the jazz blues has a tree with no unexplained join among its three
               readings, and with the rhythm off its cheapest has none, headed by its last chord, C7 (its ♯iv°7 waits by
               the passing °7, its F7s by the pop step IV → I); the Bird blues, the rhythm off, has one, Am7 waiting
               for the end (Am7 → A♭7, a ii7 before the tritone substitute of its V7, is no rule), its falling
               dominants joined by the half-step V7
  own theory   the page's scripts hold no table or rule of their own (no "% 12", no rule names in code paths
               besides the words shown), read Theory's functions and use the guides' shared parts (TheoryPages.run,
               GuideSound.strike, GuideExquis.show), no sound or keyboard of their own

What is not checked here: the drawing as it looks, and the sound (looked at in a browser). The page's top block and
shared parts are scripts/guide_page_test.py's.

Node is needed: without it the script says so and passes. About 2 s.

Usage:
  uv run scripts/tree_page_test.py [-v]
      exit code: the number of kinds that fail
"""

import argparse
import json
import random
import re
import shutil
import subprocess
import sys
import time
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight import harmony_tree, modes, moves, shapes, waiting  # noqa: E402
from hearsight.pitch import PitchClass, up  # noqa: E402

PAGE = ROOT / "docs" / "tree.html"
MUSIC = re.compile(r'<script id="tree-music">(.*?)</script>', re.S)
PAGE_SCRIPT = re.compile(r"<script>\n// -{10,} the page\n(.*?)</script>", re.S)

# Runs the page's treeMusic on the cases sent ({code, theory, cases, texts}); what each function gives
RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", async () => {
  const { code, theory, cases, texts } = JSON.parse(input);
  const T = await import(require("node:url").pathToFileURL(theory).href);
  const M = new Function(code + "\nreturn treeMusic;")()(T);
  const t0 = Date.now();
  const tree = (tr, n) => tr && { text: T.treeText(tr, [...Array(n).keys()].map(String)), cost: tr.cost,
    whys: T.treeParts(tr).map((p) => p.why ?? null) };
  const run = (st) => {
    const key = M.keyOf(st), r = M.readings(st), n = st.chords.length;
    const views = {};
    for (const view of ["tree", "arcs", "bands"]) {
      const at = M.place(st, r.trees[0], view);
      views[view] = { width: at.width, height: at.height, cellY: at.cellY, xs: at.xs,
        nodes: at.nodes.map((d) => ({ lo: d.p.lo, hi: d.p.hi, join: !!d.p.left, x: d.x, y: d.y })),
        arcs: at.arcs.map((d) => ({ cut: d.p.cut, hi: d.p.hi, a: d.a, b: d.b, h: d.h })),
        bands: at.bands.map((d) => ({ lo: d.p.lo, hi: d.p.hi, r: d.r, x: d.x, w: d.w })) };
    }
    return { names: key.names, tones: st.chords.map((c) => T.TABLES.qualities[c.q].tones),
      trees: r.trees.map((x) => tree(x, n)), other: tree(r.other, n), strong: r.strong, unread: r.unread,
      line: M.line(st), back: M.parse(M.line(st)), views };
  };
  const base = { tempo: 100, view: "tree", sel: 0, part: null, reading: 0 };
  const examples = M.EXAMPLES.map((e) => ({ id: e.id, pop: !!e.pop, st: { ...M.fromLine(e.line, { ...base, tonic: 0, minor: false, meter: 4, rhythm: true }), pop: !!e.pop } }));
  const out = {
    examples: examples.map((e) => ({ id: e.id, st: e.st, got: run(e.st) })),
    cases: cases.map((c) => run({ ...base, ...c })),
    texts: texts.map((x) => M.parse(x)),
    start: M.start(9, true),
  };
  const st = M.start(0, false);
  out.edits = { two: M.edits.bars(st, 1, 2), same: M.edits.bars(st, 1, 1), bad: M.edits.bars(st, 1, 5), out: M.edits.bars(st, 40, 2),
    untouched: st.chords.map((c) => c.bars) };
  out.ARC = { most: 220 };
  out.ms = Date.now() - t0;
  process.stdout.write(JSON.stringify(out));
});
"""

QUALITIES = ["", "m", "7", "maj7", "m7", "m7♭5", "dim", "dim7", "sus4", "aug", "6", "m6", "9", "7♭9", "add9"]
LENGTHS = [Fraction(1, 4), Fraction(1, 2), Fraction(1), Fraction(2), Fraction(3), Fraction(4)]

TEXTS = ["C major: C Am F G", "A minor: Am*2 Dm E7 Am", "Dm7, G7 | Cmaj7*1/2 -> Am", "C Xyz G", "Q major: C G",
         "C*5 G*1/2*2", "E♭ minor: E♭m B♭7", ""]


def make_cases(seed: int = 11, count: int = 240) -> list[dict]:
    """Made-up progressions: mostly plain triads and sevenths of the key's neighbourhood, any quality now and then."""
    rng = random.Random(seed)
    cases = []
    while len(cases) < count:
        n = rng.randint(2, 12)
        chords = []
        for _ in range(n):
            q = rng.choice(QUALITIES[:6]) if rng.random() < 0.8 else rng.choice(QUALITIES)
            bass = rng.randrange(12) if rng.random() < 0.08 else None
            bars = float(rng.choice(LENGTHS)) if rng.random() < 0.4 else 1
            chords.append({"root": rng.randrange(12), "q": q, "bass": bass, "bars": bars})
        cases.append({"tonic": rng.randrange(12), "minor": rng.random() < 0.4, "meter": rng.choice([4, 4, 3]),
                      "rhythm": rng.random() < 0.75, "pop": rng.random() < 0.3, "chords": chords})
    return cases


def read_chords(st: dict, names: list[str], tones: list) -> list:
    """The chords on the chain of fifths, each root named as the key writes the chord (moves.chord_names)."""
    tonic = PitchClass(st["tonic"])
    scale = [up(tonic, d) for d in modes.steps("minor" if st["minor"] else "major")]
    return [waiting.chord_of(moves.chord_names(PitchClass(c["root"]), c["q"], tonic, scale, names)[c["root"]], ts)
            for c, ts in zip(st["chords"], tones, strict=True)]


def python_reading(st: dict, names: list[str], tones: list) -> dict:
    """The readings the Python gives for a progression, in the page's shape."""
    mode = "minor" if st["minor"] else "major"
    key = waiting.Key(waiting.place_of_name(names[st["tonic"]]), mode)
    chords = read_chords(st, names, tones)
    beats = [Fraction(c["bars"]).limit_denominator(8) * st["meter"] for c in st["chords"]]
    strong = harmony_tree.strengths(beats, Fraction(st["meter"]))
    clock = waiting.CLOCKS[12]
    n = len(chords)

    def costs(on: bool) -> harmony_tree.Costs:
        return harmony_tree.Costs() if on else harmony_tree.Costs(rhythm=0.0)

    def shape(t: harmony_tree.Tree) -> dict:
        return {"text": t.text([str(i) for i in range(n)]), "cost": t.cost, "whys": [p.why for p in t.parts()]}
    trees = harmony_tree.trees(chords, strong, key, clock, st["pop"], costs(st["rhythm"]), 3)
    other = harmony_tree.trees(chords, strong, key, clock, st["pop"], costs(not st["rhythm"]), 1)
    return {"trees": [shape(t) for t in trees], "other": shape(other[0]) if other else None, "strong": strong,
            "unread": [i for i, c in enumerate(chords) if c is None]}


def same_tree(a, b) -> bool:
    if a is None or b is None:
        return a is b
    return a["text"] == b["text"] and abs(a["cost"] - b["cost"]) < 1e-9 and a["whys"] == b["whys"]


def check_trees(cases, got) -> tuple[list[str], int]:
    bad, n = [], 0
    every = [(e["st"], e["got"], e["id"]) for e in got["examples"]] + [(c, g, g["line"]) for c, g in zip(cases, got["cases"], strict=True)]
    for st, g, label in every:
        n += 1
        want = python_reading(st, g["names"], g["tones"])
        unread = [i for i, c in enumerate(st["chords"]) if i in want["unread"]]
        if (g["strong"] != want["strong"] or len(g["trees"]) != len(want["trees"])
                or not all(same_tree(a, b) for a, b in zip(g["trees"], want["trees"], strict=False))
                or not same_tree(g["other"], want["other"]) or len(g["unread"]) != len(unread)):
            bad.append(f"{label}: page {g['strong']} {[t['text'] for t in g['trees']]}, "
                       f"Python {want['strong']} {[t['text'] for t in want['trees']]}")
    return bad, n


def check_forms(got) -> tuple[list[str], int]:
    """The blues examples against shapes.BLUES_FORMS, and their trees (the module docstring)."""
    bad, n = [], 0
    examples = {e["id"]: e for e in got["examples"]}
    for ex, form, want, move in (("jazzblues", "Jazz blues", None, "passing °7"),
                                 ("birdblues", "Bird blues", [("Am7", "Cmaj7")], "half-step V7")):
        n += 1
        e = examples.get(ex)
        if e is None:
            bad.append(f"no example {ex}")
            continue
        g = e["got"]
        bars = next(f for f in shapes.BLUES_FORMS if f.name == form).bars
        chords = read_chords(e["st"], g["names"], g["tones"])
        named = [waiting.name(c.place) + waiting.QUALITY[(c.family, c.seventh)] if c else "?" for c in chords]
        on_c = [waiting.name(waiting.place_of(int(d))) + s for b in bars for d, s in b]
        lengths = [Fraction(1, len(b)) for b in bars for _ in b]
        if named != on_c + on_c[:1] or [Fraction(c["bars"]) for c in e["st"]["chords"]] != lengths + [Fraction(1)]:
            bad.append(f"{ex}: {' '.join(named)}, not the {form} on C and its first chord again")
            continue
        key, clock, beats = waiting.Key(0, "major"), waiting.CLOCKS[12], [Fraction(4) * x for x in lengths + [Fraction(1)]]
        strong = harmony_tree.strengths(beats, Fraction(4))

        def unexplained(t: harmony_tree.Tree, names: list[str] = named) -> list[tuple[str, str]]:
            return [(names[p.cut - 1], names[p.hi - 1]) for p in t.parts() if p.cut is not None and p.why is None]
        rhythm = harmony_tree.trees(chords, strong, key, clock, True)
        flat = harmony_tree.trees(chords, strong, key, clock, True, harmony_tree.Costs(rhythm=0.0), 1)[0]
        if want is None and (all(unexplained(t) for t in rhythm) or unexplained(flat)):
            bad.append(f"{ex}: unexplained joins {[unexplained(t) for t in rhythm]}, the rhythm off {unexplained(flat)}")
        if want is not None and unexplained(flat) != want:
            bad.append(f"{ex}: the rhythm off, unexplained joins {unexplained(flat)}, not {want}")
        if not any(p.why == move for p in flat.parts()):
            bad.append(f"{ex}: no {move} in its tree, the rhythm off")
    return bad, n


def check_text(cases, got) -> tuple[list[str], int]:
    bad, n = [], 0
    for case, g in zip(cases, got["cases"], strict=True):
        n += 1
        back = g["back"]
        want = [[c["root"], c["q"], c["bass"], c["bars"]] for c in case["chords"]]
        mine = [[c["root"], c["q"], c["bass"], c["bars"]] for c in back["chords"]]
        if back["unread"] or back["key"] != {"tonic": case["tonic"], "minor": case["minor"]} or mine != want:
            bad.append(f"'{g['line']}' read back as {back}")
    expected = {
        "C major: C Am F G": ({"tonic": 0, "minor": False}, [[0, "", None, 1], [9, "m", None, 1], [5, "", None, 1], [7, "", None, 1]], []),
        "A minor: Am*2 Dm E7 Am": ({"tonic": 9, "minor": True}, [[9, "m", None, 2], [2, "m", None, 1], [4, "7", None, 1], [9, "m", None, 1]], []),
        "Dm7, G7 | Cmaj7*1/2 -> Am": (None, [[2, "m7", None, 1], [7, "7", None, 1], [0, "maj7", None, 0.5], [9, "m", None, 1]], []),
        "C Xyz G": (None, [[0, "", None, 1], [7, "", None, 1]], ["Xyz"]),
        "Q major: C G": (None, [[0, "", None, 1], [7, "", None, 1]], ["Q major:"]),
        "C*5 G*1/2*2": (None, [], ["C*5", "G*1/2*2"]),
        "E♭ minor: E♭m B♭7": ({"tonic": 3, "minor": True}, [[3, "m", None, 1], [10, "7", None, 1]], []),
        "": (None, [], []),
    }
    for text, g in zip(TEXTS, got["texts"], strict=True):
        n += 1
        mine = (g["key"], [[c["root"], c["q"], c["bass"], c["bars"]] for c in g["chords"]], g["unread"])
        if mine != expected[text]:
            bad.append(f"'{text}' read as {mine}, expected {expected[text]}")
    n += 1
    start = got["start"]
    if (start["tonic"], start["minor"], len(start["chords"])) != (0, False, 10):
        bad.append(f"the start {start['tonic'], start['minor']}, {len(start['chords'])} chords: not the first example in its own key")
    return bad, n


def check_drawing(cases, got) -> tuple[list[str], int]:
    bad, n = [], 0
    every = [(e["st"], e["got"]) for e in got["examples"]] + list(zip(cases, got["cases"], strict=True))
    for st, g in every:
        size = len(st["chords"])
        tree = g["trees"][0]
        joins = tree["text"].count("(") if tree else 0
        for view, at in g["views"].items():
            n += 1
            label = f"{g['line']} ({view})"
            xs = at["xs"]
            for i in range(1, size):
                if abs(xs[i]["x"] - (xs[i - 1]["x"] + xs[i - 1]["w"])) > 1e-6 or xs[i]["w"] <= 0:
                    bad.append(f"{label}: chord {i} not after chord {i - 1} by its bars")
            if xs[-1]["x"] + xs[-1]["w"] > at["width"] + 1e-6 or at["height"] <= at["cellY"]:
                bad.append(f"{label}: chords outside the drawing")
            if view == "tree":
                nodes = at["nodes"]
                spans = sorted((d["lo"], d["hi"]) for d in nodes)
                if len(nodes) != 2 * size - 1 or len(set(spans)) != len(spans):
                    bad.append(f"{label}: {len(nodes)} nodes for {size} chords")
                for d in nodes:
                    if not 0 <= d["x"] <= at["width"]:
                        bad.append(f"{label}: node {d['lo']}-{d['hi']} outside")
                    if d["join"]:
                        below = [e for e in nodes if e["lo"] >= d["lo"] and e["hi"] <= d["hi"] and (e["lo"], e["hi"]) != (d["lo"], d["hi"])]
                        if any(e["y"] <= d["y"] for e in below):
                            bad.append(f"{label}: a part of {d['lo']}-{d['hi']} drawn above it")
                    elif d["y"] != at["cellY"]:
                        bad.append(f"{label}: chord {d['lo']} not on the chords' row")
            elif view == "arcs":
                if len(at["arcs"]) != joins:
                    bad.append(f"{label}: {len(at['arcs'])} arcs for {joins} joins")
                for d in at["arcs"]:
                    mids = [x["x"] + x["w"] / 2 for x in xs]
                    if abs(d["a"] - mids[d["cut"] - 1]) > 1e-6 or abs(d["b"] - mids[d["hi"] - 1]) > 1e-6:
                        bad.append(f"{label}: arc of the cut at {d['cut']} not from the chord that waits to the head")
                    if not (d["a"] < d["b"] and 0 < d["h"] <= got["ARC"]["most"] and d["h"] < at["cellY"]):
                        bad.append(f"{label}: arc {d}")
            else:
                if len(at["bands"]) != joins:
                    bad.append(f"{label}: {len(at['bands'])} bands for {joins} joins")
                for a in at["bands"]:
                    for b in at["bands"]:
                        if a is not b and a["r"] == b["r"] and not (a["hi"] <= b["lo"] or b["hi"] <= a["lo"]):
                            bad.append(f"{label}: bands {a['lo']}-{a['hi']} and {b['lo']}-{b['hi']} overlap")
                    if a["w"] <= 0:
                        bad.append(f"{label}: band {a['lo']}-{a['hi']} has no width")
    return bad, n


def check_edits(got) -> tuple[list[str], int]:
    e, bad = got["edits"], []
    if not e["two"] or e["two"]["chords"][1]["bars"] != 2 or [c["bars"] for c in e["two"]["chords"]][2:] != e["untouched"][2:]:
        bad.append(f"length 2 on the second chord gave {e['two']}")
    for name in ("same", "bad", "out"):
        if e[name] is not None:
            bad.append(f"edit '{name}' changed something")
    if e["untouched"][1] != 1:
        bad.append("an edit changed the progression it was given")
    return bad, 5


def check_own_theory() -> tuple[list[str], int]:
    """The page's scripts hold no table or rule of the music theory: they read Theory's."""
    text = PAGE.read_text(encoding="utf-8")
    code = MUSIC.search(text).group(1) + PAGE_SCRIPT.search(text).group(1)
    bad = []
    for pattern, what in ((r"%\s*12\b", "a bare % 12"), (r"\[\s*0\s*,\s*[34]\s*,\s*7\s*\]", "a triad's notes"),
                          (r"requestMIDIAccess|/api/lights", "a keyboard reached"), (r"createOscillator", "an oscillator"),
                          (r"\b(1008|2239|495|2617)\b", "a split rate written out"), (r"\bdep\(", "a waiting rule called itself")):
        if re.search(pattern, code):
            bad.append(f"tree.html holds {what} ({pattern})")
    used = ("T.harmonyTrees(", "T.treeStrengths(", "T.treeParts(", "T.treeText(", "T.waitChordOf(", "T.placeOfName(",
            "T.typedChart(", "T.shapeName(", "T.keyChord(", "T.key(")
    for name in used:
        if name not in code:
            bad.append(f"tree.html does not read {name}")
    wired = ("GuideExquis.show(", "GuideSound.strike(", "TheoryPages.run(", 'src="theory_pages.js"', 'href="theory_pages.css"')
    for name in wired:
        if name not in text:
            bad.append(f"tree.html does not use {name}")
    for own, what in (("GuideSound.ready(", "waits for samples itself (a tap must strike at once)"),
                      ("theme-btn\").onclick", "its own light / dark button"), ("GuideSound.controls(", "its own sound menus")):
        if own in code:
            bad.append(f"tree.html {what}")
    return bad, 6 + len(used) + len(wired) + 3


def report(name, problems, total, extra="", verbose=False):
    print(f"{name:<12} {total - len(problems)}/{total} as expected{extra}")
    for p in problems[: None if verbose else 6]:
        print(f"    {p}")
    if not verbose and len(problems) > 6:
        print(f"    ... {len(problems) - 6} more (-v)")
    return not problems


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("-v", "--verbose", action="store_true", help="every disagreement")
    args = ap.parse_args()
    node = shutil.which("node")
    if not node:
        print("Node is not installed (no node on PATH): the harmony trees page's code is not checked")
        sys.exit(0)
    start = time.perf_counter()
    text = PAGE.read_text(encoding="utf-8")
    code = MUSIC.search(text)
    if not code:
        sys.exit("docs/tree.html: no tree-music script")
    cases = make_cases()
    request = {"code": code.group(1), "theory": str(ROOT / "hearsight" / "webui" / "theory.js"), "cases": cases, "texts": TEXTS}
    done = subprocess.run([node, "-e", RUNNER], input=json.dumps(request, ensure_ascii=False), capture_output=True,
                          text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        print(done.stderr)
        sys.exit(f"the page's treeMusic failed in Node (code {done.returncode})")
    got = json.loads(done.stdout)
    passed = []
    for name, (bad, n), extra in (
            ("trees", check_trees(cases, got), " (strengths, the three cheapest trees, the other with the rhythm switched)"),
            ("text", check_text(cases, got), " (a progression's line read back; typed lines)"),
            ("drawing", check_drawing(cases, got), " (tree, arcs and bands: every part once, inside, in order)"),
            ("edits", check_edits(got), ""),
            ("forms", check_forms(got), " (the blues examples: the Blues tab's forms, and their trees)"),
            ("own theory", check_own_theory(), " (no rule of the page's own)")):
        passed.append(report(name, bad, n, extra, args.verbose))
    print(f"{sum(passed)}/{len(passed)} kinds pass ({time.perf_counter() - start:.1f} s; in Node {got['ms'] / 1000:.1f} s)")
    sys.exit(len(passed) - sum(passed))


if __name__ == "__main__":
    main()
