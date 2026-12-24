"""What the sketchpad offers on real progressions: each section of the private songs' charts typed into docs/sketch.html's
own music logic (docs/sketch_music.js, run in Node), and "What to try" read at every chord.

The question: in the middle of a progression, does the page offer interesting alternatives? Two situations:

  in place   the whole loop is there and a chord inside it is chosen: which other chords are offered in its place
  next       the progression is being written and stops at a chord: which chords are offered after it

"Interesting" is an ear's word; what is counted here is whether music people made goes there. Every count about a song
leaves that song out:

  played     an alternative another song plays between the same two neighbours (in place), or after the same two chords
             (next). Chords are compared as triads (Cmaj7 and C7 are C; sus and power chords by their root alone) and by their distances, whatever the key. The charts are few, so most good ideas are not found
             there: `played` is a floor, to compare with the same count on every triad (the 24 major and minor ones, 23
             without the chord there) and on the key's own chords, not a share of good suggestions
  found      the other way round: of what the other songs play in that spot, the share the page offers, in all and
             among the items shown before "More"
  own next   (next) the song's own next chord is among those offered, or is the one the page names as the loop's own
             (`there`: a piece that stops is read as a loop, and where songs go on to its first chord the page names it
             instead of offering it; it counts here as one more chord offered, under "songs", before "More"); the moves most often missed are listed, by the
             number of songs that make them

A section is read from the community source, else the heard one (hearsight/chordfile.py), in its first key as major or
minor (by the scale's third, as the page has only those two), a chord repeated in a row made one, a loop written out
several times cut to one round, at most 24 chords. A length the page has not (half a bar, 1, 2) goes to the nearest.
The songs set aside (results.split) are left out: this is for improving the page.

Limits: the charts are a community's, mostly not checked by ear; what is offered is counted, never heard. The report
with the songs' names goes to the private folder's out/ (hearsight/paths.py), what is printed names none.

Usage:
  uv run scripts/sketch_songs.py [--pop] [--style STYLE] [--heard] [--song NAME] [--base URL]
      --style  Where songs go next with this style only (hearsight/schemas.py STYLES; default: all)
      --heard  only the spots of the songs listened to (one with a listening verdict from the user); the other songs
               are still what "played" compares with
      --pop    with What waits' "pop and rock steps" on
      --song   one song only, its spots printed (its name and chords: keep that output private)
      --base   the site the report's links open (default https://hearsight.app/)
Needs Node and the private folder (HEARSIGHT_PRIVATE). A few seconds.
"""

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight import chordfile, paths, results, schemas, songs  # noqa: E402

MAX, LENGTHS = 24, (0.5, 1, 2)   # as docs/sketch_music.js has them
MINOR_THIRD = {"minor", "dorian", "phrygian", "harmonicminor", "melodicminor", "locrian", "aeolian"}
FEW = int(re.search(r"\bFEW = (\d+)", (ROOT / "docs" / "sketch.html").read_text(encoding="utf-8")).group(1))

