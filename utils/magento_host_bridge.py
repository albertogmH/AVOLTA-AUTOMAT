"""Local bridge between the host's integrated browser and the Magento helpers.

The agent drives the Copilot app's integrated browser (runPlaywrightCode) and cannot, and
must not, read `.env`. This process loads the credentials itself (utils/config.py) and:

  GET /cred?div=divN&t=TOKEN   login credentials as JSON, only to a page whose Origin is
                               the approved Admin origin of that DIV (CORS-enforced by the
                               browser, checked here too); max 5 reads per DIV.
  GET /pace?cost=3&t=TOKEN     blocks until the global cadence (>=7 s between operation
                               starts) and request budget (<=10 per 10 s) allow `cost`
                               requests, then answers {"ok": true}. Shared by every page
                               and DIV, so parallel pages cannot exceed the IP limit.
  GET /report429?t=TOKEN       stops every /pace (409) until /clear.
  GET /clear?t=TOKEN           lifts the stop after the 330 s wait and the recovery check.
  GET /status?t=TOKEN          counters only.

It binds to 127.0.0.1, answers only requests whose Host is loopback, authenticates every call
with a random per-run token, and exits after an idle timeout. Credentials are never printed
or logged. Start it, read the single JSON line it prints ({"port", "token"}), and stop it
(kill the PID) when the task ends.

    python3 utils/magento_host_bridge.py --div div5 [--div div6 ...] [--idle-timeout 7200]
"""

import argparse
import hmac
import json
import secrets
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from utils.config import DIVISIONS, DIVISIONS_URL, MAGENTO_CREDENTIALS
from utils.magento_session import MAX_WORKERS, SharedState

RATE_LIMIT_WAIT_SECONDS = 330
MAX_CRED_READS = 5
MAX_COST = 10


def origin_of(url):
    parts = urlsplit(url)
    return f"{parts.scheme}://{parts.netloc}"


class Bridge:
    def __init__(self, divisions, clock=time.monotonic):
        self.divisions = set(divisions)
        self.token = secrets.token_urlsafe(24)
        self.origins = {division: origin_of(DIVISIONS_URL[division]) for division in divisions}
        self.shared = SharedState()
        self.clock = clock
        self.stop_until = None
        self.reads = {division: 0 for division in divisions}
        self.last_activity = clock()
        self._lock = threading.Lock()

    def authorized(self, token):
        return hmac.compare_digest(token or "", self.token)

    def stopped(self):
        with self._lock:
            return self.stop_until is not None

    def remaining(self):
        with self._lock:
            return 0 if self.stop_until is None else max(0, round(self.stop_until - self.clock()))

    def report_429(self):
        with self._lock:
            self.stop_until = self.clock() + RATE_LIMIT_WAIT_SECONDS
        self.shared.rate_limited.set()

    def clear(self):
        with self._lock:
            self.stop_until = None
        self.shared.rate_limited.clear()

    def credentials(self, division):
        with self._lock:
            if self.reads[division] >= MAX_CRED_READS:
                return None, "credential read limit reached for this run"
            credentials = MAGENTO_CREDENTIALS[division]
            missing = [name for name, value in (
                ("MAGENTO_USERNAME", credentials["username"]),
                (f"MAGENTO_PASSWORD_{division.upper()}", credentials["password"])) if not value]
            if missing:
                return None, f"missing configuration in .env: {', '.join(missing)}"
            self.reads[division] += 1
            return {"username": credentials["username"], "password": credentials["password"]}, None

    def pace(self, cost):
        self.shared.pacer.begin()
        self.shared.budget.wait_for_room(cost, reserve=True)


def make_handler(bridge):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *args):
            pass

        def _origin(self):
            origin = self.headers.get("Origin")
            if origin in bridge.origins.values() or origin == "null":
                return origin
            return None

        def _send(self, status, payload=None):
            body = json.dumps(payload if payload is not None else {}).encode()
            self.send_response(status)
            origin = self._origin()
            if origin:
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Access-Control-Allow-Private-Network", "true")
                self.send_header("Vary", "Origin")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _loopback_host(self):
            host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
            return host in ("127.0.0.1", "localhost")

        def do_OPTIONS(self):
            if not self._loopback_host():
                return self._send(403, {"error": "host"})
            origin = self._origin()
            self.send_response(204)
            if origin:
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Access-Control-Allow-Methods", "GET")
                self.send_header("Access-Control-Allow-Headers", "*")
                self.send_header("Access-Control-Allow-Private-Network", "true")
                self.send_header("Vary", "Origin")
            self.send_header("Content-Length", "0")
            self.end_headers()

        def do_GET(self):
            if not self._loopback_host():
                return self._send(403, {"error": "host"})
            parts = urlsplit(self.path)
            query = {key: values[0] for key, values in parse_qs(parts.query).items()}
            if not bridge.authorized(query.get("t")):
                return self._send(403, {"error": "token"})
            bridge.last_activity = bridge.clock()
            route = parts.path
            if route == "/cred":
                division = query.get("div")
                if division not in bridge.divisions:
                    return self._send(404, {"error": "division not enabled in this run"})
                if self.headers.get("Origin") != bridge.origins[division]:
                    return self._send(403, {"error": "origin"})
                credentials, error = bridge.credentials(division)
                return self._send(200, credentials) if credentials else self._send(409, {"error": error})
            if route == "/pace":
                if bridge.stopped():
                    return self._send(409, {"stop": True, "reason": "429", "remaining": bridge.remaining()})
                try:
                    cost = max(1, min(MAX_COST, int(query.get("cost", 3))))
                except ValueError:
                    return self._send(400, {"error": "cost"})
                bridge.pace(cost)
                if bridge.stopped():
                    return self._send(409, {"stop": True, "reason": "429", "remaining": bridge.remaining()})
                return self._send(200, {"ok": True})
            if route == "/report429":
                bridge.report_429()
                return self._send(200, {"stop": True, "wait_seconds": RATE_LIMIT_WAIT_SECONDS})
            if route == "/clear":
                bridge.clear()
                return self._send(200, {"stop": False})
            if route == "/status":
                return self._send(200, {"stop": bridge.stopped(), "remaining": bridge.remaining(),
                                        "max_workers": MAX_WORKERS})
            return self._send(404, {"error": "route"})

    return Handler


def serve(bridge, idle_timeout):
    server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(bridge))
    server.daemon_threads = True

    def watchdog():
        while True:
            time.sleep(5)
            if bridge.clock() - bridge.last_activity > idle_timeout:
                server.shutdown()
                return

    threading.Thread(target=watchdog, daemon=True).start()
    print(json.dumps({"port": server.server_address[1], "token": bridge.token}), flush=True)
    server.serve_forever()
    server.server_close()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Local credential and pacing bridge for the host browser.")
    parser.add_argument("--div", action="append", required=True, choices=DIVISIONS)
    parser.add_argument("--idle-timeout", type=int, default=7200, help="seconds without calls before exiting")
    args = parser.parse_args(argv)
    serve(Bridge(sorted(set(args.div))), args.idle_timeout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
