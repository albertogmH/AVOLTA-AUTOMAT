import json
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from utils import umbraco_host_bridge as bridge_module

NAVIGATION = {"Sec-Fetch-Dest": "document"}


def fetch(port, path, headers=None):
    request = urllib.request.Request(f"http://127.0.0.1:{port}{path}")
    for name, value in (headers or {}).items():
        request.add_header(name, value)
    try:
        with urllib.request.urlopen(request) as response:
            return response.status, json.loads(response.read()), response.headers
    except urllib.error.HTTPError as error:
        return error.code, json.loads(error.read()), error.headers


class BridgeEndpointTests(unittest.TestCase):
    def setUp(self):
        self.original = bridge_module.config.APP_CREDENTIALS
        bridge_module.config.APP_CREDENTIALS = {"username": "user", "password": "secret"}
        self.bridge = bridge_module.Bridge()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), bridge_module.make_handler(self.bridge))
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.t = f"t={self.bridge.token}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        bridge_module.config.APP_CREDENTIALS = self.original

    def test_requires_token(self):
        self.assertEqual(fetch(self.port, "/status?t=wrong")[0], 403)
        self.assertEqual(fetch(self.port, "/login-cred", NAVIGATION)[0], 403)

    def test_credentials_only_to_navigation_and_without_cors_headers(self):
        self.assertEqual(fetch(self.port, f"/login-cred?{self.t}")[0], 403)
        self.assertEqual(fetch(self.port, f"/login-cred?{self.t}", {"Sec-Fetch-Dest": "empty"})[0], 403)
        status, body, headers = fetch(self.port, f"/login-cred?{self.t}", NAVIGATION)
        self.assertEqual((status, body["username"]), (200, "user"))
        self.assertIsNone(headers["Access-Control-Allow-Origin"])
        self.assertEqual(headers["Cache-Control"], "no-store")

    def test_non_loopback_host_is_rejected(self):
        status = fetch(self.port, f"/login-cred?{self.t}", {**NAVIGATION, "Host": "evil.example"})[0]
        self.assertEqual(status, 403)

    def test_credential_reads_are_capped(self):
        statuses = [fetch(self.port, f"/login-cred?{self.t}", NAVIGATION)[0]
                    for _ in range(bridge_module.MAX_CRED_READS + 1)]
        self.assertEqual(statuses[-1], 409)

    def test_missing_configuration_names_only_the_variable(self):
        bridge_module.config.APP_CREDENTIALS = {"username": "", "password": "secret"}
        status, body, _ = fetch(self.port, f"/login-cred?{self.t}", NAVIGATION)
        self.assertEqual(status, 409)
        self.assertIn("APP_USERNAME", body["error"])
        self.assertNotIn("secret", json.dumps(body))

    def test_status_exposes_counters_only(self):
        fetch(self.port, f"/login-cred?{self.t}", NAVIGATION)
        status, body, _ = fetch(self.port, f"/status?{self.t}")
        self.assertEqual((status, body), (200, {"reads": 1, "max_reads": bridge_module.MAX_CRED_READS}))


if __name__ == "__main__":
    unittest.main()
