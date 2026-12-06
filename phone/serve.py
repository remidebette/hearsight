"""Serve the phone pages to a phone plugged in by USB, and keep what they measure.

The phone reaches this server as http://localhost:9160 through `adb reverse tcp:9160 tcp:9160`:
localhost counts as a secure origin, which the microphone, Web MIDI and WebGPU need. The pages are
cross-origin isolated (COOP/COEP headers), so ONNX Runtime's WebAssembly backend can use threads.

  /                 phone/bench.html (models and front ends, timed)
  /<page>.html      the other pages in phone/; each is written as a claude.ai artifact page
                    (no html/head/body), so they are sent inside the skeleton the artifact host adds
  /data/<file>      data/phone/<file> (phone/export.py's models, tables and songs)
  POST /results?name=NAME   the JSON body is saved as out/phone/NAME.json

Usage (stdlib only, any environment):
  uv run --no-project phone/serve.py [--port 9160] [--root PATH]   (--root: the checkout holding data/, for a worktree)
  adb reverse tcp:9160 tcp:9160

Or, with Tailscale on both and HTTPS turned on for the tailnet, `tailscale serve --bg 9160` once:
the phone opens https://<pc>.<tailnet>.ts.net/, a secure page from anywhere, no adb. Tailscale
proxies to 127.0.0.1, so this server still listens on loopback only (`tailscale serve --https=443
off` removes the route).
"""

import argparse
import json
import re
import socket
import sys
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
SKELETON = ('<!doctype html><html><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"></head><body>')


class Handler(SimpleHTTPRequestHandler):
    data: Path
    results: Path

    def end_headers(self):
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "credentialless")
        self.send_header("Cache-Control", "no-store" if not self.path.startswith("/data/") else "max-age=3600")
        super().end_headers()

    def translate_path(self, path):
        p = urlparse(path).path
        if p.startswith("/data/"):
            return str(self.data / Path(p[len("/data/"):]).name)
        return super().translate_path(path)

    def do_GET(self):
        p = urlparse(self.path).path
        page = HERE / ("bench.html" if p == "/" else p.lstrip("/"))
        if not (p == "/" or (p.endswith(".html") and page.parent == HERE and page.exists())):
            return super().do_GET()
        body = (SKELETON + page.read_text(encoding="utf-8") + "</body></html>").encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        url = urlparse(self.path)
        if url.path != "/results":
            self.send_error(404)
            return
        name = re.sub(r"[^\w.-]", "_", parse_qs(url.query).get("name", ["result"])[0])
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        json.loads(body)  # only JSON is kept
        self.results.mkdir(parents=True, exist_ok=True)
        path = self.results / f"{time.strftime('%Y%m%d-%H%M%S')}-{name}.json"
        path.write_bytes(body)
        print(f"saved {path}", flush=True)
        self.send_response(200)
        self.end_headers()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=9160)
    ap.add_argument("--root", type=Path, default=HERE.parent)
    args = ap.parse_args()
    Handler.data, Handler.results = args.root / "data" / "phone", args.root / "out" / "phone"
    Handler.extensions_map.update({".mjs": "text/javascript", ".js": "text/javascript", ".onnx": "application/octet-stream"})
    # Both loopback addresses (localhost may resolve to either), never the network
    handler = partial(Handler, directory=str(HERE))
    v6 = type("V6Server", (ThreadingHTTPServer,), {"address_family": socket.AF_INET6})(("::1", args.port), handler)
    threading.Thread(target=v6.serve_forever, daemon=True).start()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), handler)
    print(f"serving phone/ on http://localhost:{args.port} (data from {Handler.data})", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
