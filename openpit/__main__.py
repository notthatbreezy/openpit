"""Local, read-only display server. No capture, external assets, or aircraft commands."""
import argparse
import json
import socket
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from .bios import A10, DEFAULT_MAP, Reader, load_map

STATIC = Path(__file__).with_name("web")
ROUTES = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
          "/style.css": ("style.css", "text/css"), "/mark.svg": ("mark.svg", "image/svg+xml")}


class Link:
    def __init__(self):
        self.lock = threading.Lock()
        self.publish({"status": "disconnected"})

    def publish(self, state):
        with self.lock:
            self.latest = state
            self.updated = time.monotonic()

    def sample(self):
        with self.lock:
            if self.latest["status"] not in ("disconnected", "demo") and time.monotonic() - self.updated > 2:
                return {"status": "stale"}
            return self.latest


def listen(link, fields, port, stop):
    while not stop.is_set():
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=1) as sock:
                decoder, plane = Reader(), A10(fields)
                link.publish({"status": "waiting"})
                while not stop.is_set():
                    try:
                        chunk = sock.recv(65536)
                    except socket.timeout:
                        continue
                    if not chunk:
                        break
                    for writes in decoder.feed(chunk):
                        link.publish(plane.update(writes))
        except OSError:
            pass  # DCS may be closed or between missions.
        link.publish({"status": "disconnected"})
        stop.wait(2)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        port = self.server.server_port
        if self.headers.get("Host") not in (f"localhost:{port}", f"127.0.0.1:{port}"):
            self.send_error(403)
            return
        path = urlsplit(self.path).path
        if path == "/state":
            body = json.dumps(self.server.link.sample()).encode()
            kind = "application/json"
        elif path in ROUTES:
            name, kind = ROUTES[path]
            body = (STATIC / name).read_bytes()
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Read local DCS-BIOS instead of demo")
    parser.add_argument("--mapping", type=Path, default=DEFAULT_MAP, help="DCS-BIOS A-10C.json")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--bios-port", type=int, default=7778)
    args = parser.parse_args()
    if not all(1 <= p <= 65535 for p in (args.port, args.bios_port)) or args.port == args.bios_port:
        parser.error("Use distinct port numbers in the range 1–65535.")
    link, stop = Link(), threading.Event()
    if args.live:
        try:
            fields = load_map(args.mapping)
        except (OSError, ValueError, TypeError, KeyError, IndexError) as exc:
            parser.error(f"Check --mapping ({args.mapping}): {exc}")
    else:
        link.publish({"status": "demo"})
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    except OSError as exc:
        sys.exit(f"Could not start local server: {exc}. Try another --port.")
    with server:
        server.link = link
        if args.live:
            threading.Thread(target=listen, args=(link, fields, args.bios_port, stop),
                             daemon=True).start()
        mode = "DCS-BIOS" if args.live else "Demo"
        print(f"OpenPit | {mode} | http://127.0.0.1:{args.port}/ | Ctrl+C to quit", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            stop.set()


if __name__ == "__main__":
    main()
