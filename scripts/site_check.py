"""The public site checked before it is put on a static host: the folder `npm run site` builds (out/site/).

The guides built for the public (scripts/build_guides.mjs --site: the journey's pages, the Exquis layouts, the page of
proofs, the technical pages, the live listener's page, index.html and the old theory.html, each one file, with the
samples in sounds/) must work from any static host and carry nothing private. Read here, file by file:
  - links: every href and src of the HTML pages that names a file of the site resolves to a file in the folder, and
    its #anchor to an id of that page, or to one the page sends on to another (docs/guide_site.js's MOVED, as the pages
    themselves forward it); a link to the site's root ("/...") is refused (the site may live in a sub-folder);
  - what the site loads from other hosts: the scripts, stylesheets, icons and frames of the pages with an address on
    another host, and the hosts named in the scripts (a fetch may be built from them); listed, and refused unless
    known here (KNOWN_HOSTS, each with why);
  - nothing that points at a machine: absolute local paths (/home/..., /Users/..., C:\\..., /mnt/..., file:),
    localhost and private addresses (127.x, 10.x, 192.168.x, 172.16-31.x, Tailscale's 100.64-127.x and *.ts.net,
    *.local), a path of a server (an address on the site's root in a script: KNOWN_PATHS each say why it is harmless
    on a static host), e-mail addresses;
  - nothing private: the private folder's terms (the score and tab sites), the committer's e-mail and local paths with
    the user name, read as scripts/commit_guard.py reads them (in a cloud copy or a public clone the private folder is
    absent: the check says what it could not look for). Song names are not refused: a guide may name a song as an
    example (the owner's rule since December 2026); what stays out of the site is the songs themselves, recordings,
    sheets and charts, which no page carries;
  - size: no file over MAX_BYTES but the samples (sounds/*.js), and the sizes listed;
  - each page a <title> and a <meta name="description"> in its <head>, and an index.html.
What it cannot see: text a page's script writes (the cards of a figure), lyrics or a song named in other words, and
whether a link to the repository (GuideSite.SITE_REPO, empty until the public repository exists) leads
anywhere: links to other hosts are listed, not followed.

Usage:
  npm run site                                   build out/site/ (scripts/build_guides.mjs --site), then this check
  uv run --no-sync scripts/site_check.py         the check alone, on out/site/
  uv run --no-sync scripts/site_check.py DIR     another folder
      exit code 1 when something is found, each finding on its own line, then a summary
"""

import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import commit_guard

MAX_BYTES = 2_000_000  # a page with its modules inside is about 0.5 MB; the samples (sounds/) are 1.2 to 1.5 MB each
# Hosts the site may name in its scripts, and why: none of them is loaded by a page with its samples beside it
KNOWN_HOSTS = {
    "gleitz.github.io": "the soundfont's site (Fluid R3 GM, CC BY 3.0): the player fetches an instrument there only when "
                        "sounds/<name>.js is not beside the page (docs/guide_sound.js)",
    "www.w3.org": "the SVG and XHTML namespaces, names and not addresses",
    "github.com": "links to the repository (GuideSite.SITE_REPO) and to the sources' own sites",
}
# Paths on the site's root that a script names, and why they are harmless on a static host
KNOWN_PATHS = {
    "/api/lights": "the instrument panel asks the app that served it for the keyboard's lights only when its switch is "
                   "turned on (hearsight/webui/exquis_link.js); on a static host the answer is a 404 and Web MIDI is used",
}
LOCAL_PATH = re.compile(r"(?<![\w/.])(/home/[\w.-]+|/Users/[\w.-]+|/mnt/[a-z]/|/mnt/project-files|[A-Za-z]:\\\\?Users|file:///)")
PRIVATE_HOST = re.compile(r"\b(localhost|127\.\d+\.\d+\.\d+|0\.0\.0\.0|10\.\d+\.\d+\.\d+|192\.168\.\d+\.\d+|"
                          r"172\.(1[6-9]|2\d|3[01])\.\d+\.\d+|100\.(6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d+\.\d+|"
                          r"[\w-]+\.ts\.net|[\w-]+\.local|tailscale)\b", re.IGNORECASE)
EMAIL = re.compile(r"(?<![\w.+-])[\w.+-]+@[a-z0-9-]+(\.[a-z0-9-]+)*\.[a-z]{2,}\b", re.IGNORECASE)
HOST = re.compile(r"(?:https?:)?//([a-z0-9-]+(?:\.[a-z0-9-]+)+)(?=[/:\"'`\s)]|$)", re.IGNORECASE)
ROOT_PATH = re.compile(r"""["'`](/(?:api|study|docs|ws)\b[^"'`\s]*)["'`]""")
LOADS = {("script", "src"), ("link", "href"), ("img", "src"), ("iframe", "src"), ("source", "src"), ("audio", "src"),
         ("video", "src"), ("embed", "src"), ("object", "data")}


