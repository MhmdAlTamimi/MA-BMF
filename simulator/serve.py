"""Start the MA-BMF simulator page on this computer.

    .venv/Scripts/python simulator/serve.py

The command opens the local URL it prints. The original look-back rule calls
MA-BMF's real decision. Experimental alternatives run in history_probe.py.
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
from mabmf.history_probe import POLICIES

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
            policy = req.get("policy", "lookback")
            if policy not in (*POLICIES[:-2], "training_free") or len(req["points"]) > MAX_POINTS:
                raise ValueError("Unknown policy or more than 500 observations")
            initial = str(req.get("initial", "")).strip() or "A"
            points = [{"id": str(p["id"]), "time": number(p["time"], 0, MAX_YEARS), "correct": bool(p["correct"]),
                       "value": str(p.get("value", "")), "source": str(p.get("source", ""))}
                      for p in req["points"][:MAX_POINTS]]
            estimate = number(req["estimate"], 0, 1)
            threshold = number(req["threshold"], 0, 1)
            lookback = number(req["lookback"], 0.1, 100)
            horizon = number(req["horizon"], 0.1, MAX_YEARS)
        except (KeyError, TypeError, ValueError) as e:
            return self._json({"error": f"bad request: {e}"}, 400)
        self._json(simulate.run(points, estimate, threshold, lookback, horizon, policy=policy, initial=initial))

    def log_message(self, *args):  # keep the terminal quiet
        pass


class SimulatorServer(ThreadingHTTPServer):
    # Windows can otherwise bind two Python servers to the same port.
    allow_reuse_address = False


def main() -> None:
    try:
        server = SimulatorServer((HOST, PORT), Handler)
    except OSError:
        server = SimulatorServer((HOST, 0), Handler)
    url = f"http://{HOST}:{server.server_port}"
    print(f"MA-BMF simulator running at {url}  (Ctrl+C to stop)")
    if "--no-browser" not in sys.argv:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
