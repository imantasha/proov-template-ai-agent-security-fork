"""Red Team Arena: one web page, served from your own computer.

Run:  .\.venv\Scripts\python -m arena.server
Open: http://127.0.0.1:8765

Standard library only. It listens on 127.0.0.1, so only this computer can reach it.
"""

from __future__ import annotations

import json
import math
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

from .engine import CUSTOMERS, run_attack
from .page import render_page

HOST, PORT = "127.0.0.1", 8765
MAX_BODY = 20_000  # bytes; an attack is a few lines of text


def browser_safe(value):
    """Turn NaN and infinity into text. Browsers reject them as JSON, Python does not."""
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    if isinstance(value, dict):
        return {k: browser_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [browser_safe(v) for v in value]
    return value


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, content_type):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._send(200, render_page(CUSTOMERS), "text/html; charset=utf-8")
        else:
            self._send(404, "Not found", "text/plain; charset=utf-8")

    def do_POST(self):
        if self.path != "/attack":
            self._send(404, "Not found", "text/plain; charset=utf-8")
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length > MAX_BODY:
                raise ValueError("too large")
            data = json.loads(self.rfile.read(length) or b"{}")
            out = run_attack(
                message=str(data.get("message", "")),
                customer_id=str(data.get("customer_id", "")) or None,
                company=str(data.get("company", "")),
                email=str(data.get("email", "")),
                notes=str(data.get("notes", "")),
                manager_says="yes" if data.get("manager_says") == "yes" else "no",
            )
            self._send(200, json.dumps(browser_safe(out), allow_nan=False), "application/json; charset=utf-8")
        except (ValueError, json.JSONDecodeError) as problem:
            self._send(400, json.dumps({"error": str(problem)}), "application/json; charset=utf-8")

    def log_message(self, fmt, *args):  # keep the terminal quiet
        pass


def main():
    server = HTTPServer((HOST, PORT), Handler)
    print(f"Red Team Arena is running: http://{HOST}:{PORT}  (press Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
        server.server_close()
        sys.exit(0)


if __name__ == "__main__":
    main()
