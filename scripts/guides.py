"""Open the guides (docs/) on the PC from a real address, so that they can light the Exquis, without the app.

The usual way to read them is now the app: scripts/study_web.py serves them at /docs/ (its menu: Guides) and marks
them as inside the app, so that the bar they begin with shows the app's menu. This serves them alone, for when the
app is not running, as they are on disk: the bar then shows the name and the light / dark button only. The guides
need an address: their music theory is an ES module (hearsight/webui/theory.js, loaded by docs/guide_theory.js),
which a browser does not run from a file opened from disk (the guide says so then; a single-file build of a guide,
`npm run guides`, scripts/build_guides.mjs, carries it and opens from disk), and two things they do need an
address the browser trusts:
Web MIDI ("light my Exquis" under the on-screen Exquis: the notes of each chord played are lit on the keyboard,
and "key on my Exquis": the guide's key on its scale display; hearsight/webui/exquis_link.js) and the browser's cache of the instrument samples. This serves docs/ on 127.0.0.1 only
(nothing is reachable from another machine; the guides' stylesheet docs/guide.css and their scripts with it, as
text/css and text/javascript, the type a module needs), with the files of the instrument panel the guides show beside
the text (instrument_panel.js, panel_host.js, exquis_view.js with exquis_pads.js, piano_view.js with piano_keys.js, exquis_link.js of hearsight/webui/,
at the path they ask for), the
notes' player they play on (sound.js, beside them), the music theory they read (theory.js and util.js, beside them
too) and the copy of Lit their elements are written with (vendor/lit-core.min.js), with smplr's copy the player's
trial imports (vendor/smplr.min.js) and the design tokens they link (tokens.css), opens the browser on one guide and stops on
Ctrl+C. Use Chrome or Edge: they have Web MIDI and ask once per address to use MIDI devices (keep the same port, the
answer is remembered for it). Standard library only.

Usage:
  uv run scripts/guides.py                      # the first tab, on http://127.0.0.1:8790/start.html
  uv run scripts/guides.py --page moves         # or notes, chords, loops, keys, change, shapes, otherkeys, blues, jazz, chains,
                                                # proofs (the journey's tabs), sketch (the sketchpad), layouts
  uv run scripts/guides.py --port 8791 --no-browser
"""

import argparse
import functools
import http.server
import sys
import threading
import urllib.parse
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
PAGES = {name: f"{name}.html" for name in ("start", "notes", "chords", "loops", "keys", "moves", "change", "shapes", "otherkeys", "blues", "jazz",
                                          "chains", "proofs", "sketch", "tree", "layouts")}
# The instrument panel (its host, the on-screen Exquis and the link to the keyboard), the notes' player, the music
# theory, the copy of Lit their import map names (and smplr's, which the player's trial imports) and the design
# tokens they link (tokens.css), which the guides load from ../hearsight/webui/ (docs/guide_exquis.js, docs/guide_sound.js, docs/guide_theory.js)
EXQUIS_VIEW = {f"/hearsight/webui/{name}": ROOT / "hearsight" / "webui" / name
               for name in ("instrument_panel.js", "panel_host.js", "exquis_view.js", "exquis_pads.js", "exquis_link.js",
                            "piano_view.js", "piano_keys.js",
                            "sound.js", "theory.js", "theory_tables.js", "theory_triads.js", "theory_modes.js", "theory_shapes.js", "theory_prog.js", "util.js", "vendor/lit-core.min.js", "vendor/smplr.min.js", "tokens.css")}


class Quiet(http.server.SimpleHTTPRequestHandler):
    """Serves docs/ and the files of the instrument panel and the player, without a log line per file; errors are still printed."""

    # The types of the guides' stylesheet and scripts, whatever the system's registry says
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".css": "text/css", ".js": "text/javascript"}

    def translate_path(self, path):
        own = EXQUIS_VIEW.get(urllib.parse.urlsplit(path).path)
        return str(own) if own else super().translate_path(path)

    def log_message(self, format, *args):  # noqa: A002 (the base class's name)
        pass

    def log_error(self, format, *args):  # noqa: A002
        sys.stderr.write("%s\n" % (format % args))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--page", choices=sorted(PAGES), default="start", help="the guide to open (default: %(default)s)")
    ap.add_argument("--port", type=int, default=8790, help="the port on 127.0.0.1 (default: %(default)s)")
    ap.add_argument("--no-browser", action="store_true", help="serve only, without opening the browser")
    args = ap.parse_args()
    handler = functools.partial(Quiet, directory=str(DOCS))
    try:
        server = http.server.ThreadingHTTPServer(("127.0.0.1", args.port), handler)
    except OSError as e:
        sys.exit(f"port {args.port} is taken ({e}): another copy may be running, or use --port")
    url = f"http://127.0.0.1:{args.port}/{PAGES[args.page]}"
    print(f"The guides on {url} (start.html and the other tabs, sketch.html, layouts.html). Ctrl+C to stop.")
    print('In Chrome or Edge, press "light my Exquis" under the on-screen Exquis and allow MIDI devices: each chord')
    print("played is lit on the keyboard.")
    if not args.no_browser:
        threading.Timer(0.3, webbrowser.open, (url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("stopped")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
