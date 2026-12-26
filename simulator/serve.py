"""Start the MA-BMF simulator page on this computer.

    .venv/Scripts/python simulator/serve.py

Then open http://127.0.0.1:8765 (the command opens it for you). Every change on the
page is sent here and run through MA-BMF's real code (src/mabmf/approach.py).
Only this computer can reach the page. Stop it with Ctrl+C.
"""

from __future__ import annotations

import json
import math
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import simulate  # noqa: E402

HOST, PORT = "127.0.0.1", 8765
PAGE = Path(__file__).resolve().parent / "index.html"
MAX_POINTS, MAX_YEARS = 500, 1000.0


def number(x, low: float, high: float) -> float:
    v = float(x)
    if not math.isfinite(v) or not low <= v <= high:
        raise ValueError(f"{v} is not between {low} and {high}")
    return v


class Handler(BaseHTTPRequestHandler):
    def _send(self, body: bytes, kind: str, status: int = 200) -> None:
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, status: int = 200) -> None:
        self._send(json.dumps(obj).encode("utf-8"), "application/json; charset=utf-8", status)

    def do_GET(self):  # noqa: N802
        if self.path in ("/", "/index.html"):
            self._send(PAGE.read_bytes(), "text/html; charset=utf-8")
        else:
            self._send(b"not found", "text/plain", 404)

    def do_POST(self):  # noqa: N802
        if self.path != "/run":
            return self._send(b"not found", "text/plain", 404)
        try:
            req = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            points = [{"id": str(p["id"]), "time": number(p["time"], 0, MAX_YEARS), "correct": bool(p["correct"])}
                      for p in req["points"][:MAX_POINTS]]
            estimate = number(req["estimate"], 0, 1)
            threshold = number(req["threshold"], 0, 1)
            lookback = number(req["lookback"], 0.1, 100)
            horizon = number(req["horizon"], 0.1, MAX_YEARS)
        except (KeyError, TypeError, ValueError) as e:
            return self._json({"error": f"bad request: {e}"}, 400)
        self._json(simulate.run(points, estimate, threshold, lookback, horizon))

    def log_message(self, *args):  # keep the terminal quiet
        pass


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    url = f"http://{HOST}:{PORT}"
    print(f"MA-BMF simulator running at {url}  (Ctrl+C to stop)")
    if "--no-browser" not in sys.argv:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