# Each section's line read by the page's parse, then its tries at each chord: whole, and stopped at that chord
RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", async () => {
  const { code, theory, lines, pop, style } = JSON.parse(input);
  const T = await import(require("node:url").pathToFileURL(theory).href);
  const S = new Function(code + "\nreturn sketchMusic;")()(T);
  // by the third, then the fifth of a minor one: Cmaj7 and C7 are C, Bm7b5 is Bdim, Csus4 and C5 have none
  const family = (q) => { const d = S.tonesOf(S.chord(0, q)); return d.includes(4) ? "maj" : !d.includes(3) ? "open" : d.includes(6) && !d.includes(7) ? "dim" : "min"; };
  const row = (c) => [c.root, family(c.q), S.nameOf(names, c)];
  let names = null;
  const out = lines.map((text) => {
    const got = S.parse(text);
    if (!got.key || got.chords.length < S.LOOP) return { unread: got.unread, chords: [], line: "" };
    const st = { ...S.start(got.key.tonic, got.key.minor), chords: got.chords.slice(0, S.MAX), sel: 0 };
    names = S.keyOf(st);
    const offers = (s) => S.tries(s, pop, style).map((g) => ({ id: g.id, items: g.items.map((x) => ({ label: x.label, chords: x.chords.map(row), sel: x.sel })),
    there: g.there ? row(s.chords.find((c) => S.nameOf(names, c) === g.there)) : null }));
    return { unread: got.unread, line: S.line(st), chords: st.chords.map(row), tonic: st.tonic, minor: st.minor,
      own: T.keyChords(st.tonic, names.scale).map(([r, k]) => [r, k]),
      whole: st.chords.map((_, i) => offers({ ...st, sel: i })),
      begun: st.chords.map((_, i) => (i + 1 < S.LOOP ? null : offers({ ...st, chords: st.chords.slice(0, i + 1), sel: i }))) };
  });
  process.stdout.write(JSON.stringify(out));
});
"""


def one_round(chords):
    """A loop written out several times, cut to one round: the shortest beginning whose repeats give the whole (its
    last round may be cut short)."""
    for n in range(2, len(chords) // 2 + 1):
        if all(c == chords[i % n] for i, c in enumerate(chords)):
            return chords[:n]
    return chords


def section_line(section):
    """A section as the line a user would type ("A minor: Am F*2 C G"), or None with no key or under two chords."""
    if not section.get("keys"):
        return None
    key, bar = section["keys"][0], section.get("beats_per_bar") or 4
    chords = []
    for c in section["chords"]:
        name = c["name"].rstrip("?").replace(" ", "")
        if name in ("N", "X", ""):
            continue
        if chords and chords[-1][0] == name:
            chords[-1][1] += c.get("beats", bar) / bar
        else:
            chords.append([name, c.get("beats", bar) / bar])
    chords = one_round([(n, min(LENGTHS, key=lambda x: abs(x - b))) for n, b in chords])[:MAX]
    if len(chords) < 2:
        return None
    mode = "minor" if key["scale"].lower().replace(" ", "") in MINOR_THIRD else "major"
    said = " ".join(n + {0.5: "*1/2", 1: "", 2: "*2"}[b] for n, b in chords)
    return f"{key['tonic']} {mode}: {said}"


def step(a, b):
    """The way from one chord to the next, whatever the key: both families and the distance between the roots."""
    return a[1], (b[0] - a[0]) % note_count(), b[1]


def note_count():
    return 12   # the charts and the page are written on 12 notes


def spots_of(chords):
    """[(i, the chord before, the chord, the one after)] inside a loop: neither its first nor its last chord."""
    return [(i, chords[i - 1], chords[i], chords[i + 1]) for i in range(1, len(chords) - 1)]


def table(read):
    """What the songs play: {(the two neighbours' step): {chord from the one before: songs}} for a chord between two
    others, and {(two chords' step): {next chord from the second: songs}}."""
    between, after = defaultdict(lambda: defaultdict(set)), defaultdict(lambda: defaultdict(set))
    for song, got in read:
        for _, a, x, b in spots_of(got["chords"]):
            between[step(a, b)][step(a, x)[1:]].add(song)
            after[step(a, x)][step(x, b)[1:]].add(song)
    return between, after


def others(found, song):
    """The chords of a table's entry that a song other than this one plays."""
    return {c for c, by in found.items() if by - {song}}


def shown_first(groups, wanted):
    """The chords `wanted` gives from the items a user sees before More, and from all of them."""
    first, every = [], []
    for g in groups:
        before_more = FEW if len(g["items"]) > FEW + 1 else FEW + 1   # as the page's renderTry folds them
        for n, item in enumerate(g["items"]):
            c = wanted(g["id"], item)
            if c is not None:
                every.append((g["id"], c))
                if n < before_more:
                    first.append((g["id"], c))
    return first, every


def in_place(chords, i):
    """The chord an item puts in place of chord i (another triad than the one there), else None."""
    def wanted(_, item):
        new = item["chords"]
        if len(new) != len(chords) or any(a[:2] != b[:2] or a[2] != b[2] for k, (a, b) in enumerate(zip(new, chords, strict=True)) if k != i):
            return None
        return None if new[i][:2] == chords[i][:2] else new[i]
    return wanted


def next_chord(chords, i):
    """The chord an item puts just after the last one written, i (another triad than it: Am7 after Am only holds it),
    else None."""
    def wanted(_, item):
        new = item["chords"]
        if len(new) <= i + 1 or [c[2] for c in new[:i + 1]] != [c[2] for c in chords[:i + 1]] or new[i + 1][:2] == chords[i][:2]:
            return None
        return new[i + 1]
    return wanted


def rate(hit, of):
    return f"{100 * hit / of:5.1f} %  ({hit}/{of})" if of else "    -"


def measured(read, situation, only=None):
    """The counts of one situation over every spot (`only`: those of these songs), and the spots themselves for the
    report."""
    between, after = table(read)
    n = defaultdict(int)
    by_id = defaultdict(lambda: [0, 0, 0])   # intention: spots with one, items, items played elsewhere
    missed, by_song = defaultdict(set), defaultdict(lambda: [0, 0, 0, 0])
    spots = []
    for song, got in read:
        if only is not None and song not in only:
            continue
        chords = got["chords"]
        own = {(r, k) for r, k in got["own"]}
        for i, a, x, b in spots_of(chords):
            if situation == "in place":
                groups, wanted = got["whole"][i], in_place(chords, i)
                played = others(between[step(a, b)], song) - {step(a, x)[1:]}
                rel, there = (lambda c, a=a: step(a, c)[1:]), x[:2]
            else:
                groups, wanted = got["begun"][i], next_chord(chords, i)
                if b[:2] == x[:2]:
                    continue   # the song itself holds its chord here
                played = others(after[step(a, x)], song) - {(0, x[1])}
                rel, there = (lambda c, x=x: step(x, c)[1:]), x[:2]
            first, every = shown_first(groups, wanted)
            if situation == "next":
                named = [(g["id"], g["there"]) for g in groups if g["there"] and g["there"][:2] != x[:2]]
                first, every = first + named, every + named
            offered, seen = {tuple(c[:2]) for _, c in every}, {tuple(c[:2]) for _, c in first}
            n["spots"] += 1
            n["none"] += not offered
            n["offered"] += len(offered)
            n["shown"] += len(seen)
            n["outside"] += len({c for c in offered if c not in own})
            for name, cs in (("offered", offered), ("shown", seen), ("own", {c for c in own if c != tuple(there)}),
                             ("any", {(r, k) for r in range(note_count()) for k in ("maj", "min")} - {tuple(there)})):
                n[name + " of"] += len(cs)
                n[name + " played"] += sum(rel(c) in played for c in cs)
            if played:
                n["known"] += 1
                n["known hit"] += any(rel(c) in played for c in offered)
                n["known shown"] += any(rel(c) in played for c in seen)
                n["ways"] += len(played)
                n["ways offered"] += len(played & {rel(c) for c in offered})
                n["ways own"] += len(played & {rel(c) for c in own})
            tally = by_song[song]
            for k, cs in ((0, offered), (2, {c for c in own if c != tuple(there)})):
                tally[k] += sum(rel(c) in played for c in cs)
                tally[k + 1] += len(cs)
            if situation == "next":
                if tuple(b[:2]) not in offered:
                    missed[("minor: " if got["minor"] else "major: ") + " → ".join(degree(c, got) for c in (x, b))].add(song)
                n["own next"] += tuple(b[:2]) in offered
                n["own next shown"] += tuple(b[:2]) in seen
                n["own next in key"] += tuple(b[:2]) in own
            for id_ in {g for g, _ in every}:
                cs = {tuple(c[:2]) for g, c in every if g == id_}
                by_id[id_][0] += 1
                by_id[id_][1] += len(cs)
                by_id[id_][2] += sum(rel(c) in played for c in cs)
            spots.append({"song": song, "i": i, "line": got["line"], "chords": [c[2] for c in chords], "every": [(g, c[2], rel(c) in played) for g, c in every],
                          "missed": sorted(played - {rel(c) for c in offered}), "from": (a if situation == "in place" else x)})
    n["songs"] = sum(1 for t in by_song.values() if t[1] and t[3])
    n["songs better"] = sum(1 for t in by_song.values() if t[1] and t[3] and t[0] / t[1] > t[2] / t[3])
    return n, by_id, sorted(((len(by), way) for way, by in missed.items()), reverse=True), spots


def heard_songs():
    """The songs the user gave a listening verdict on (<private>/results/verdicts.jsonl)."""
    rows = [json.loads(x) for x in (paths.RESULTS / "verdicts.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    return {r["song"] for r in rows if r.get("source") == "user"}


def degree(c, got):
    """A chord as a numeral from the section's home note, by its triad: vi, ♭VII, ii°, V (sus) for one with no third."""
    numeral = ("I", "♭II", "II", "♭III", "III", "IV", "♯IV", "V", "♭VI", "VI", "♭VII", "VII")[(c[0] - got["tonic"]) % note_count()]
    if c[1] in ("min", "dim"):
        numeral = re.sub("[IV]+", lambda m: m[0].lower(), numeral)
    return numeral + {"dim": "°", "open": " (sus)"}.get(c[1], "")


def report(n, by_id, missed, situation):
    print(f"\n{situation}: {n['spots']} chords inside a progression")
    print(f"  nothing offered                    {rate(n['none'], n['spots'])}")
    print(f"  other chords offered at a spot     {n['offered'] / n['spots']:5.1f} in all, {n['shown'] / n['spots']:.1f} before More, {n['outside'] / n['spots']:.1f} from outside the key")
    print("  played there by another song:")
    for name, words in (("offered", "the page's, in all"), ("shown", "the page's, before More"), ("own", "the key's own triads"), ("any", "any major or minor triad")):
        print(f"    {words:<32} {rate(n[name + ' played'], n[name + ' of'])}")
    print(f"  songs where the page's do better than the key's own triads: {n['songs better']} of {n['songs']}")
    print(f"  spots where another song plays something else {n['known']}; the page offers one of them:")
    print(f"    in all                           {rate(n['known hit'], n['known'])}")
    print(f"    before More                      {rate(n['known shown'], n['known'])}")
    print(f"    share of those chords offered    {rate(n['ways offered'], n['ways'])}   (the key's own triads: {rate(n['ways own'], n['ways']).strip()})")
    if situation == "next":
        print(f"  the song's own next chord offered  {rate(n['own next'], n['spots'])}   before More {rate(n['own next shown'], n['spots']).strip()}"
              f"   (one of the key's triads: {rate(n['own next in key'], n['spots']).strip()})")
        print("  the songs' own moves most often not offered (songs): " + ", ".join(f"{way} ({by})" for by, way in missed[:14]))
    print("  by intention: spots with one, chords a spot, played by another song")
    for id_, (spots, items, hit) in sorted(by_id.items(), key=lambda kv: -kv[1][1]):
        print(f"    {id_:<9} {spots:5}  {items / spots:4.1f}  {rate(hit, items)}")


def page(found, base):
    """The report to listen from: each section with a link that opens it in the sketchpad, and what is offered at each
    chord inside it, those another song plays there in bold."""
    out = ["<!doctype html><meta charset=utf-8><title>What the sketchpad offers on the songs</title>",
           "<style>body{font:15px/1.5 system-ui;max-width:60em;margin:2em auto;padding:0 1em}b{color:#b35c00}td{vertical-align:top;padding:2px 10px 2px 0}</style>",
           "<h1>What the sketchpad offers on the songs</h1><p>Private: names songs. In bold, a chord another song plays in that spot. Open a section, choose the chord, then What to try.</p>"]
    lines = defaultdict(lambda: defaultdict(dict))
    for situation, spots in found.items():
        for s in spots:
            lines[(s["song"], s["line"])][s["i"]][situation] = s
    for (song, line), at in sorted(lines.items()):
        out.append(f'<h3>{html.escape(song)}: <a href="{html.escape(base)}sketch.html?loop={quote(line)}">{html.escape(line)}</a></h3><table>')
        for i, both in sorted(at.items()):
            cells = []
            for situation in ("in place", "next"):
                if situation not in both:   # the song holds its chord there
                    cells.append("<td></td>")
                    continue
                offers = dict.fromkeys((c, p) for _, c, p in both[situation]["every"])
                cells.append(f"<td>{situation}: " + (" ".join(f"<b>{html.escape(c)}</b>" if p else html.escape(c) for c, p in offers) or "nothing") + "</td>")
            out.append(f"<tr><td>{i + 1}. {html.escape(both['in place']['chords'][i])}</td>{''.join(cells)}</tr>")
        out.append("</table>")
    return "\n".join(out)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--pop", action="store_true")
    p.add_argument("--style", default="", choices=("", *schemas.STYLES))
    p.add_argument("--heard", action="store_true")
    p.add_argument("--song")
    p.add_argument("--base", default="https://hearsight.app/")
    args = p.parse_args()
    node = shutil.which("node")
    if not node:
        sys.exit("Node is not installed (no node on PATH)")
    side, asked = results.split(), []
    for folder in songs.need():
        if side.get(folder.name) == "holdout":
            continue
        lines = dict.fromkeys(filter(None, (section_line(s) for s in chordfile.sections(folder))))
        asked += [(folder.name, line) for line in lines]
    request = {"code": "".join((ROOT / "docs" / f).read_text(encoding="utf-8") for f in ("next_counts.js", "sketch_music.js")), "theory": str(ROOT / "hearsight" / "webui" / "theory.js"),
               "lines": [line for _, line in asked], "pop": args.pop, "style": args.style}
    done = subprocess.run([node, "-e", RUNNER], input=json.dumps(request, ensure_ascii=False), capture_output=True, text=True, encoding="utf-8")
    if done.returncode:
        sys.exit(done.stderr[-2000:])
    got = json.loads(done.stdout)
    read = [(song, g) for (song, _), g in zip(asked, got, strict=True) if len(g["chords"]) >= 3]
    unread = [w for g in got for w in g["unread"]]
    words = sum(len(g["chords"]) for g in got) + len(unread)
    print(f"{len({s for s, _ in read})} songs, {len(read)} sections of three chords or more; names the page can't read: {rate(len(unread), words)}")
    if unread:
        print("  " + " ".join(sorted({re.sub(r"^[A-G][#b♯♭]?", "", w.split('*')[0]) or w for w in unread})))
    found = {}
    for situation in ("in place", "next"):
        n, by_id, missed, found[situation] = measured(read, situation, heard_songs() if args.heard else None)
        report(n, by_id, missed, situation)
    if args.song:
        for situation, spots in found.items():
            for s in (s for s in spots if s["song"] == args.song):
                print(situation, s["line"], "| chord", s["i"] + 1, "|", " ".join(dict.fromkeys(("*" if p else "") + c for _, c, p in s["every"])))
    paths.OUT.mkdir(parents=True, exist_ok=True)
    f = paths.OUT / f"sketch_songs{'_pop' if args.pop else ''}{'_' + args.style.replace(' ', '_') if args.style else ''}{'_heard' if args.heard else ''}.html"
    f.write_text(page(found, args.base), encoding="utf-8")
    print(f"\nthe report, with the songs' names: {f}")


if __name__ == "__main__":
    main()
