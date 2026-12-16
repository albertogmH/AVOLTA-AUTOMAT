import json
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from utils import magento_host_bridge as bridge_module


def fetch(port, path, origin=None):
    request = urllib.request.Request(f"http://127.0.0.1:{port}{path}")
    if origin:
        request.add_header("Origin", origin)
    try:
        with urllib.request.urlopen(request) as response:
            return response.status, json.loads(response.read()), response.headers
    except urllib.error.HTTPError as error:
        return error.code, json.loads(error.read()), error.headers


class BridgeEndpointTests(unittest.TestCase):
    def setUp(self):
        self.original = bridge_module.MAGENTO_CREDENTIALS
        bridge_module.MAGENTO_CREDENTIALS = {"div5": {"username": "user", "password": "secret"}}
        self.bridge = bridge_module.Bridge(["div5"])
        self.bridge.shared.pacer.gap = 0
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), bridge_module.make_handler(self.bridge))
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.t = f"t={self.bridge.token}"
        self.origin = bridge_module.origin_of(bridge_module.DIVISIONS_URL["div5"])

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        bridge_module.MAGENTO_CREDENTIALS = self.original

    def test_requires_token(self):
        self.assertEqual(fetch(self.port, "/pace?t=wrong")[0], 403)

    def test_credentials_only_to_the_admin_origin_and_with_cors_header(self):
        self.assertEqual(fetch(self.port, f"/cred?div=div5&{self.t}")[0], 403)
        self.assertEqual(fetch(self.port, f"/cred?div=div5&{self.t}", "https://evil.example")[0], 403)
        status, body, headers = fetch(self.port, f"/cred?div=div5&{self.t}", self.origin)
        self.assertEqual((status, body["username"]), (200, "user"))
        self.assertEqual(headers["Access-Control-Allow-Origin"], self.origin)

    def test_division_not_enabled_is_rejected(self):
        self.assertEqual(fetch(self.port, f"/cred?div=div6&{self.t}", self.origin)[0], 404)

    def test_credential_reads_are_capped(self):
        statuses = [fetch(self.port, f"/cred?div=div5&{self.t}", self.origin)[0]
                    for _ in range(bridge_module.MAX_CRED_READS + 1)]
        self.assertEqual(statuses[-1], 409)

    def test_429_stops_pace_until_cleared(self):
        self.assertEqual(fetch(self.port, f"/pace?{self.t}")[0], 200)
        fetch(self.port, f"/report429?{self.t}")
        status, body, _ = fetch(self.port, f"/pace?{self.t}")
        self.assertEqual((status, body["stop"]), (409, True))
        fetch(self.port, f"/clear?{self.t}")
        self.assertEqual(fetch(self.port, f"/pace?{self.t}")[0], 200)


if __name__ == "__main__":
    unittest.main()
