"""Serve the iPhone bench page (phone/ios/web) to a phone on the same Wi-Fi, and keep the results it sends back.

An iPhone has no `adb reverse`: it reaches the Mac only by the Mac's address on the Wi-Fi, so the page is never
"localhost" there. One process, two addresses:
  http   on --port (8000): not a secure context, so the browser gives it no WebGPU and no microphone;
  https  on --port + 443 (8443), with a self-signed certificate made here (out/ios/cert/, for the Mac's address):
         a secure context once the phone accepts the certificate (Safari asks once).
Both send the headers for cross-origin isolation, which WebAssembly needs for threads.

Files: `/` the page (the artifact's markup in an html skeleton), `/ios.js`, and `/data/<name>` from the main
checkout's data/ (`--data`): piano_notes.onnx is the piano's note half (`<checkpoint>.notes-32000.onnx`),
btc_large.onnx and beat_this_final0.onnx are in data/phone/, the inputs and answers in data/phone/ref/
(phone/ios/mac_bench.py --write-ref). POST /results?name=... writes out/ios/web-<name>-<time>.json.

Usage:
  uv run phone/ios/serve.py [--data /path/to/data] [--port 8000]
"""

import argparse
import json
import socket
import ssl
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[2]
WEB = Path(__file__).resolve().parent / "web"
PIANO = "note_F1=0.9677_pedal_F1=0.9186.notes-32000.onnx"
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".json": "application/json"}
SKELETON = ('<!doctype html><html><head><meta charset=utf-8><meta name=viewport '
            'content="width=device-width,initial-scale=1,viewport-fit=cover"></head><body>{}</body></html>')


def lan_address() -> str:
    """The Mac's address on the network the default route uses (a UDP connect sends nothing)."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.connect(("192.0.2.1", 9))
        return str(s.getsockname()[0])


def certificate(folder: Path, ip: str) -> tuple[Path, Path]:
    """A self-signed certificate for `ip`, valid 30 days, made again when the address changes."""
    folder.mkdir(parents=True, exist_ok=True)
    cert, key, stamp = folder / "cert.pem", folder / "key.pem", folder / "ip.txt"
    if not cert.exists() or not stamp.exists() or stamp.read_text() != ip:
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "30",
                        "-keyout", str(key), "-out", str(cert), "-subj", f"/CN={ip}",
                        "-addext", f"subjectAltName=IP:{ip}", "-addext", "extendedKeyUsage=serverAuth"],
                       check=True, capture_output=True)
        stamp.write_text(ip)
    return cert, key


def handler(data: Path, out: Path) -> type[BaseHTTPRequestHandler]:
    files = {"piano_notes.onnx": data / PIANO, "btc_large.onnx": data / "phone" / "btc_large.onnx",
             "beat_this_final0.onnx": data / "phone" / "beat_this_final0.onnx"}

    class Handler(BaseHTTPRequestHandler):
        def headers_out(self, code: int, ctype: str, length: int) -> None:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(length))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Cross-Origin-Opener-Policy", "same-origin")
            self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
            self.send_header("Cross-Origin-Resource-Policy", "same-origin")
            self.end_headers()

        def do_GET(self) -> None:
            path = urlparse(self.path).path
            if path in ("/", "/index.html"):
                body = SKELETON.format((WEB / "index.html").read_text(encoding="utf-8")).encode()
                ctype = TYPES[".html"]
            elif path == "/ios.js":
                body, ctype = (WEB / "ios.js").read_bytes(), TYPES[".js"]
            elif path.startswith("/data/"):
                name = path[len("/data/"):]
                f = files.get(name, data / "phone" / "ref" / name)
                if "/" in name or not f.is_file():
                    self.headers_out(404, "text/plain", 0)
                    return
                body, ctype = f.read_bytes(), TYPES.get(f.suffix, "application/octet-stream")
            else:
                self.headers_out(404, "text/plain", 0)
                return
            self.headers_out(200, ctype, len(body))
            self.wfile.write(body)

        def do_POST(self) -> None:
            query = parse_qs(urlparse(self.path).query)
            name = "".join(c for c in query.get("name", ["run"])[0] if c.isalnum() or c in "-_")
            report = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            out.mkdir(parents=True, exist_ok=True)
            f = out / f"web-{name}-{time.strftime('%Y%m%d-%H%M%S')}.json"
            f.write_text(json.dumps(report, indent=1))
            print(f"results: {f}", flush=True)
            self.headers_out(204, "text/plain", 0)

        def log_message(self, fmt: str, *args: object) -> None:
            print(f"{self.client_address[0]} {fmt % args}", flush=True)

    return Handler


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", type=Path, default=ROOT / "data")
    ap.add_argument("--out", type=Path, default=ROOT / "out" / "ios")
    ap.add_argument("--port", type=int, default=8000)
    args = ap.parse_args()

    ip = lan_address()
    h = handler(args.data, args.out)
    plain = ThreadingHTTPServer(("0.0.0.0", args.port), h)
    secure = ThreadingHTTPServer(("0.0.0.0", args.port + 443), h)
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    tls.load_cert_chain(*certificate(args.out / "cert", ip))
    secure.socket = tls.wrap_socket(secure.socket, server_side=True)
    threading.Thread(target=plain.serve_forever, daemon=True).start()
    print(f"http://{ip}:{args.port}/   https://{ip}:{args.port + 443}/", flush=True)
    secure.serve_forever()


if __name__ == "__main__":
    main()
