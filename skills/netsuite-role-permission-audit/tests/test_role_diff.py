import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRIPT = os.path.join(ROOT, "scripts", "role_diff.py")
FIXTURES = os.path.join(ROOT, "fixtures")
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import role_diff  # noqa: E402

ORDER = role_diff.DEFAULT_LEVELS


def fixture(name):
    return os.path.join(FIXTURES, name)


def run_main(argv):
    """Call main() in process and return (exit code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = role_diff.main(argv)
    return code, out.getvalue(), err.getvalue()


class TempCsv(object):
    """Context manager that writes bytes to a temp file and yields its path."""

    def __init__(self, data):
        self.data = data
        self.path = None

    def __enter__(self):
        handle, self.path = tempfile.mkstemp(suffix=".csv")
        with os.fdopen(handle, "wb") as fh:
            fh.write(self.data)
        return self.path

    def __exit__(self, *exc):
        os.remove(self.path)


class ReadPermissionsTests(unittest.TestCase):
    def read(self, path, **kwargs):
        params = dict(key_col="permission", level_col="level", order=ORDER)
        params.update(kwargs)
        return role_diff.read_permissions(path, **params)

    def test_reads_fixture(self):
        perms = self.read(fixture("role_old.csv"))
        self.assertEqual(perms["Invoice"]["level"], "View")
        self.assertEqual(len(perms), 7)

    def test_header_match_is_case_insensitive_and_level_is_normalized(self):
        with TempCsv(b"PERMISSION,LEVEL\nA,edit\nB,FULL\n") as path:
            perms = self.read(path)
        self.assertEqual(perms["A"]["level"], "Edit")
        self.assertEqual(perms["B"]["level"], "Full")

    def test_utf8_bom_is_ignored(self):
        with TempCsv(b"\xef\xbb\xbfpermission,level\nA,View\n") as path:
            perms = self.read(path)
        self.assertEqual(perms["A"]["level"], "View")

    def test_missing_column_names_the_columns_present(self):
        with TempCsv(b"perm,lvl\nA,View\n") as path:
            with self.assertRaises(role_diff.RoleDiffError) as ctx:
                self.read(path)
        self.assertIn("perm", str(ctx.exception))
        self.assertIn("not found", str(ctx.exception))

    def test_identical_duplicate_rows_are_accepted(self):
        with TempCsv(b"permission,level\nA,View\nA,View\n") as path:
            self.assertEqual(len(self.read(path)), 1)

    def test_conflicting_duplicate_rows_are_an_error(self):
        with TempCsv(b"permission,level\nA,View\nA,Full\n") as path:
            with self.assertRaises(role_diff.RoleDiffError):
                self.read(path)

    def test_unknown_level_is_an_error(self):
        with TempCsv(b"permission,level\nA,Sometimes\n") as path:
            with self.assertRaises(role_diff.RoleDiffError) as ctx:
                self.read(path)
        self.assertIn("unknown level", str(ctx.exception))

    def test_blank_key_rows_are_skipped(self):
        with TempCsv(b"permission,level\n,View\nA,View\n") as path:
            self.assertEqual(list(self.read(path)), ["A"])

    def test_numeric_levels_need_a_map(self):
        with TempCsv(b"permission,level\nA,4\n") as path:
            with self.assertRaises(role_diff.RoleDiffError):
                self.read(path)
            perms = self.read(path, level_map={"4": "Full"})
        self.assertEqual(perms["A"]["level"], "Full")

    def test_missing_file_is_an_error(self):
        with self.assertRaises(role_diff.RoleDiffError):
            self.read(os.path.join(FIXTURES, "does_not_exist.csv"))


class DiffTests(unittest.TestCase):
    def entry(self, level, restriction="", name=""):
        return {"level": level, "restriction": restriction, "name": name}

    def test_added_removed_changed_and_unchanged(self):
        old = {"A": self.entry("View"), "B": self.entry("Full"), "C": self.entry("Edit"),
               "D": self.entry("None")}
        new = {"A": self.entry("Full"), "C": self.entry("Edit"), "D": self.entry("None"),
               "E": self.entry("Create")}
        result = role_diff.diff_permissions(old, new, ORDER)
        self.assertEqual([i["key"] for i in result["added"]], ["E"])
        self.assertEqual([i["key"] for i in result["removed"]], ["B"])
        self.assertEqual([i["key"] for i in result["changed"]], ["A"])
        self.assertEqual(result["unchanged"], 2)
        self.assertEqual(result["increases"], 1)
        self.assertEqual(result["decreases"], 0)

    def test_direction_decrease(self):
        result = role_diff.diff_permissions(
            {"A": self.entry("Full")}, {"A": self.entry("View")}, ORDER)
        self.assertEqual(result["changed"][0]["direction"], "decrease")
        self.assertEqual(result["decreases"], 1)

    def test_restriction_only_change(self):
        result = role_diff.diff_permissions(
            {"A": self.entry("Edit", "1")}, {"A": self.entry("Edit", "2")}, ORDER)
        self.assertEqual(result["changed"][0]["direction"], "restriction")
        self.assertEqual(result["restriction_changes"], 1)
        self.assertEqual(result["increases"], 0)

    def test_identical_roles_have_no_differences(self):
        perms = {"A": self.entry("Edit")}
        result = role_diff.diff_permissions(perms, dict(perms), ORDER)
        self.assertFalse(role_diff.has_differences(result))
        self.assertEqual(result["unchanged"], 1)

    def test_list_at_level(self):
        perms = {"A": self.entry("Full"), "B": self.entry("View"), "C": self.entry("Full")}
        self.assertEqual(role_diff.list_at_level(perms, "full"), ["A", "C"])

    def test_parse_level_map(self):
        self.assertEqual(role_diff.parse_level_map("0=None, 4=Full"), {"0": "None", "4": "Full"})
        self.assertEqual(role_diff.parse_level_map(None), {})
        with self.assertRaises(role_diff.RoleDiffError):
            role_diff.parse_level_map("oops")


class MainTests(unittest.TestCase):
    def test_default_fixtures_text_report(self):
        code, out, err = run_main([fixture("role_old.csv"), fixture("role_new.csv")])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("+ Perform Search: Full", out)
        self.assertIn("- Vendor Bill: Full", out)
        self.assertIn("~ Invoice: View -> Full [increase]", out)
        self.assertIn("~ Sales Order: Edit -> View [decrease]", out)
        self.assertIn("1 added, 1 removed, 2 changed (1 increases, 1 decreases), 4 unchanged", out)

    def test_fail_on_diff_exit_code(self):
        code, _, _ = run_main([fixture("role_old.csv"), fixture("role_new.csv"), "--fail-on-diff"])
        self.assertEqual(code, 1)
        code, _, _ = run_main([fixture("role_old.csv"), fixture("role_old.csv"), "--fail-on-diff"])
        self.assertEqual(code, 0)

    def test_suiteql_preset_with_numeric_levels_and_restriction(self):
        code, out, _ = run_main(
            [fixture("suiteql_old.csv"), fixture("suiteql_new.csv"), "--preset", "suiteql"])
        self.assertEqual(code, 0)
        self.assertIn("+ EXAMPLE_PERM_C (Example Permission C): Full", out)
        self.assertIn("~ EXAMPLE_PERM_A (Example Permission A): View -> Edit [increase]", out)
        self.assertIn("restriction '10' -> '20'", out)

    def test_custom_columns_delimiter_and_bom_fixture(self):
        code, out, err = run_main([
            fixture("custom_old.csv"), fixture("custom_new.csv"),
            "--key-column", "Permission Name", "--level-column", "Access Level",
            "--delimiter", ";"])
        self.assertEqual((code, err), (0, ""))
        self.assertIn("~ Customers: Edit -> Full [increase]", out)
        self.assertIn("1 changed", out)

    def test_custom_level_order(self):
        with TempCsv(b"permission,level\nA,Low\n") as old, TempCsv(b"permission,level\nA,High\n") as new:
            code, out, _ = run_main([old, new, "--levels", "Low,Mid,High"])
        self.assertEqual(code, 0)
        self.assertIn("~ A: Low -> High [increase]", out)

    def test_json_output(self):
        code, out, _ = run_main(
            [fixture("role_old.csv"), fixture("role_new.csv"), "--format", "json", "--list-level", "Full"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual([i["key"] for i in data["added"]], ["Perform Search"])
        self.assertEqual(data["new_role_at_level"]["permissions"], ["Invoice", "Perform Search"])
        self.assertEqual(data["increases"], 1)

    def test_list_level_in_text(self):
        _, out, _ = run_main(
            [fixture("role_old.csv"), fixture("role_new.csv"), "--list-level", "Full"])
        self.assertIn("Permissions at Full in the new role (2)", out)

    def test_bad_input_returns_2_and_writes_to_stderr(self):
        code, out, err = run_main([fixture("role_old.csv"), fixture("nope.csv")])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("error:", err)

    def test_wrong_column_returns_2(self):
        code, _, err = run_main(
            [fixture("role_old.csv"), fixture("role_new.csv"), "--key-column", "missing"])
        self.assertEqual(code, 2)
        self.assertIn("missing", err)


class CommandLineTests(unittest.TestCase):
    def test_script_runs_as_a_program(self):
        proc = subprocess.run(
            [sys.executable, SCRIPT, fixture("role_old.csv"), fixture("role_new.csv"), "--fail-on-diff"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
        self.assertEqual(proc.returncode, 1)
        self.assertIn("Summary:", proc.stdout)


if __name__ == "__main__":
    unittest.main()
