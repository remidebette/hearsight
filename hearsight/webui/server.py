"""Local web display for the live tools: one page, events pushed with Server-Sent Events.

Standard library only, so it runs in every model environment (keys mode in the main one,
band mode in models/band):

    server = LiveServer(port=8765).start()     # http://localhost:8765
    server.publish({"type": "chord", ...})     # from the analysis loop, any thread

Each event is a JSON object with a "type"; the page (index.html, next to this file) draws
notes, chords, beats, key and the Exquis layout from them (the pads with the instrument panel's files in FILES,
instrument_panel.js (<instrument-panel>) with its host panel_host.js, exquis_view.js (<exquis-view>, drawing with
exquis_pads.js), piano_view.js (<piano-view>, its keys from piano_keys.js), exquis_link.js, which it imports, its replay's sound with sound.js, and the
music theory and helpers they use, theory.js and util.js, and the local copy of Lit the page's import map names,
vendor/lit-core.min.js, and smplr's, vendor/smplr.min.js, which sound.js imports for its trial only). The latest event of each kind in
STICKY is replayed to a page that connects later, so it shows the current state at once.

The page's Reset button POSTs /reset: `reset_requested` becomes true, and the live tool's loop
calls `take_reset()` to start its analysis over (new song) and `publish_reset()` to clear pages.
While the page replays notes aloud it POSTs /replaying every second: the live tools capture
everything the PC plays, so they drop the audio while `replaying` is true (the replay is not
transcribed back into the history).
"""

import json
import queue
import threading
import time
from collections.abc import Mapping
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

PAGE = Path(__file__).with_name("index.html")
# The design tokens (tokens.css, the colours and fonts the page links first) and the instrument panel's files,
# served from next to the page: the element and its host, the Exquis view (the element and its drawing), the link to the
# keyboard; the notes' player (sound.js); the music theory and small helpers they and the page use (theory.js, util.js:
# ES modules, which a browser takes only as JavaScript); the copy of Lit (scripts/vendor_lit.mjs) the page's import map
# names for "lit"; smplr's copy (scripts/vendor_smplr.mjs), which sound.js imports for its trial (engine "smplr")
FILES = {"/instrument_panel.js": "text/javascript", "/panel_host.js": "text/javascript", "/exquis_view.js": "text/javascript",
         "/exquis_pads.js": "text/javascript", "/piano_view.js": "text/javascript", "/piano_keys.js": "text/javascript",
         "/exquis_link.js": "text/javascript", "/sound.js": "text/javascript", "/theory.js": "text/javascript",
         "/theory_tables.js": "text/javascript", "/theory_triads.js": "text/javascript", "/theory_modes.js": "text/javascript",
         "/theory_shapes.js": "text/javascript", "/theory_prog.js": "text/javascript",
         "/util.js": "text/javascript", "/vendor/lit-core.min.js": "text/javascript",
         "/vendor/smplr.min.js": "text/javascript", "/tokens.css": "text/css"}
STICKY = ("hello", "chord", "key", "loop", "summary", "tempo")  # replayed on connect


class LiveServer:
    def __init__(self, port: int = 8765, host: str = "127.0.0.1") -> None:
        self.port, self.host = port, host
        self.clients: list[queue.Queue[str]] = []  # one queue per open page
        self.state: dict[str, str] = {}  # latest event per sticky type
        self.lock = threading.Lock()
        self.reset_requested = False
        self.tempo_requested: tuple[float | None] | None = None  # (bpm or None,) set on the page, until a mode takes it
        self.replay_until = 0.0  # monotonic time until which the page is playing notes aloud
        server = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: Any) -> None:  # keep the terminal for the music
                pass

            def do_GET(self) -> None:
                path = self.path.split("?")[0]  # "?perf" etc. are read by the page
                if path in ("/", "/index.html") or path in FILES:
                    body = (PAGE if path in ("/", "/index.html") else PAGE.parent / path[1:]).read_bytes()
                    self.send_response(200)
                    self.send_header("Content-Type", f"{FILES.get(path, 'text/html')}; charset=utf-8")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                elif self.path == "/events":
                    self.send_response(200)
                    self.send_header("Content-Type", "text/event-stream")
                    self.send_header("Cache-Control", "no-cache")
                    self.end_headers()
                    q = server._subscribe()
                    try:
                        while True:
                            try:
                                data: str | None = q.get(timeout=15)
                            except queue.Empty:
                                data = None
                            # A comment line keeps the connection alive between events
                            self.wfile.write(b": ping\n\n" if data is None else f"data: {data}\n\n".encode())
                            self.wfile.flush()
                    except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                        pass
                    finally:
                        server._unsubscribe(q)
                else:
                    self.send_error(404)

            def do_POST(self) -> None:
                if self.path == "/reset":
                    server.reset_requested = True
                    self.send_response(204)
                    self.end_headers()
                elif self.path == "/replaying":  # the page is playing notes aloud (sent every second)
                    server.replay_until = time.monotonic() + 1.5
                    self.send_response(204)
                    self.end_headers()
                elif self.path == "/tempo":  # {"bpm": 84} typed or tapped on the page, {"bpm": null}: automatic
                    try:
                        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
                        bpm = body.get("bpm")
                        server.tempo_requested = (float(bpm) if bpm and 30 <= float(bpm) <= 300 else None,)
                        self.send_response(204)
                        self.end_headers()
                    except (ValueError, TypeError):
                        self.send_error(400)
                else:
                    self.send_error(404)

        self.httpd = ThreadingHTTPServer((host, port), Handler)
        self.httpd.daemon_threads = True

    @property
    def url(self) -> str:
        return f"http://localhost:{self.port}"

    def start(self) -> "LiveServer":
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        return self

    def stop(self) -> None:
        self.httpd.shutdown()

    def publish(self, event: Mapping[str, Any]) -> None:
        data = json.dumps(event, default=float)
        with self.lock:
            if event.get("type") in STICKY:
                self.state[event["type"]] = data
            for q in self.clients:
                q.put(data)

    def take_reset(self) -> bool:
        """True once per Reset click."""
        if self.reset_requested:
            self.reset_requested = False
            return True
        return False

    @property
    def replaying(self) -> bool:
        """The page is playing notes aloud: the captured audio is the replay, not the music."""
        return time.monotonic() < self.replay_until

    def take_tempo(self) -> tuple[float | None] | None:
        """(bpm or None,) once per tempo set on the page (None: back to automatic), else None."""
        request, self.tempo_requested = self.tempo_requested, None
        return request

    def publish_reset(self, now: float) -> None:
        """Tell pages to clear everything, and forget the state replayed to new pages (except hello)."""
        with self.lock:
            self.state = {k: v for k, v in self.state.items() if k == "hello"}
        self.publish({"type": "reset", "now": now})

    def _subscribe(self) -> queue.Queue[str]:
        q: queue.Queue[str] = queue.Queue()
        with self.lock:
            for data in self.state.values():
                q.put(data)
            self.clients.append(q)
        return q

    def _unsubscribe(self, q: queue.Queue[str]) -> None:
        with self.lock:
            if q in self.clients:
                self.clients.remove(q)
