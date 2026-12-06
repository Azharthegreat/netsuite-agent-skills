import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import je_balance_check as jb  # noqa: E402

FIXTURES = os.path.join(ROOT, "fixtures")
SCRIPT = os.path.join(ROOT, "scripts", "je_balance_check.py")


def fx(name):
    return os.path.join(FIXTURES, name)


def run_check(name, **kw):
    delimiter = kw.get("delimiter", ",")
    headers, rows = jb.read_rows(fx(name), delimiter)
    return jb.check(headers, rows, jb.Options(**kw))


def codes(report, severity=None, journal=None):
    return sorted(i.code for i in report.issues
                  if severity in (None, i.severity) and journal in (None, i.journal))


class CheckerTests(unittest.TestCase):
    def test_clean_file_has_no_issues(self):
        report = run_check("je_ok.csv")
        self.assertEqual(codes(report), [])
        self.assertEqual(len(report.journals), 2)
        self.assertTrue(all(j["balanced"] for j in report.journals.values()))

    def test_dash_counts_as_empty(self):
        report = run_check("je_ok.csv")
        self.assertEqual(report.journals["JE-EXAMPLE-002"]["debit"], "250.50")
        self.assertEqual(report.journals["JE-EXAMPLE-002"]["credit"], "250.50")

    def test_unbalanced_journal(self):
        report = run_check("je_bad.csv")
        self.assertIn("UNBALANCED", codes(report, journal="JE-EXAMPLE-101"))
        self.assertFalse(report.journals["JE-EXAMPLE-101"]["balanced"])

    def test_mixed_currency(self):
        report = run_check("je_bad.csv")
        self.assertIn("MIXED_CURRENCY", codes(report, journal="JE-EXAMPLE-102"))

    def test_missing_account(self):
        report = run_check("je_bad.csv")
        self.assertIn("MISSING_ACCOUNT", codes(report, journal="JE-EXAMPLE-103"))

    def test_whitespace_and_decimals(self):
        report = run_check("je_bad.csv")
        found = codes(report, journal="JE-EXAMPLE-104")
        self.assertIn("ACCOUNT_WHITESPACE", found)
        self.assertIn("TOO_MANY_DECIMALS", found)

    def test_single_line_journal(self):
        report = run_check("je_bad.csv")
        self.assertIn("TOO_FEW_LINES", codes(report, journal="JE-EXAMPLE-105"))

    def test_total_row_is_caught(self):
        report = run_check("je_bad.csv")
        self.assertIn("TOTAL_ROW", codes(report))

    def test_accounts_file(self):
        known = jb.load_accounts(fx("accounts.txt"))
        self.assertEqual(len(known), 5)
        report = run_check("je_ok.csv", accounts=known)
        self.assertEqual(codes(report, "error"), [])

    def test_unknown_account_against_list(self):
        known = jb.load_accounts(fx("accounts.txt"))
        known.discard("40000 Sales")
        report = run_check("je_ok.csv", accounts=known)
        self.assertIn("UNKNOWN_ACCOUNT", codes(report))

    def test_number_only_account_is_accepted(self):
        self.assertTrue(jb.account_known("11000", {"11000 Accounts Receivable"}))
        self.assertFalse(jb.account_known("1100", {"11000 Accounts Receivable"}))

    def test_intercompany_ok(self):
        report = run_check("je_intercompany_ok.csv", intercompany=True,
                           line_subsidiary_col="Line Subsidiary", currency_col="Currency")
        self.assertEqual(codes(report, "error"), [])

    def test_intercompany_needs_four_lines(self):
        headers, rows = jb.read_rows(fx("je_intercompany_ok.csv"), ",")
        report = jb.check(headers, rows[:2], jb.Options(intercompany=True))
        self.assertIn("TOO_FEW_LINES", codes(report))

    def test_comma_decimal_mark_and_delimiter(self):
        report = run_check("je_semicolon_comma_decimal.csv", delimiter=";", decimal_mark=",")
        self.assertEqual(codes(report), [])
        self.assertEqual(report.journals["JE-EXAMPLE-201"]["debit"], "1234.50")

    def test_missing_required_column_raises(self):
        headers, rows = jb.read_rows(fx("je_ok.csv"), ",")
        with self.assertRaises(jb.InputError):
            jb.check(headers, rows, jb.Options(account_col="GL Account"))

    def test_header_value_drift_warns(self):
        headers = ["External ID", "Date", "Account", "Debit", "Credit"]
        rows = [["X1", "01/01/2026", "10000 Checking", "5", ""],
                ["X1", "01/02/2026", "40000 Sales", "", "5"]]
        report = jb.check(headers, rows, jb.Options())
        self.assertIn("HEADER_VALUE_DRIFT", codes(report, "warning"))

    def test_blank_header_is_error(self):
        headers = ["External ID", "", "Account", "Debit", "Credit"]
        report = jb.check(headers, [], jb.Options())
        self.assertIn("BLANK_HEADER", codes(report, "error"))


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, SCRIPT] + list(args),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)

    def test_exit_zero_on_clean(self):
        res = self.run_cli(fx("je_ok.csv"))
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_exit_one_on_bad(self):
        res = self.run_cli(fx("je_bad.csv"))
        self.assertEqual(res.returncode, 1)
        self.assertIn("UNBALANCED", res.stdout)

    def test_exit_two_on_missing_file(self):
        res = self.run_cli(fx("nope.csv"))
        self.assertEqual(res.returncode, 2)

    def test_json_output_parses(self):
        import json
        res = self.run_cli(fx("je_bad.csv"), "--format", "json")
        data = json.loads(res.stdout)
        self.assertIn("issues", data)
        self.assertEqual(data["journals"]["JE-EXAMPLE-101"]["balanced"], False)


if __name__ == "__main__":
    unittest.main()
