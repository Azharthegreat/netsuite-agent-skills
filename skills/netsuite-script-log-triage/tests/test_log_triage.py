import io
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import log_triage  # noqa: E402

FIXTURES = os.path.join(ROOT, "fixtures")
SCRIPT = os.path.join(ROOT, "scripts", "log_triage.py")


def fixture(name):
    return os.path.join(FIXTURES, name)


def run_triage(path, overrides=None, delimiter=",", levels=("error", "emergency")):
    triage = log_triage.Triage(set(levels))
    log_triage.read_file(path, triage, overrides or {}, delimiter, "utf-8-sig")
    return triage


class SampleExportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.triage = run_triage(fixture("execution_log_sample.csv"))

    def test_row_and_error_counts(self):
        self.assertEqual(self.triage.rows, 21)
        self.assertEqual(self.triage.error_rows, 16)
        self.assertEqual(self.triage.level_counts["Debug"], 3)
        self.assertEqual(self.triage.level_counts["Audit"], 2)

    def test_counts_by_code(self):
        expected = {
            "SSS_USAGE_LIMIT_EXCEEDED": 4,
            "UNEXPECTED_ERROR": 3,
            "SSS_TIME_LIMIT_EXCEEDED": 2,
            "INVALID_FLD_VALUE": 2,
            "RCRD_HAS_BEEN_CHANGED": 2,
            "TypeError": 1,
            "SSS_STATEMENT_COUNT_EXCEEDED": 1,
            "UNCLASSIFIED": 1,
        }
        self.assertEqual(dict(self.triage.by_code), expected)

    def test_differing_numbers_share_one_signature(self):
        sigs = [sig for (code, sig) in self.triage.by_signature if code == "INVALID_FLD_VALUE"]
        self.assertEqual(len(sigs), 1)
        self.assertIn("<n>", sigs[0])
        key = ("INVALID_FLD_VALUE", sigs[0])
        self.assertEqual(self.triage.by_signature[key]["count"], 2)

    def test_json_details_use_the_message_field(self):
        sigs = [sig for (code, sig) in self.triage.by_signature if code == "SSS_USAGE_LIMIT_EXCEEDED"]
        self.assertEqual(sigs, ["Script Execution Usage Limit Exceeded"])

    def test_counts_by_script_and_deployment(self):
        counts = {k: v["count"] for k, v in self.triage.by_script.items()}
        self.assertEqual(counts[("Example Sales Order UE", "customdeploy_example_ue_so")], 6)
        self.assertEqual(counts[("Example Order Sync MR", "customdeploy_example_mr")], 4)
        self.assertEqual(sum(counts.values()), 16)

    def test_time_range_is_parsed(self):
        self.assertEqual(min(self.triage.times).strftime("%Y-%m-%d %H:%M"), "2026-12-01 09:10")
        self.assertEqual(max(self.triage.times).strftime("%Y-%m-%d %H:%M"), "2026-12-04 07:00")

    def test_report_surfaces_limit_codes(self):
        report = log_triage.render(self.triage, 10)
        self.assertIn("## Limits and platform errors", report)
        for code in ("SSS_USAGE_LIMIT_EXCEEDED", "SSS_TIME_LIMIT_EXCEEDED",
                     "SSS_STATEMENT_COUNT_EXCEEDED", "UNEXPECTED_ERROR"):
            self.assertIn("| %s |" % code, report)
        self.assertNotIn("| RCRD_HAS_BEEN_CHANGED | 2 | Example", report)

    def test_report_has_all_sections_and_no_em_dash(self):
        report = log_triage.render(self.triage, 10)
        for heading in ("## Errors by type", "## Top message signatures",
                        "## Errors by script and deployment", "## Not in the catalog"):
            self.assertIn(heading, report)
        self.assertNotIn(chr(0x2014), report)

    def test_top_limits_rows(self):
        report = log_triage.render(self.triage, 2)
        self.assertIn("2 more scripts not shown", report)

    def test_oracle_and_community_sources_are_labelled(self):
        report = log_triage.render(self.triage, 10)
        self.assertIn("Oracle help", report)
        self.assertIn("community or third-party, verify", report)


class ColumnTests(unittest.TestCase):
    def test_custom_columns_and_delimiter_via_overrides(self):
        triage = run_triage(
            fixture("execution_log_custom_columns.csv"), delimiter=";",
            overrides={"type": "Log Level", "date": "Created", "script": "Script Name",
                       "title": "Subject", "details": "Message"})
        self.assertEqual(triage.rows, 4)
        self.assertEqual(triage.by_code["SSS_USAGE_LIMIT_EXCEEDED"], 2)
        self.assertEqual(triage.by_code["SSS_REQUEST_LIMIT_EXCEEDED"], 1)
        self.assertEqual(triage.error_rows, 3)

    def test_aliases_find_custom_columns_without_overrides(self):
        header = ["Log Level", "Created", "Script Name", "Subject", "Message"]
        cols = log_triage.find_columns(header, {})
        self.assertEqual(cols["type"], "Log Level")
        self.assertEqual(cols["date"], "Created")
        self.assertEqual(cols["script"], "Script Name")
        self.assertEqual(cols["details"], "Message")
        self.assertIsNone(cols["deployment"])

    def test_override_for_missing_column_is_an_input_error(self):
        with self.assertRaises(log_triage.InputError):
            log_triage.find_columns(["A", "B"], {"details": "Nope"})

    def test_no_text_column_is_an_input_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "x.csv")
            with open(path, "w") as handle:
                handle.write("Foo,Bar\n1,2\n")
            with self.assertRaises(log_triage.InputError):
                run_triage(path)

    def test_file_without_type_column_falls_back_to_text_detection(self):
        triage = run_triage(fixture("execution_log_no_type.csv"))
        self.assertEqual(triage.rows, 3)
        self.assertEqual(triage.error_rows, 2)
        self.assertEqual(triage.by_code["SSS_TIME_LIMIT_EXCEEDED"], 1)
        self.assertEqual(triage.by_code["UNCLASSIFIED"], 1)

    def test_error_levels_option_widens_the_selection(self):
        triage = run_triage(fixture("execution_log_sample.csv"),
                            levels=("error", "emergency", "audit"))
        self.assertEqual(triage.error_rows, 18)


