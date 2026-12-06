import base64
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import check_jwt_claims as c  # noqa: E402

FIX = os.path.join(ROOT, "fixtures")
AUD = "https://tstdrv1234567.suitetalk.api.netsuite.com/services/rest/auth/oauth2/v1/token"
NOW = 1700000100


def seg(obj):
    raw = json.dumps(obj, separators=(",", ":")).encode()
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def make(header=None, payload=None):
    h = {"typ": "JWT", "alg": "PS256", "kid": "EXAMPLE"}
    p = {"iss": "cid", "scope": "restlets,rest_webservices", "aud": AUD, "iat": 1700000000, "exp": 1700001800}
    h.update(header or {})
    p.update(payload or {})
    return "%s.%s.c2ln" % (seg(h), seg(p))


def levels(text, now=NOW):
    return [lvl for lvl, _ in c.check_jwt(text, now=now)]


class ClaimTests(unittest.TestCase):
    def test_good_token_ok(self):
        self.assertEqual(levels(make()), ["OK"])

    def test_scope_list_form_ok(self):
        self.assertEqual(levels(make(payload={"scope": ["restlets"]})), ["OK"])

    def test_lifetime_exactly_3600_is_error(self):
        self.assertIn("ERROR", levels(make(payload={"exp": 1700003600})))

    def test_lifetime_3599_warns_not_errors(self):
        out = levels(make(payload={"exp": 1700003599}))
        self.assertNotIn("ERROR", out)
        self.assertIn("WARN", out)

    def test_rs256_rejected(self):
        self.assertIn("ERROR", levels(make(header={"alg": "RS256"})))

    def test_all_documented_algs_accepted(self):
        for alg in ("PS256", "PS384", "PS512", "ES256", "ES384", "ES512"):
            self.assertNotIn("ERROR", levels(make(header={"alg": alg})), alg)

    def test_missing_kid(self):
        self.assertIn("ERROR", levels(make(header={"kid": ""})))

    def test_wrong_aud_host(self):
        bad = "https://tstdrv1234567.restlets.api.netsuite.com/services/rest/auth/oauth2/v1/token"
        self.assertIn("ERROR", levels(make(payload={"aud": bad})))

    def test_underscore_in_aud(self):
        bad = "https://TSTDRV_SB1.suitetalk.api.netsuite.com/services/rest/auth/oauth2/v1/token"
        self.assertIn("ERROR", levels(make(payload={"aud": bad})))

    def test_unknown_scope(self):
        self.assertIn("ERROR", levels(make(payload={"scope": "restlets,everything"})))

    def test_expired_warns(self):
        self.assertIn("WARN", levels(make(), now=1800000000))

    def test_future_iat_warns(self):
        self.assertIn("WARN", levels(make(), now=1600000000))

    def test_not_three_parts(self):
        self.assertEqual(levels("abc.def"), ["ERROR"])

    def test_pem_refused(self):
        out = c.check_jwt("-----BEGIN PRIVATE KEY-----\nabc\n-----END PRIVATE KEY-----")
        self.assertEqual(out[0][0], "ERROR")
        self.assertIn("PEM", out[0][1])

    def test_client_assertion_prefix_stripped(self):
        self.assertEqual(levels("client_assertion=" + make()), ["OK"])


class CliTests(unittest.TestCase):
    def run_cli(self, name):
        script = os.path.join(ROOT, "scripts", "check_jwt_claims.py")
        return subprocess.run(
            [sys.executable, script, os.path.join(FIX, name), "--now", str(NOW)],
            capture_output=True, text=True,
        )

    def test_good_fixture_exit_zero(self):
        r = self.run_cli("good_token.txt")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("OK", r.stdout)

    def test_bad_fixture_exit_one_and_lists_problems(self):
        r = self.run_cli("bad_token.txt")
        self.assertEqual(r.returncode, 1)
        for needle in ("alg", "kid", "scope", "aud", "exp - iat"):
            self.assertIn(needle, r.stdout)

    def test_key_fixture_refused(self):
        r = self.run_cli("not_a_jwt_key.txt")
        self.assertEqual(r.returncode, 1)
        self.assertIn("PEM", r.stdout)


if __name__ == "__main__":
    unittest.main()
