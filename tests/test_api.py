import tempfile, unittest
from pathlib import Path
from api.app import create_app
from services.rates import RateClient

class Stub(RateClient):
    def __init__(self, reply=None):
        super().__init__()
        self.reply, self.calls = reply or {"rates": {"KZT": 500}}, 0
    def _fetch(self, code):
        self.calls += 1
        if isinstance(self.reply, Exception):
            raise self.reply
        return self.reply

GOOD = {"title": "Книга", "category": "учёба", "amount": 10, "currency": "usd"}

class ApiTest(unittest.TestCase):
    def client(self, stub=None):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        c = create_app(str(Path(tmp.name) / "t.db"), stub or Stub(), ("u", "p")).test_client()
        c.environ_base["HTTP_AUTHORIZATION"] = "Basic dTpw"  # u:p
        return c
    def test_auth_required(self):
        c = self.client()
        for header in ("", "Basic dTp4"):
            c.environ_base["HTTP_AUTHORIZATION"] = header
            self.assertEqual(c.get("/api/expenses").status_code, 401)
    def test_create_and_list(self):
        c = self.client()
        r = c.post("/api/expenses", json=GOOD)
        self.assertEqual((r.status_code, r.json["amount_kzt"]), (201, 5000))
        self.assertEqual(c.get("/api/expenses").json, [r.json])
    def test_invalid_input(self):
        c = self.client()
        for patch in ({"amount": -1}, {"amount": True}, {"title": " "}, {"currency": "../x"}, {"date": "12.12.2026"}):
            with self.subTest(patch):
                self.assertEqual(c.post("/api/expenses", json={**GOOD, **patch}).status_code, 400)
        self.assertEqual(c.get("/api/expenses").json, [])
    def test_service_down(self):
        c = self.client(Stub(OSError("timeout")))
        self.assertEqual(c.post("/api/expenses", json=GOOD).status_code, 503)
        self.assertEqual(c.get("/api/expenses").json, [])
    def test_unknown_currency(self):
        c = self.client(Stub({"error-type": "unsupported-code"}))
        self.assertEqual(c.post("/api/expenses", json=GOOD).status_code, 400)
    def test_keyed_url_and_format(self):
        keyed = RateClient(key="K123")
        self.assertEqual(keyed.url("USD"), "https://v6.exchangerate-api.com/v6/K123/latest/USD")
        self.assertIn("open.er-api.com", RateClient(key="").url("USD"))
        keyed._fetch = lambda code: {"result": "success", "conversion_rates": {"KZT": 480}}
        self.assertEqual(keyed.to_kzt("USD"), 480)
        keyed.cache.clear()
        keyed._fetch = lambda code: {"result": "error", "error-type": "invalid-key"}
        with self.assertRaises(Exception) as cm:
            keyed.to_kzt("USD")
        self.assertEqual(type(cm.exception).__name__, "RateUnavailable")
    def test_bad_reply(self):
        c = self.client(Stub({"rates": {}}))
        self.assertEqual(c.post("/api/expenses", json=GOOD).status_code, 503)
    def test_cache_and_report(self):
        stub = Stub()
        c = self.client(stub)
        c.post("/api/expenses", json=GOOD)
        c.post("/api/expenses", json=GOOD)
        self.assertEqual(stub.calls, 1)
        self.assertEqual(c.get("/api/report").json, [{"category": "учёба", "total_kzt": 10000}])
    def test_delete(self):
        c = self.client()
        i = c.post("/api/expenses", json=GOOD).json["id"]
        self.assertEqual(c.delete(f"/api/expenses/{i}").status_code, 204)
        self.assertEqual(c.delete(f"/api/expenses/{i}").status_code, 404)