class Page(HTMLParser):
    """A page's ids, its links (tag, attribute, value, line) and the inside of its scripts and styles."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.links: list[tuple[str, str, str, int]] = []
        self.rel: dict[int, str] = {}

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: v or "" for k, v in attrs}
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "a" and "name" in a:
            self.ids.add(a["name"])
        for k in ("href", "src", "data", "action"):
            if k in a:
                self.links.append((tag, k if tag != "link" else f"href rel={a.get('rel', '')}", a[k], self.getpos()[0]))


def site_constants() -> tuple[str, dict[str, dict[str, Any]]]:
    """GuideSite.SITE_REPO and GuideSite.MOVED, read from docs/guide_site.js as written (a JSON literal each)."""
    text = (ROOT / "docs" / "guide_site.js").read_text(encoding="utf-8")
    repo = re.search(r'const SITE_REPO = "([^"]+)";', text)
    moved = re.search(r"const MOVED = (\{.*?\});\n", text)
    return (repo.group(1) if repo else ""), (json.loads(moved.group(1)) if moved else {})


def forwarded(moved: dict[str, dict[str, Any]], page: str, anchor: str) -> str | None:
    """The page#anchor an old address goes on to (GuideSite.target), or None."""
    here = moved.get(page)
    if not here:
        return None
    for to, ids in here["ids"].items():
        if anchor in ids:
            return f"{to}#{anchor}"
    rest = here.get("rest")
    return str(rest) if rest else None


def around(text: str, m: re.Match[str]) -> str:
    """A match with 40 characters either side, to say where it is."""
    return text[max(0, m.start() - 40): m.end() + 40].strip()


