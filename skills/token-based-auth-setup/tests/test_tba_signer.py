import base64
import hashlib
import hmac
import os
import sys
import unittest
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "templates"))
import tba_signer as t  # noqa: E402

URL = "https://tstdrv1234567.suitetalk.api.netsuite.com/services/rest/record/v1/customer/107?fields=companyName,email"
OAUTH = {
    "oauth_consumer_key": "ck",
    "oauth_token": "tk",
    "oauth_nonce": "nonce123",
    "oauth_timestamp": "1700000000",
    "oauth_signature_method": "HMAC-SHA256",
    "oauth_version": "1.0",
}
with open(os.path.join(ROOT, "fixtures", "expected_base_string.txt"), "r", encoding="utf-8") as _fh:
    EXPECTED_BASE = _fh.read().strip()


class BaseStringTests(unittest.TestCase):
    def test_matches_hand_built_string(self):
        self.assertEqual(t.base_string("get", URL, OAUTH), EXPECTED_BASE)

    def test_no_query_url_has_only_oauth_params(self):
        base = t.base_string("GET", "https://tstdrv1234567.suitetalk.api.netsuite.com/services/rest/record/v1/employee/40", OAUTH)
        self.assertTrue(base.startswith("GET&https%3A%2F%2Ftstdrv1234567.suitetalk.api.netsuite.com%2Fservices%2Frest%2Frecord%2Fv1%2Femployee%2F40&oauth_consumer_key%3Dck"))

    def test_realm_and_signature_excluded(self):
        params = dict(OAUTH, realm="TSTDRV1234567", oauth_signature="zzz")
        self.assertEqual(t.base_string("GET", URL, params), EXPECTED_BASE)

    def test_restlet_query_params_sorted_in(self):
        url = "https://tstdrv1234567.restlets.api.netsuite.com/app/site/hosting/restlet.nl?script=6&deploy=1&customParam=someValue"
        base = t.base_string("POST", url, OAUTH)
        decoded = urllib.parse.unquote(urllib.parse.unquote(base.split("&", 2)[2]))
        self.assertTrue(decoded.startswith("customParam=someValue&deploy=1&oauth_consumer_key=ck"))
        self.assertTrue(decoded.endswith("oauth_version=1.0&script=6"))

    def test_space_in_value_is_percent_20(self):
        base = t.base_string("GET", "https://x.suitetalk.api.netsuite.com/a?q=a b", OAUTH)
        self.assertIn("q%3Da%2520b", base)


class SignatureTests(unittest.TestCase):
    def test_signature_is_base64_hmac_sha256(self):
        sig = t.signature(EXPECTED_BASE, "cs&1", "ts")
        key = b"cs%261&ts"
        expected = base64.b64encode(hmac.new(key, EXPECTED_BASE.encode(), hashlib.sha256).digest()).decode()
        self.assertEqual(sig, expected)

    def test_header_shape(self):
        header = t.build_authorization_header("GET", URL, "TSTDRV1234567", "ck", "csecret", "tk", "tsecret",
                                              nonce="nonce123", timestamp=1700000000)
        self.assertTrue(header.startswith('OAuth realm="TSTDRV1234567", oauth_consumer_key="ck", oauth_token="tk"'))
        self.assertIn('oauth_signature_method="HMAC-SHA256"', header)
        self.assertIn('oauth_version="1.0"', header)
        self.assertIn('oauth_timestamp="1700000000"', header)
        sig = t.signature(EXPECTED_BASE, "csecret", "tsecret")
        self.assertIn('oauth_signature="%s"' % urllib.parse.quote(sig, safe=""), header)

    def test_secrets_never_in_header(self):
        header = t.build_authorization_header("GET", URL, "TSTDRV1234567", "ck", "csecret", "tk", "tsecret")
        self.assertNotIn("csecret", header)
        self.assertNotIn("tsecret", header)

    def test_fresh_nonce_each_call(self):
        a = t.build_authorization_header("GET", URL, "R", "ck", "cs", "tk", "ts")
        b = t.build_authorization_header("GET", URL, "R", "ck", "cs", "tk", "ts")
        self.assertNotEqual(a, b)

    def test_sha1_never_used(self):
        header = t.build_authorization_header("GET", URL, "R", "ck", "cs", "tk", "ts")
        self.assertNotIn("SHA1", header)


class EnvHookTests(unittest.TestCase):
    NAMES = ("NS_REALM", "NS_CONSUMER_KEY", "NS_CONSUMER_SECRET", "NS_TOKEN_ID", "NS_TOKEN_SECRET")

    def setUp(self):
        self.saved = {n: os.environ.pop(n, None) for n in self.NAMES}

    def tearDown(self):
        for n, v in self.saved.items():
            if v is None:
                os.environ.pop(n, None)
            else:
                os.environ[n] = v

    def test_missing_variables_named(self):
        with self.assertRaises(RuntimeError) as ctx:
            t.hook_from_env()
        self.assertIn("NS_REALM", str(ctx.exception))

    def test_hook_returns_authorization(self):
        for n in self.NAMES:
            os.environ[n] = "x-" + n.lower()
        hook = t.hook_from_env()
        headers = hook("GET", URL)
        self.assertEqual(list(headers), ["Authorization"])
        self.assertTrue(headers["Authorization"].startswith("OAuth realm="))


class OracleDocumentationVectorTests(unittest.TestCase):
    """Oracle's published TBA example (The Signature for Web Services and RESTlets): base string and signature."""

    def setUp(self):
        import json
        with open(os.path.join(ROOT, "fixtures", "oracle_doc_vector.json"), "r", encoding="utf-8") as fh:
            self.v = json.load(fh)
        self.oauth = {
            "oauth_consumer_key": self.v["consumer_key"],
            "oauth_token": self.v["token_id"],
            "oauth_nonce": self.v["nonce"],
            "oauth_timestamp": self.v["timestamp"],
            "oauth_signature_method": "HMAC-SHA256",
            "oauth_version": "1.0",
        }

    def test_base_strings_match_oracle(self):
        for case in self.v["cases"]:
            with self.subTest(case["name"]):
                self.assertEqual(t.base_string(case["method"], case["url"], self.oauth), case["base_string"])

    def test_signatures_match_oracle(self):
        for case in self.v["cases"]:
            with self.subTest(case["name"]):
                header = t.build_authorization_header(
                    case["method"], case["url"], self.v["realm"], self.v["consumer_key"], self.v["consumer_secret"],
                    self.v["token_id"], self.v["token_secret"], nonce=self.v["nonce"], timestamp=self.v["timestamp"])
                self.assertIn('oauth_signature="%s"' % case["header_signature"], header)
                self.assertTrue(header.startswith('OAuth realm="%s", ' % self.v["realm"]))


if __name__ == "__main__":
    unittest.main()
