import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import sdf_preflight as sp  # noqa: E402

FIX = os.path.join(ROOT, "fixtures")
SCRIPT = os.path.join(ROOT, "scripts", "sdf_preflight.py")


def codes(project, **kw):
    return [(f.level, f.code) for f in sp.preflight(project, **kw)]


class FixtureTests(unittest.TestCase):
    def test_good_project_is_clean(self):
        self.assertEqual(codes(os.path.join(FIX, "good_project")), [])

    def test_bad_project_reports_each_problem(self):
        got = set(codes(os.path.join(FIX, "bad_project")))
        expected = {
            ("ERROR", "BROAD_PATH"),
            ("ERROR", "PATH_CASE"),
            ("ERROR", "PATH_MISSING"),
            ("ERROR", "PATH_NO_TILDE"),
            ("ERROR", "SCRIPTFILE_MISSING"),
            ("ERROR", "DUP_SCRIPTID"),
            ("ERROR", "DEP_FILE_PATH"),
            ("WARN", "FEATURE_SERVERSIDESCRIPTING"),
            ("WARN", "FILE_ROOT"),
            ("INFO", "SCRIPTFILE_DEPENDENCY"),
        }
        self.assertTrue(expected.issubset(got), expected - got)

    def test_dependency_script_file_is_not_an_error(self):
        findings = sp.preflight(os.path.join(FIX, "bad_project"))
        dep = [f for f in findings if f.where.endswith("customscript_example_dep.xml")]
        self.assertEqual([f.level for f in dep], ["INFO"])

    def test_partial_project_warns_about_uncovered_files(self):
        got = codes(os.path.join(FIX, "partial_project"))
        self.assertIn(("WARN", "OBJECT_NOT_DEPLOYED"), got)
        self.assertIn(("WARN", "SCRIPTFILE_NOT_DEPLOYED"), got)
        self.assertFalse([c for c in got if c[0] == "ERROR"])

    def test_max_files_warns_on_large_wildcard(self):
        got = codes(os.path.join(FIX, "bad_project"), max_files=1)
        self.assertIn(("WARN", "BROAD_PATH"), got)


class TempProjectTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def write(self, rel, text):
        path = os.path.join(self.tmp, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def test_missing_manifest_and_deploy(self):
        got = codes(self.tmp)
        self.assertIn(("ERROR", "NO_MANIFEST"), got)
        self.assertIn(("ERROR", "NO_DEPLOY"), got)

    def test_not_a_directory(self):
        self.assertEqual(codes(os.path.join(self.tmp, "nope")), [("ERROR", "NO_PROJECT")])

    def test_invalid_xml_reported(self):
        self.write("manifest.xml", "<manifest")
        self.write("deploy.xml", "<deploy><files></deploy>")
        got = codes(self.tmp)
        self.assertIn(("ERROR", "MANIFEST_PARSE"), got)
        self.assertIn(("ERROR", "DEPLOY_PARSE"), got)

    def test_whole_project_root_is_error(self):
        self.write("manifest.xml", '<manifest projecttype="ACCOUNTCUSTOMIZATION"><dependencies/></manifest>')
        self.write("deploy.xml", "<deploy><files><path>~/*</path></files></deploy>")
        self.assertIn(("ERROR", "BROAD_PATH"), codes(self.tmp))

    def test_empty_deploy_warns(self):
        self.write("manifest.xml", '<manifest projecttype="SUITEAPP"><dependencies/></manifest>')
        self.write("deploy.xml", "<deploy/>")
        self.assertIn(("WARN", "EMPTY_DEPLOY"), codes(self.tmp))

    def test_wildcard_in_middle_is_flagged_not_expanded(self):
        self.write("manifest.xml", '<manifest projecttype="SUITEAPP"><dependencies/></manifest>')
        self.write("deploy.xml", "<deploy><files><path>~/FileCabinet/*/x.js</path></files></deploy>")
        self.assertIn(("WARN", "WILDCARD_FORM"), codes(self.tmp))

    def test_unknown_projecttype_warns(self):
        self.write("manifest.xml", '<manifest projecttype="OTHER"><dependencies/></manifest>')
        self.write("deploy.xml", "<deploy><files><path>~/FileCabinet/SuiteScripts/*</path></files></deploy>")
        self.assertIn(("WARN", "PROJECTTYPE"), codes(self.tmp))

    def test_size_over_limit_warns(self):
        self.write("manifest.xml", '<manifest projecttype="ACCOUNTCUSTOMIZATION"><dependencies/></manifest>')
        self.write("deploy.xml", "<deploy><files><path>~/FileCabinet/SuiteScripts/*</path></files></deploy>")
        big = os.path.join(self.tmp, "FileCabinet", "SuiteScripts", "big.bin")
        os.makedirs(os.path.dirname(big), exist_ok=True)
        with open(big, "wb") as fh:
            fh.truncate(51 * 1024 * 1024)
        self.assertIn(("WARN", "SIZE"), codes(self.tmp))

    def test_scriptfile_case_mismatch(self):
        self.write("manifest.xml", '<manifest projecttype="ACCOUNTCUSTOMIZATION"><dependencies><features><feature required="true">SERVERSIDESCRIPTING</feature></features></dependencies></manifest>')
        self.write("deploy.xml", "<deploy><files><path>~/FileCabinet/SuiteScripts/*</path></files><objects><path>~/Objects/*</path></objects></deploy>")
        self.write("FileCabinet/SuiteScripts/Lib/a.js", "x")
        self.write("Objects/customscript_example_r.xml",
                   '<restlet scriptid="customscript_example_r"><scriptfile>[/SuiteScripts/lib/a.js]</scriptfile></restlet>')
        self.assertIn(("ERROR", "SCRIPTFILE_CASE"), codes(self.tmp))


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, SCRIPT] + list(args), capture_output=True, text=True)

    def test_good_exit_zero(self):
        r = self.run_cli(os.path.join(FIX, "good_project"))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("no problems found", r.stdout)

    def test_bad_exit_one(self):
        r = self.run_cli(os.path.join(FIX, "bad_project"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("PATH_MISSING", r.stdout)

    def test_strict_fails_on_warnings(self):
        project = os.path.join(FIX, "partial_project")
        self.assertEqual(self.run_cli(project).returncode, 0)
        self.assertEqual(self.run_cli(project, "--strict").returncode, 1)

    def test_json_output_parses(self):
        r = self.run_cli(os.path.join(FIX, "bad_project"), "--json")
        data = json.loads(r.stdout)
        self.assertTrue(all({"level", "code", "message", "where"} <= set(d) for d in data))
        self.assertTrue(any(d["code"] == "SCRIPTFILE_MISSING" for d in data))


if __name__ == "__main__":
    unittest.main()
