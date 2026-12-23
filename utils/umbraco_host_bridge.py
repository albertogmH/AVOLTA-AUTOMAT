"""Local bridge between the host's integrated browser and the Umbraco login.

The agent drives the Copilot app's integrated browser (runPlaywrightCode) and cannot, and
must not, read `.env`. This process loads APP_USERNAME / APP_PASSWORD itself
(utils/config.py) and serves:

  GET /login-cred?t=TOKEN   login credentials as JSON (text/plain, no CORS headers), only to a
                            top-level browser navigation (Sec-Fetch-Dest: document). The
                            Umbraco ID page cannot fetch it (its CSP blocks it); an auxiliary
                            tab opened by the agent's Playwright code reads it and fills the
                            login form in the same call, so the values never reach the agent.
                            Max 5 reads per run.
  GET /status?t=TOKEN       counters only.

It binds to 127.0.0.1, answers only requests whose Host is loopback, authenticates every call
with a random per-run token, and exits after an idle timeout. Credentials are never printed
or logged. Start it, read the single JSON line it prints ({"port", "token"}), and stop it
(kill the PID) when the task ends.

    .venv/bin/python utils/umbraco_host_bridge.py [--idle-timeout 3600]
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

from utils import config

MAX_CRED_READS = 5


class Bridge:
    def __init__(self, clock=time.monotonic):
        self.token = secrets.token_urlsafe(24)
        self.clock = clock
        self.last_activity = clock()
        self.reads = 0
        self._lock = threading.Lock()

    def authorized(self, token):
        return hmac.compare_digest(token or "", self.token)

    def credentials(self):
        with self._lock:
            if self.reads >= MAX_CRED_READS:
                return None, "credential read limit reached for this run"
            credentials = config.APP_CREDENTIALS
            missing = [name for name, value in (
                ("APP_USERNAME", credentials["username"]),
                ("APP_PASSWORD", credentials["password"])) if not value]
            if missing:
                return None, f"missing configuration in .env: {', '.join(missing)}"
            self.reads += 1
            return {"username": credentials["username"], "password": credentials["password"]}, None


def make_handler(bridge):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *args):
            pass

        def _send(self, status, payload=None):
            body = json.dumps(payload if payload is not None else {}).encode()
            self.send_response(status)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _loopback_host(self):
            host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
            return host in ("127.0.0.1", "localhost")

        def do_GET(self):
            if not self._loopback_host():
                return self._send(403, {"error": "host"})
            parts = urlsplit(self.path)
            query = {key: values[0] for key, values in parse_qs(parts.query).items()}
            if not bridge.authorized(query.get("t")):
                return self._send(403, {"error": "token"})
            bridge.last_activity = bridge.clock()
            if parts.path == "/login-cred":
                if self.headers.get("Sec-Fetch-Dest") != "document":
                    return self._send(403, {"error": "navigation only"})
                credentials, error = bridge.credentials()
                return self._send(200, credentials) if credentials else self._send(409, {"error": error})
            if parts.path == "/status":
                return self._send(200, {"reads": bridge.reads, "max_reads": MAX_CRED_READS})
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
    parser = argparse.ArgumentParser(description="Local credential bridge for the Umbraco login.")
    parser.add_argument("--idle-timeout", type=int, default=3600, help="seconds without calls before exiting")
    args = parser.parse_args(argv)
    serve(Bridge(), args.idle_timeout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
