import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import csv_preflight  # noqa: E402

FIXTURES = os.path.join(ROOT, "fixtures")
SCRIPT = os.path.join(ROOT, "scripts", "csv_preflight.py")


def fixture(name):
    return os.path.join(FIXTURES, name)


def codes(report, severity=None):
    return sorted(i.code for i in report.issues if severity in (None, i.severity))


class PreflightFixtureTests(unittest.TestCase):
    def run_fixture(self, csv_name, mapping_name):
        mapping = csv_preflight.load_mapping(fixture(mapping_name))
        return csv_preflight.preflight(fixture(csv_name), mapping)

    def test_clean_file_has_no_issues(self):
        report = self.run_fixture("orders_ok.csv", "mapping_salesorder.json")
        self.assertEqual(report.issues, [])
        self.assertEqual(report.rows, 4)
        self.assertEqual(report.records, 2)

    def test_bad_file_reports_each_problem_once(self):
        report = self.run_fixture("orders_bad.csv", "mapping_salesorder.json")
        self.assertEqual(
            codes(report, "error"),
            sorted(["BAD_DATE", "BAD_DATE", "BAD_NUMBER", "BAD_NUMBER", "SCI_NOTATION",
                    "BAD_BOOLEAN", "BELOW_MIN", "NON_CONSECUTIVE_GROUP", "EMPTY_KEY",
                    "BAD_INTEGER", "EMPTY_VALUE"]))
        self.assertEqual(codes(report, "warning"),
                         ["BODY_VALUE_CONFLICT", "MULTISELECT_SPACING"])

    def test_row_numbers_count_the_header_as_row_one(self):
        report = self.run_fixture("orders_bad.csv", "mapping_salesorder.json")
        empty_key = [i for i in report.issues if i.code == "EMPTY_KEY"][0]
        self.assertEqual(empty_key.row, 5)
        non_consecutive = [i for i in report.issues if i.code == "NON_CONSECUTIVE_GROUP"][0]
        self.assertIn("first row was 2", non_consecutive.message)

    def test_duplicate_external_id_without_grouping(self):
        report = self.run_fixture("customers_dupe.csv", "mapping_customer.json")
        self.assertEqual(codes(report), ["DUPLICATE_EXTERNAL_ID"])
        self.assertEqual(report.issues[0].row, 4)
        self.assertIn("row 2", report.issues[0].message)

    def test_second_date_format_in_list_is_accepted(self):
        report = self.run_fixture("customers_dupe.csv", "mapping_customer.json")
        self.assertNotIn("BAD_DATE", codes(report))

    def test_text_output_lists_sections(self):
        report = self.run_fixture("orders_bad.csv", "mapping_salesorder.json")
        text = csv_preflight.format_text(report, "orders_bad.csv", 20)
        self.assertIn("ERRORS (11)", text)
        self.assertIn("WARNINGS (2)", text)
        self.assertNotIn(chr(0x2014), text)

    def test_max_per_code_collapses_repeats(self):
        report = self.run_fixture("orders_bad.csv", "mapping_salesorder.json")
        text = csv_preflight.format_text(report, "orders_bad.csv", 1)
        self.assertIn("... and 1 more", text)


class PreflightInlineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def write(self, name, text, encoding="utf-8"):
        path = os.path.join(self.tmp.name, name)
        with open(path, "w", encoding=encoding, newline="") as handle:
            handle.write(text)
        return path

    def check(self, text, mapping_overrides, encoding="utf-8"):
        mapping = dict(csv_preflight.DEFAULTS)
        mapping.update({k: [] for k in csv_preflight.LIST_KEYS})
        mapping.update({k: {} for k in csv_preflight.DICT_KEYS})
        mapping.update(mapping_overrides)
        return csv_preflight.preflight(self.write("data.csv", text, encoding), mapping)

    def test_missing_required_column(self):
        report = self.check("A,B\n1,2\n", {"required_columns": ["A", "C"]})
        self.assertEqual(codes(report), ["MISSING_COLUMN"])
        self.assertEqual(report.issues[0].column, "C")

    def test_duplicate_header_warns(self):
        report = self.check("A,A\n1,2\n", {})
        self.assertEqual(codes(report), ["DUPLICATE_HEADER"])

    def test_data_without_header_warns_once(self):
        report = self.check("A,\n1,x\n2,y\n", {})
        self.assertEqual(codes(report), ["DATA_WITHOUT_HEADER"])

    def test_extra_cells_warn(self):
        report = self.check("A\n1,2\n", {})
        self.assertEqual(codes(report), ["RAGGED_ROW"])

    def test_blank_row_in_the_middle_warns_but_trailing_blank_does_not(self):
        report = self.check("A\n1\n\n2\n\n\n", {})
        self.assertEqual(codes(report), ["BLANK_ROW"])
        self.assertEqual(report.rows, 2)

    def test_comma_decimal_mark(self):
        # a comma decimal mark needs a different column delimiter, here a semicolon
        report = self.check('Q;R\n"1,5";x\n"2.5";y\n',
                            {"numeric_columns": {"Q": {}}, "decimal_mark": ",", "delimiter": ";"})
        self.assertEqual(codes(report), ["BAD_NUMBER"])
        self.assertEqual(report.issues[0].row, 3)

    def test_scientific_notation_in_numeric_and_text_columns(self):
        report = self.check("Q,UPC\n1E3,9.9E+11\n",
                            {"numeric_columns": {"Q": {}}, "text_columns": ["UPC"]})
        self.assertEqual(codes(report), ["SCI_NOTATION", "SCI_NOTATION"])

    def test_boolean_values_are_case_insensitive(self):
        report = self.check("B\ntrue\nYES\nt\nY\nFalse\nno\nF\nn\nmaybe\n",
                            {"boolean_columns": ["B"]})
        self.assertEqual(codes(report), ["BAD_BOOLEAN"])
        self.assertEqual(report.issues[0].row, 10)

    def test_first_row_columns_enforced_per_record(self):
        text = "ID,Customer,Item\nA,Cust,X\nA,,Y\nB,,Z\n"
        report = self.check(text, {"group_by": "ID", "first_row_columns": ["Customer"]})
        self.assertEqual(codes(report), ["EMPTY_FIRST_ROW_VALUE"])
        self.assertEqual(report.issues[0].row, 4)

    def test_too_many_lines_per_record(self):
        rows = "".join("A,%d\n" % i for i in range(4))
        report = self.check("ID,Qty\n" + rows, {"group_by": "ID", "max_lines_per_record": 3})
        self.assertEqual(codes(report), ["TOO_MANY_LINES"])

    def test_too_many_records(self):
        report = self.check("ID\n1\n2\n3\n", {"external_id_column": "ID", "max_records": 2})
        self.assertEqual(codes(report), ["TOO_MANY_RECORDS"])

    def test_file_too_large(self):
        report = self.check("A\n1\n", {"max_file_mb": 0})
        self.assertEqual(codes(report), ["FILE_TOO_LARGE"])

    def test_bom_is_stripped_from_first_header(self):
        report = self.check("A,B\n1,2\n", {"required_columns": ["A"]}, encoding="utf-8-sig")
        self.assertEqual(report.issues, [])

    def test_invalid_encoding_is_reported(self):
        path = self.write("latin.csv", "A\ncaf\xe9\n", encoding="latin-1")
        mapping = csv_preflight.load_mapping(fixture("mapping_customer.json"))
        mapping["required_columns"] = []
        mapping["non_empty_columns"] = []
        mapping["external_id_column"] = None
        mapping["date_columns"] = {}
        mapping["boolean_columns"] = []
        report = csv_preflight.preflight(path, mapping)
        self.assertEqual(codes(report), ["ENCODING"])

    def test_empty_file(self):
        report = self.check("", {})
        self.assertEqual(codes(report), ["EMPTY_FILE"])


class MappingTests(unittest.TestCase):
    def test_bad_json_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "m.json")
            with open(path, "w") as handle:
                handle.write("{not json")
            with self.assertRaises(csv_preflight.MappingError):
                csv_preflight.load_mapping(path)

    def test_wrong_shape_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "m.json")
            with open(path, "w") as handle:
                json.dump({"required_columns": "A"}, handle)
            with self.assertRaises(csv_preflight.MappingError):
                csv_preflight.load_mapping(path)

    def test_template_mapping_loads(self):
        template = os.path.join(ROOT, "templates", "mapping.example.json")
        mapping = csv_preflight.load_mapping(template)
        self.assertEqual(mapping["record_type"], "salesorder")


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, SCRIPT] + list(args),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              universal_newlines=True)

    def test_exit_zero_on_clean_file(self):
        proc = self.run_cli(fixture("orders_ok.csv"), fixture("mapping_salesorder.json"))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("No problems found", proc.stdout)

    def test_exit_one_on_errors(self):
        proc = self.run_cli(fixture("orders_bad.csv"), fixture("mapping_salesorder.json"))
        self.assertEqual(proc.returncode, 1)

    def test_strict_turns_warnings_into_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "dup.csv")
            with open(path, "w") as handle:
                handle.write("A,A\n1,2\n")
            mapping = os.path.join(tmp, "m.json")
            with open(mapping, "w") as handle:
                json.dump({}, handle)
            self.assertEqual(self.run_cli(path, mapping).returncode, 0)
            self.assertEqual(self.run_cli(path, mapping, "--strict").returncode, 1)

    def test_exit_two_on_missing_mapping(self):
        proc = self.run_cli(fixture("orders_ok.csv"), fixture("nope.json"))
        self.assertEqual(proc.returncode, 2)
        self.assertIn("cannot read mapping file", proc.stderr)

    def test_json_format(self):
        proc = self.run_cli(fixture("customers_dupe.csv"), fixture("mapping_customer.json"),
                            "--format", "json")
        data = json.loads(proc.stdout)
        self.assertEqual(data["errors"], 1)
        self.assertEqual(data["issues"][0]["code"], "DUPLICATE_EXTERNAL_ID")


if __name__ == "__main__":
    unittest.main()
