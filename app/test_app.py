"""Тесты сервиса readings (запускаются в конвейере: python -m unittest -v)."""
import json
import threading
import unittest
import urllib.error
import urllib.request

import app


class ReadingsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = app.make_server(0)                     # свободный порт
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}"
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def request(self, method, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method,
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=3) as resp:
                return resp.status, json.loads(resp.read())
        except urllib.error.HTTPError as err:
            return err.code, json.loads(err.read())

    def test_info(self):
        code, body = self.request("GET", "/")
        self.assertEqual(code, 200)
        self.assertEqual(body["app"], "readings")
        self.assertTrue(body["message"].startswith("readings"))
        self.assertIn("version", body)

    def test_health(self):
        self.assertEqual(self.request("GET", "/healthz"), (200, {"status": "ok"}))

    def test_post_and_list(self):
        code, body = self.request("POST", "/readings", {"device": "dev-kitchen-01", "value": 21.5})
        self.assertEqual(code, 201)
        self.assertEqual(body["device"], "dev-kitchen-01")
        code, body = self.request("GET", "/readings")
        self.assertEqual(code, 200)
        self.assertGreaterEqual(body["count"], 1)

    def test_bad_reading(self):
        code, _ = self.request("POST", "/readings", {"device": "dev-1"})
        self.assertEqual(code, 400)

    def test_not_found(self):
        code, _ = self.request("GET", "/nope")
        self.assertEqual(code, 404)


if __name__ == "__main__":
    unittest.main()
