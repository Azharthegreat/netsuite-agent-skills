import email.message
import io
import json
import os
import sys
import unittest
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "templates"))
import suiteql_paged as m  # noqa: E402

FIX = os.path.join(ROOT, "fixtures")
HOST = "tstdrv1234567.suitetalk.api.netsuite.com"


def load(name):
    with open(os.path.join(FIX, name), "r", encoding="utf-8") as handle:
        return json.load(handle)


class FakeResponse:
    def __init__(self, payload):
        self._raw = json.dumps(payload).encode("utf-8")

    def read(self):
        return self._raw

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class FakeOpener:
    """Returns queued payloads, or raises queued (status, payload) errors, and records requests."""

    def __init__(self, queue):
        self.queue = list(queue)
        self.requests = []

    def __call__(self, request, timeout=None):
        self.requests.append(request)
        item = self.queue.pop(0)
        if isinstance(item, tuple):
            status, payload = item
            raise urllib.error.HTTPError(
                request.full_url, status, "err", email.message.Message(), io.BytesIO(json.dumps(payload).encode())
            )
        return FakeResponse(item)


def hook(method, url):
    return {"Authorization": "Bearer PLACEHOLDER"}


def run(queue, **kw):
    opener = FakeOpener(queue)
    sleeps = []
    kw.setdefault("page_size", 2)
    rows = list(m.iter_rows(HOST, "SELECT id FROM transaction ORDER BY id", auth_hook=hook,
                            opener=opener, sleep=sleeps.append, **kw))
    return rows, opener, sleeps


class PagingTests(unittest.TestCase):
    def test_three_pages_in_order(self):
        rows, opener, _ = run([load("page1.json"), load("page2.json"), load("page3.json")])
        self.assertEqual([r["id"] for r in rows], ["1", "2", "3", "4", "5"])
        urls = [r.full_url for r in opener.requests]
        self.assertTrue(urls[0].endswith("limit=2&offset=0"))
        self.assertTrue(urls[1].endswith("limit=2&offset=2"))
        self.assertTrue(urls[2].endswith("limit=2&offset=4"))

    def test_request_shape(self):
        _, opener, _ = run([load("page3.json")], params=["SalesOrd"])
        req = opener.requests[0]
        self.assertEqual(req.get_method(), "POST")
        self.assertEqual(req.get_header("Prefer"), "transient")
        self.assertEqual(req.get_header("Content-type"), "application/json")
        body = json.loads(req.data.decode())
        self.assertEqual(body["q"], "SELECT id FROM transaction ORDER BY id")
        self.assertEqual(body["params"], ["SalesOrd"])
        self.assertIn("/services/rest/query/v1/suiteql?", req.full_url)

    def test_works_without_has_more(self):
        rows, opener, _ = run([load("nohasmore_page1.json"), load("nohasmore_page2.json"), load("nohasmore_page3.json")])
        self.assertEqual(len(rows), 5)
        self.assertEqual(len(opener.requests), 3)

    def test_max_rows_stops_early(self):
        rows, opener, _ = run([load("page1.json")], max_rows=1)
        self.assertEqual(len(rows), 1)
        self.assertEqual(len(opener.requests), 1)

    def test_adapts_to_smaller_server_page(self):
        first = load("page1.json")  # count 2, hasMore true
        rows, opener, _ = run([first, load("page2.json"), load("page3.json")], page_size=1000)
        self.assertTrue(opener.requests[0].full_url.endswith("limit=1000&offset=0"))
        self.assertTrue(opener.requests[1].full_url.endswith("limit=2&offset=2"))
        self.assertEqual(len(rows), 5)

    def test_empty_page_with_has_more_stops(self):
        bad = {"count": 0, "offset": 0, "hasMore": True, "totalResults": 9, "items": []}
        with self.assertRaises(m.SuiteQLError):
            run([bad])

    def test_ceiling(self):
        old = m.CEILING
        m.CEILING = 4
        try:
            with self.assertRaises(m.SuiteQLError) as ctx:
                run([load("page1.json"), load("page2.json"), load("page3.json")])
            self.assertIn("ceiling", str(ctx.exception))
        finally:
            m.CEILING = old


class ErrorTests(unittest.TestCase):
    def test_retries_429_then_succeeds(self):
        rows, opener, sleeps = run([(429, load("error_429.json")), load("page3.json")])
        self.assertEqual(len(rows), 1)
        self.assertEqual(len(opener.requests), 2)
        self.assertEqual(len(sleeps), 1)

    def test_gives_up_after_budget(self):
        queue = [(429, load("error_429.json"))] * 3
        with self.assertRaises(m.SuiteQLError) as ctx:
            run(queue, max_attempts=3)
        self.assertIn("CONCURRENCY_LIMIT_EXCEEDED", str(ctx.exception))

    def test_400_not_retried_and_reports_code(self):
        with self.assertRaises(m.SuiteQLError) as ctx:
            run([(400, load("error_400.json")), load("page3.json")])
        self.assertIn("INVALID_CONTENT", str(ctx.exception))

    def test_error_text_has_no_auth_header(self):
        with self.assertRaises(m.SuiteQLError) as ctx:
            run([(400, load("error_400.json"))])
        self.assertNotIn("PLACEHOLDER", str(ctx.exception))
        self.assertNotIn("Bearer", str(ctx.exception))


class GuardTests(unittest.TestCase):
    def test_bad_host_rejected(self):
        for host in ("example.com", "https://tstdrv1234567.suitetalk.api.netsuite.com", "a b.suitetalk.api.netsuite.com"):
            with self.assertRaises(ValueError):
                list(m.iter_rows(host, "SELECT 1", auth_hook=hook, opener=FakeOpener([])))

    def test_default_auth_hook_is_a_stub(self):
        with self.assertRaises(NotImplementedError):
            list(m.iter_rows(HOST, "SELECT 1", opener=FakeOpener([load("page3.json")])))


if __name__ == "__main__":
    unittest.main()