class ParsingTests(unittest.TestCase):
    def test_detect_code_prefers_json_name(self):
        details = '{"type":"error.SuiteScriptError","name":"SSS_USAGE_LIMIT_EXCEEDED","message":"x"}'
        self.assertEqual(log_triage.detect_code("Error", details), "SSS_USAGE_LIMIT_EXCEEDED")

    def test_detect_code_finds_unknown_sss_code(self):
        self.assertEqual(log_triage.detect_code("t", "SSS_SOMETHING_NEW happened"),
                         "SSS_SOMETHING_NEW")

    def test_detect_code_none_for_plain_text(self):
        self.assertIsNone(log_triage.detect_code("Failure", "could not save record 12"))

    def test_signature_replaces_numbers_and_hex(self):
        sig = log_triage.signature("t", "Record 12345 failed id deadbeef99", None)
        self.assertEqual(sig, "Record <n> failed id <hex>")

    def test_signature_truncates_long_text(self):
        sig = log_triage.signature("t", "word " * 100, None)
        self.assertTrue(len(sig) <= 140)
        self.assertTrue(sig.endswith("..."))

    def test_parse_when_handles_date_and_time_columns(self):
        when = log_triage.parse_when("12/1/2026", "9:10 am")
        self.assertEqual((when.month, when.day, when.hour, when.minute), (12, 1, 9, 10))
        self.assertIsNone(log_triage.parse_when("not a date", ""))

    def test_md_cell_escapes_pipes_and_newlines(self):
        self.assertEqual(log_triage.md_cell("a|b\nc"), "a\\|b c")


class CatalogDocumentationTests(unittest.TestCase):
    def test_every_catalog_code_is_documented_in_the_reference(self):
        path = os.path.join(ROOT, "references", "error-codes.md")
        with io.open(path, encoding="utf-8") as handle:
            text = handle.read()
        missing = [code for code in log_triage.CATALOG if code not in text]
        self.assertEqual(missing, [])

    def test_flagged_codes_exist_in_the_catalog(self):
        for code in log_triage.FLAGGED:
            self.assertIn(code, log_triage.CATALOG)

    def test_catalog_sources_are_known(self):
        for code, (source, meaning, fix) in log_triage.CATALOG.items():
            self.assertIn(source, ("oracle", "community", "javascript"), code)
            self.assertTrue(meaning and fix, code)
            self.assertNotIn(chr(0x2014), meaning + fix)


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, SCRIPT] + list(args),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              universal_newlines=True)

    def test_prints_markdown_report(self):
        proc = self.run_cli(fixture("execution_log_sample.csv"))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(proc.stdout.startswith("# Script log triage"))

    def test_writes_output_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "report.md")
            proc = self.run_cli(fixture("execution_log_sample.csv"), "--output", out)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(proc.stdout, "")
            with io.open(out, encoding="utf-8") as handle:
                self.assertIn("## Errors by type", handle.read())

    def test_show_columns(self):
        proc = self.run_cli(fixture("execution_log_sample.csv"), "--show-columns")
        self.assertEqual(proc.returncode, 0)
        self.assertIn("script     -> Script", proc.stdout)
        self.assertIn("deployment -> Deployment", proc.stdout)

    def test_col_flags_and_delimiter(self):
        proc = self.run_cli(fixture("execution_log_custom_columns.csv"), "--delimiter", ";",
                            "--col-type", "Log Level", "--col-script", "Script Name",
                            "--col-details", "Message", "--col-title", "Subject")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("| SSS_USAGE_LIMIT_EXCEEDED | 2 |", proc.stdout)

    def test_missing_file_exits_two(self):
        proc = self.run_cli(fixture("nope.csv"))
        self.assertEqual(proc.returncode, 2)
        self.assertIn("cannot read", proc.stderr)

    def test_bad_override_exits_two(self):
        proc = self.run_cli(fixture("execution_log_sample.csv"), "--col-details", "Nope")
        self.assertEqual(proc.returncode, 2)

    def test_no_errors_message(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "quiet.csv")
            with open(path, "w") as handle:
                handle.write("Type,Script,Details\nDebug,S,ok\n")
            proc = self.run_cli(path)
            self.assertEqual(proc.returncode, 0)
            self.assertIn("No error rows found", proc.stdout)


if __name__ == "__main__":
    unittest.main()