def check(folder: Path) -> tuple[list[str], list[str]]:
    """(findings, summary lines) for the built site in `folder`."""
    bad: list[str] = []
    folder = folder.resolve()
    repo, moved = site_constants()
    files = sorted(p for p in folder.rglob("*") if p.is_file())
    pages = {p.relative_to(folder).as_posix(): p for p in files if p.suffix == ".html"}
    parsed: dict[str, Page] = {}
    for name, p in pages.items():
        parsed[name] = Page()
        parsed[name].feed(p.read_text(encoding="utf-8"))
    for name, p in pages.items():
        head = p.read_text(encoding="utf-8").split("</head>")[0]
        if not re.search(r"<title>[^<]+</title>", head) or not re.search(r'<meta name="description" content="[^"]+">', head):
            bad.append(f"{name}: no title or no description in its <head>")
    if "index.html" not in pages:
        bad.append("no index.html: the site's address would show a listing or nothing")
    loads: dict[str, set[str]] = {}
    links_out: set[str] = set()
    named_hosts: dict[str, set[str]] = {}
    n_links = 0
    for name, page in parsed.items():
        for tag, attr, value, line in page.links:
            where = f"{name}:{line} <{tag} {attr.split()[0]}>"
            v = value.strip()
            if not v or v.startswith(("data:", "javascript:")):
                continue
            if v.startswith("mailto:"):
                bad.append(f"{where}: an e-mail link")
                continue
            parts = urlsplit(v)
            if parts.scheme in ("http", "https") or v.startswith("//"):
                host = parts.hostname or ""
                if (tag, attr.split()[0]) in LOADS and (tag != "link" or re.search(r"stylesheet|icon|preload|manifest", attr)):
                    loads.setdefault(host, set()).add(name)
                else:
                    links_out.add(host)
                continue
            if parts.scheme:
                bad.append(f"{where}: an address of the scheme {parts.scheme}: {v[:80]}")
                continue
            n_links += 1
            if v.startswith("/"):
                bad.append(f"{where}: a link to the site's root ({v}): the site may live in a sub-folder")
                continue
            target = (pages[name].parent / unquote(parts.path)).resolve() if parts.path else pages[name]
            try:
                rel = target.relative_to(folder).as_posix()
            except ValueError:
                bad.append(f"{where}: a link out of the site's folder ({v})")
                continue
            if rel.startswith("_vercel/"):
                continue   # served by the host itself (Vercel Web Analytics), not part of the build
            if not target.exists():
                bad.append(f"{where}: no such file ({v})")
                continue
            anchor = unquote(parts.fragment)
            if anchor and rel in parsed and anchor not in parsed[rel].ids:
                on = forwarded(moved, rel, anchor)
                page_to, _, id_to = (on or "").partition("#")
                if not (on and page_to in parsed and (not id_to or id_to in parsed[page_to].ids)):
                    bad.append(f"{where}: no #{anchor} on {rel} ({v})")
    terms = [(w, pat) for w, pat in commit_guard.private_terms() if not w.startswith("song ")]   # names allowed: docstring
    for p in files:
        name = p.relative_to(folder).as_posix()
        size = p.stat().st_size
        if size > MAX_BYTES and not name.startswith("sounds/"):
            bad.append(f"{name}: {size / 1e6:.1f} MB, over {MAX_BYTES / 1e6:.0f} MB")
        if p.suffix not in (".html", ".js", ".css", ".json", ".txt", ".svg", ".xml", ".md"):
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        is_samples = name.startswith("sounds/")
        for n, row in enumerate(text.splitlines(), 1):
            body = row[:400] if is_samples else row   # a sample file's notes are base64: only its comment is text
            for m in LOCAL_PATH.finditer(body):
                bad.append(f"{name}:{n}: an absolute local path: …{around(body, m)}…")
            for m in PRIVATE_HOST.finditer(body):
                bad.append(f"{name}:{n}: a private address ({m.group(0)}): …{around(body, m)}…")
            for m in EMAIL.finditer(body):
                bad.append(f"{name}:{n}: an e-mail address: …{around(body, m)}…")
            for m in ROOT_PATH.finditer(body):
                if m.group(1) not in KNOWN_PATHS:
                    bad.append(f"{name}:{n}: a path on the server's root ({m.group(1)}): …{around(body, m)}…")
            for m in HOST.finditer(re.sub(r'href="[^"]*"', "", body)):   # links out are listed apart
                named_hosts.setdefault(m.group(1).lower(), set()).add(name)
            for what, pat in terms:
                if pat.search(body):
                    bad.append(f"{name}:{n}: {what}")
    for host, by in sorted(loads.items()):
        bad.append(f"a page loads from {host}: {', '.join(sorted(by))}")
    repo_host = urlsplit(repo).hostname or ""
    unknown = sorted(h for h in named_hosts if h not in KNOWN_HOSTS and h != repo_host)
    for h in unknown:
        bad.append(f"{h} named in {', '.join(sorted(named_hosts[h])[:4])}: a host not known to this check (KNOWN_HOSTS)")
    songs = commit_guard.SONGS.is_dir()
    listed = commit_guard.PRIVATE_TERMS.exists()
    biggest = sorted(((p.stat().st_size, p.relative_to(folder).as_posix()) for p in files), reverse=True)[:4]
    summary = [
        f"{len(pages)} pages, {len(files)} files, {sum(p.stat().st_size for p in files) / 1e6:.1f} MB; the largest: "
        + ", ".join(f"{n} {s / 1e6:.1f} MB" for s, n in biggest),
        f"{n_links} local links and anchors read",
        "loaded from other hosts: " + (", ".join(sorted(loads)) or "nothing"),
        "linked to (not loaded): " + ", ".join(sorted(links_out)),
        "hosts named in the files: " + ", ".join(f"{h} ({KNOWN_HOSTS.get(h, 'the repository' if h == repo_host else 'unknown')})"
                                                 for h in sorted(named_hosts)),
        "server paths named in scripts: " + ", ".join(f"{p_} ({w})" for p_, w in KNOWN_PATHS.items()),
        f"the repository's address: {repo or 'none yet (GuideSite.SITE_REPO): its files are named, not linked'}",
        "private terms: " + (f"{commit_guard.PRIVATE_TERMS} read" if listed else
                             f"no {commit_guard.PRIVATE_TERMS} here, so the private terms (the score and tab sites) were NOT checked")
        + "; song names allowed (" + (f"{len(commit_guard.song_patterns())} in the private songs folder, not refused"
                                       if songs else f"no {commit_guard.SONGS} here") + ")"
        + f"; {len(terms)} patterns in all (the committer's e-mail, local paths with the user name, and those)",
    ]
    return bad, summary


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder", nargs="?", type=Path, default=ROOT / "out" / "site", help="the built site (default out/site)")
    args = ap.parse_args()
    if not args.folder.is_dir():
        print(f"site_check: no folder {args.folder}: build it first (npm run site)")
        sys.exit(1)
    bad, summary = check(args.folder)
    for line in bad:
        print(f"  {line}")
    print("\n".join(f"site_check: {s}" for s in summary))
    print(f"site_check: {len(bad)} finding{'' if len(bad) == 1 else 's'}" + (" — fix them before publishing" if bad else ": ready to publish"))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
