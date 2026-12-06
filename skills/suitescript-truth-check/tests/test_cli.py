"""Command line behaviour, exit codes and awkward input (empty, CRLF, bad bytes, paths)."""

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

from helpers import FIXTURES, SCRIPTS, Project, check_source, findings, header, run_cli, ss_check

GOOD = header("Suitelet") + "define(['N/log'], function (log) {\n    function onRequest() { log.debug({ title: 'x' }); }\n    return { onRequest: onRequest };\n});\n"
UNVERIFIED = header("Suitelet") + "define(['N/llm'], function (llm) {\n    function onRequest() { llm.generateText({}); }\n    return { onRequest: onRequest };\n});\n"
BAD = header("Suitelet") + "define(['N/record'], function (record) {\n    function onRequest() { record.loadRecord({}); }\n    return { onRequest: onRequest };\n});\n"


class ExitCodes(unittest.TestCase):
    def run_one(self, source, extra=()):
        with Project() as p:
            path = p.write("a.js", source)
            return run_cli([path] + list(extra))

    def test_exit_0_when_everything_is_valid(self):
        code, out, err = self.run_one(GOOD)
        self.assertEqual((code, err), (0, ""))
        self.assertIn("# SuiteScript Truth Check", out)

    def test_exit_1_when_unverified_only(self):
        self.assertEqual(self.run_one(UNVERIFIED)[0], 1)

    def test_exit_2_when_any_invalid(self):
        self.assertEqual(self.run_one(BAD)[0], 2)

    def test_exit_3_for_missing_path(self):
        code, out, err = run_cli([Path("definitely") / "not" / "here.js"])
        self.assertEqual((code, out), (3, ""))
        self.assertTrue(err.startswith("error: path not found"))
        self.assertEqual(err.count("\n"), 1)
        self.assertNotIn("Traceback", err)

    def test_exit_3_for_folder_without_scripts(self):
        with Project() as p:
            p.write("readme.txt", "nothing here")
            code, _, err = run_cli([p.root])
            self.assertEqual(code, 3)
            self.assertIn("no .js files", err)

    def test_exit_3_for_bad_arguments_instead_of_argparse_2(self):
        for args in ([], ["a.js", "--format", "pdf"], ["a.js", "--nope"]):
            code, _, err = run_cli(args)
            self.assertEqual(code, 3, args)
            self.assertTrue(err.startswith("error:"), args)

    def test_exit_3_for_missing_or_broken_catalog_and_rules(self):
        with Project() as p:
            js = p.write("a.js", GOOD)
            broken = p.write("broken.json", "{ not json")
            listy = p.write("list.json", "[1, 2]")
            partial = p.write("partial.json", json.dumps({"release": "r", "checked_date": "d", "objects": {},
                                                           "modules": {"N/x": {"side": "up", "complete": True}}}))
            for flag, value in (("--catalog", p.root / "none.json"), ("--catalog", broken),
                                ("--catalog", listy), ("--catalog", partial),
                                ("--rules", p.root / "none.json"), ("--rules", broken)):
                code, out, err = run_cli([js, flag, value])
                self.assertEqual(code, 3, (flag, value))
                self.assertEqual(err.count("\n"), 1)
                self.assertNotIn("Traceback", err)

    def test_exit_3_when_out_is_a_file(self):
        with Project() as p:
            js = p.write("a.js", GOOD)
            code, _, err = run_cli([js, "--out", js])
            self.assertEqual(code, 3)
            self.assertIn("--out is not a directory", err)

    def test_help_and_version(self):
        code, out, _ = run_cli(["--help"])
        self.assertEqual(code, 0)
        for word in ("PATH", "--catalog", "--rules", "--out", "--format", "Exit codes"):
            self.assertIn(word, out)
        code, out, _ = run_cli(["--version"])
        self.assertEqual(code, 0)
        self.assertIn(ss_check.TOOL_VERSION, out)


class Output(unittest.TestCase):
    def test_out_directory_gets_exactly_the_two_reports(self):
        with Project() as p:
            p.write("scripts/a.js", BAD)
            before = sorted(x.name for x in (p.root / "scripts").iterdir())
            out_dir = p.root / "report" / "nested"
            code, out, err = run_cli([p.root / "scripts", "--out", out_dir])
            self.assertEqual((code, err), (2, ""))
            self.assertEqual(sorted(x.name for x in out_dir.iterdir()), ["TRUTH-CHECK.md", "findings.json"])
            self.assertEqual(sorted(x.name for x in (p.root / "scripts").iterdir()), before)
            data = json.loads((out_dir / "findings.json").read_text(encoding="utf-8"))
            self.assertEqual(data["summary"]["invalid"], 1)
            self.assertEqual(data["catalog"]["release"], ss_check.load_json(SCRIPTS / "catalog.json", "c")["release"])
            md = (out_dir / "TRUTH-CHECK.md").read_text(encoding="utf-8")
            self.assertIn("record.loadRecord", md)
            self.assertIn("1 invalid", out)
            self.assertIn("0 file(s) skipped, 0 of them not checked", out)

    def test_format_selects_the_files_written(self):
        with Project() as p:
            js = p.write("a.js", GOOD)
            run_cli([js, "--out", p.root / "o1", "--format", "json"])
            run_cli([js, "--out", p.root / "o2", "--format", "md"])
            self.assertEqual([x.name for x in (p.root / "o1").iterdir()], ["findings.json"])
            self.assertEqual([x.name for x in (p.root / "o2").iterdir()], ["TRUTH-CHECK.md"])

    def test_without_out_nothing_is_written_and_json_goes_to_stdout(self):
        with Project() as p:
            js = p.write("a.js", BAD)
            code, out, _ = run_cli([js, "--format", "json"])
            self.assertEqual(code, 2)
            data = json.loads(out)
            self.assertEqual(set(data), {"tool", "tool_version", "catalog", "scanned_path", "sdf_project",
                                         "summary", "files", "skipped", "limits"})
            item = data["files"][0]["findings"][0]
            self.assertEqual(set(item), {"file", "rule", "status", "severity", "kind", "name", "line",
                                         "lines", "message", "suggestion", "advice"})
            self.assertEqual([x.name for x in p.root.iterdir()], ["a.js"])

    def test_report_directory_inside_the_scanned_tree_is_not_scanned(self):
        with Project() as p:
            p.write("a.js", GOOD)
            p.write("out/old.js", BAD)
            code, _, _ = run_cli([p.root, "--out", p.root / "out"])
            self.assertEqual(code, 0)

    def test_real_process_runs_without_traceback(self):
        script = str(SCRIPTS / "ss_check.py")
        good = subprocess.run([sys.executable, "-B", script, str(FIXTURES / "valid")],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(good.returncode, 0)
        bad = subprocess.run([sys.executable, "-B", script, str(FIXTURES / "agent_written"), "--format", "json"],
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(bad.returncode, 2)
        self.assertEqual(json.loads(bad.stdout.decode("utf-8"))["summary"]["invalid"], 11)
        missing = subprocess.run([sys.executable, "-B", script, str(FIXTURES / "nope")],
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(missing.returncode, 3)
        self.assertNotIn(b"Traceback", missing.stderr)


class AwkwardInput(unittest.TestCase):
    def test_empty_file_alone_is_an_input_error_not_a_clean_result(self):
        for source in ("", "\n\n   // nothing\n", b"\x00\xff\xfe"):
            with self.assertRaises(ss_check.InputError):
                check_source(source)
        with Project() as p:
            code, out, err = run_cli([p.write("empty.js", "")])
            self.assertEqual((code, out), (3, ""))
            self.assertIn("nothing to check", err)
            self.assertNotIn("Traceback", err)

    def test_empty_file_next_to_a_real_script_is_skipped(self):
        with Project() as p:
            p.write("empty.js", "")
            p.write("ok.js", GOOD)
            result = p.check()
            self.assertEqual([f["path"] for f in result["files"]], ["ok.js"])
            self.assertEqual([x["path"] for x in result["skipped"]], ["empty.js"])
            self.assertFalse(result["skipped"][0]["unchecked"])
            self.assertEqual(result["summary"]["unchecked_files"], 0)
            self.assertEqual(result["summary"]["exit_code"], 0)

    def test_crlf_input_gives_the_same_lines_as_lf(self):
        lf = (FIXTURES / "agent_written" / "src" / "FileCabinet" / "SuiteScripts" / "ue_set_memo.js").read_text(encoding="utf-8")
        lf = lf.replace("\r\n", "\n")
        a = [(f["rule"], f["name"], f["lines"]) for f in findings(check_source(lf))]
        b = [(f["rule"], f["name"], f["lines"]) for f in findings(check_source(lf.replace("\n", "\r\n")))]
        c = [(f["rule"], f["name"], f["lines"]) for f in findings(check_source(lf.replace("\n", "\r")))]
        self.assertEqual(a, b)
        self.assertEqual(a, c)
        self.assertTrue(a)

    def test_non_utf8_bytes_do_not_crash_or_shift_lines(self):
        source = (header("Suitelet").encode("ascii")
                  + b"// caf\xe9 \xff\xfe comment\n"
                  + b"define(['N/record'], function (record) {\n"
                  + b"    var label = 'na\xefve \x80';\n"
                  + b"    function onRequest() { record.loadRecord({}); }\n"
                  + b"    return { onRequest: onRequest };\n});\n")
        hits = findings(check_source(source), rule="ST002")
        self.assertEqual([(h["name"], h["line"]) for h in hits], [("record.loadRecord", 8)])

    def test_utf8_bom_is_handled(self):
        result = check_source(b"\xef\xbb\xbf" + BAD.encode("utf-8"))
        self.assertEqual([h["line"] for h in findings(result, rule="ST002")], [6])
        self.assertEqual(result["files"][0]["script_type"], "Suitelet")

    def test_unterminated_constructs_do_not_crash(self):
        for tail in ("var s = 'never closed\n", "/* never closed", "var t = `never ${closed", "define(['N/record'], function (record) {",
                     "var r = /unclosed[/;\n", "}}}} ))) ]]]"):
            result = check_source(BAD + tail)
            self.assertIn("summary", result)

    def test_oversized_file_is_skipped(self):
        with Project() as p:
            p.write("big.js", BAD + "// " + "x" * 2100000 + "\n")
            p.write("ok.js", GOOD)
            result = p.check()
            self.assertEqual([f["path"] for f in result["files"]], ["ok.js"])
            self.assertIn("larger than", result["skipped"][0]["reason"])

    def test_internal_error_in_one_file_does_not_stop_the_run(self):
        original = ss_check.FileAnalysis.check_members

        def boom(self):
            if self.rel == "bad.js":
                raise RuntimeError("simulated")
            return original(self)

        ss_check.FileAnalysis.check_members = boom
        try:
            with Project() as p:
                p.write("bad.js", BAD)
                p.write("ok.js", GOOD)
                result = p.check()
        finally:
            ss_check.FileAnalysis.check_members = original
        self.assertEqual([f["path"] for f in result["files"]], ["ok.js"])
        self.assertIn("could not analyse", result["skipped"][0]["reason"])
        # A file that should have been checked and was not must never give exit code 0.
        self.assertTrue(result["skipped"][0]["unchecked"])
        self.assertEqual(result["summary"]["unchecked_files"], 1)
        self.assertEqual(result["summary"]["invalid"], 0)
        self.assertEqual(result["summary"]["exit_code"], 1)
        self.assertIn("**not checked**", ss_check.render_markdown(result))

    def test_minified_file_is_skipped(self):
        with Project() as p:
            p.write("min.js", BAD.replace("\n", " ") + "var a=1;" * 800 + "\n")
            p.write("ok.js", GOOD)
            result = p.check()
            self.assertEqual([f["path"] for f in result["files"]], ["ok.js"])
            self.assertIn("minified", result["skipped"][0]["reason"])

    def test_node_modules_and_hidden_folders_are_ignored(self):
        with Project() as p:
            p.write("a.js", GOOD)
            p.write("node_modules/pkg/index.js", BAD)
            p.write(".cache/x.js", BAD)
            self.assertEqual([f["path"] for f in p.check()["files"]], ["a.js"])

    def test_report_paths_use_forward_slashes(self):
        with Project() as p:
            p.write("deep/er/a.js", BAD)
            result = p.check()
            self.assertEqual(result["files"][0]["path"], "deep/er/a.js")
            self.assertNotIn("\\", result["scanned_path"])

    def test_windows_style_dependency_tail(self):
        self.assertEqual(ss_check.FileAnalysis.tail("lib\\Util.js"), "Util")
        self.assertEqual(ss_check.FileAnalysis.tail("N/ui/serverWidget"), "serverWidget")

    @unittest.skipUnless(os.name == "nt", "backslash path separators exist only on Windows")
    def test_windows_backslash_and_mixed_separator_paths(self):
        with Project() as p:
            p.write("src/FileCabinet/SuiteScripts/a.js", BAD)
            p.write("src/Objects/customscript_a.xml",
                    '<suitelet scriptid="customscript_a"><scriptfile>[/SuiteScripts/A.js]</scriptfile></suitelet>\n')
            backslashed = str(p.root).replace("/", "\\") + "\\"
            mixed = str(p.root).replace("\\", "/") + "/src\\FileCabinet"
            code, out, err = run_cli([backslashed, "--format", "json"])
            self.assertEqual((code, err), (2, ""))
            data = json.loads(out)
            self.assertEqual(sorted(f["path"] for f in data["files"]),
                             ["src/FileCabinet/SuiteScripts/a.js", "src/Objects/customscript_a.xml"])
            self.assertEqual(run_cli([mixed])[0], 2)

    def test_single_file_inside_a_project_can_be_checked_alone(self):
        target = FIXTURES / "agent_written" / "src" / "FileCabinet" / "SuiteScripts" / "ue_set_memo.js"
        code, out, _ = run_cli([target, "--format", "json"])
        data = json.loads(out)
        self.assertEqual(code, 2)
        self.assertIsNone(data["sdf_project"])
        self.assertEqual(len(data["files"]), 1)


class ReviewFixes(unittest.TestCase):
    def test_utf16_file_is_reported_as_not_utf8_and_not_as_missing_define(self):
        with Project() as p:
            js = p.write("wide.js", GOOD.encode("utf-16"))
            code, out, err = run_cli([js])
            self.assertEqual((code, out), (3, ""))
            self.assertIn("not UTF-8 text (looks like UTF-16)", err)
            self.assertNotIn("no define()", err)
            p.write("ok.js", GOOD)
            p.write("wide_no_bom.js", GOOD.encode("utf-16-le"))
            result = p.check()
            self.assertEqual([f["path"] for f in result["files"]], ["ok.js"])
            self.assertEqual(sorted(x["path"] for x in result["skipped"]), ["wide.js", "wide_no_bom.js"])
            self.assertTrue(all(x["unchecked"] for x in result["skipped"]))
            self.assertTrue(all("UTF-16" in x["reason"] for x in result["skipped"]))
            self.assertEqual(result["summary"]["exit_code"], 1)

    def test_skipped_count_is_in_the_one_line_summary(self):
        with Project() as p:
            p.write("ok.js", GOOD)
            p.write("old.js", "function go() { nlapiLogExecution('DEBUG', 'a', 'b'); }\n")
            code, out, _ = run_cli([p.root, "--out", p.root / "report"])
            self.assertEqual(code, 0)
            self.assertIn("1 file(s) skipped, 0 of them not checked", out)

    def test_format_both_without_out_prints_markdown_only(self):
        with Project() as p:
            js = p.write("a.js", GOOD)
            _, out, _ = run_cli([js, "--format", "both"])
            self.assertTrue(out.startswith("# SuiteScript Truth Check"))
            self.assertNotIn('"tool_version"', out)

    def test_wrong_inner_types_in_catalog_and_rules_name_the_key(self):
        cat = json.loads((SCRIPTS / "catalog.json").read_text(encoding="utf-8"))
        rul = json.loads((SCRIPTS / "rules.json").read_text(encoding="utf-8"))

        def changed(data, edit):
            copy = json.loads(json.dumps(data))
            edit(copy)
            return json.dumps(copy)

        cases = [
            ("--catalog", changed(cat, lambda c: c["modules"]["N/record"].update(methods=[1, 2])),
             "catalog module N/record: 'methods'"),
            ("--catalog", changed(cat, lambda c: c["modules"]["N/record"].update(returns={"load": 5})),
             "catalog module N/record: 'returns'"),
            ("--catalog", changed(cat, lambda c: c["modules"]["N/record"]["enums"]["Type"].update(values="A")),
             "catalog enum N/record.Type: 'values'"),
            ("--catalog", changed(cat, lambda c: c["objects"]["record.Record"].update(properties=[None])),
             "catalog object record.Record: 'properties'"),
            ("--rules", changed(rul, lambda r: r.update(annotation_tags=None)), "rules 'annotation_tags'"),
            ("--rules", changed(rul, lambda r: r["script_types"]["Suitelet"].update(entry_points="onRequest")),
             "rules script type Suitelet: 'entry_points'"),
            ("--rules", changed(rul, lambda r: r.update(nlapi_map={"nlapiX": 1})), "rules 'nlapi_map'"),
            ("--rules", changed(rul, lambda r: r["legacy_object_methods"].update({"record.Record": []})),
             "rules 'legacy_object_methods': record.Record"),
            ("--rules", changed(rul, lambda r: r["limits"].update(max_file_bytes="big")),
             "rules 'max_file_bytes'"),
        ]
        with Project() as p:
            js = p.write("a.js", BAD)
            for flag, text, expect in cases:
                code, out, err = run_cli([js, flag, p.write("edited.json", text)])
                self.assertEqual((code, out), (3, ""), expect)
                self.assertIn(expect, err)
                self.assertNotIn("nothing to check", err)
                self.assertEqual(err.count("\n"), 1)

    def test_scope_lookup_is_indexed_and_matches_a_full_scan(self):
        body = "".join("    function f%d(a) { var r = record.load({ type: 'customer', id: a }); "
                       "return [a].map(function (x) { return r.getValue({ fieldId: 'memo' }) + x; }); }\n" % i
                       for i in range(400))
        src = (header("ScheduledScript") + "define(['N/record'], function (record) {\n" + body
               + "    return { execute: f1 };\n});\n")

        class CountingList(list):
            walks = 0

            def __iter__(self):
                CountingList.walks += 1
                return super().__iter__()

        analysis = ss_check.FileAnalysis("a.js", SCRIPTS / "a.js", src, ss_check.load_json(
            SCRIPTS / "catalog.json", "catalog"), ss_check.load_json(SCRIPTS / "rules.json", "rules"))
        analysis.detect()
        plain = list(analysis.scopes)
        self.assertGreater(len(plain), 800)
        analysis.scopes = CountingList(plain)
        analysis._scope_index = None
        positions = range(0, len(src), 53)
        got = [[sc.id for sc in analysis.scopes_at(pos)] for pos in positions]
        # One walk over the scope list builds the index. Lookups after that must not scan it again,
        # or run time grows with functions times matches.
        self.assertLessEqual(CountingList.walks, 1)
        want = [[sc.id for sc in sorted((sc for sc in plain if sc.head <= pos < sc.end),
                                        key=lambda sc: sc.end - sc.head)] for pos in positions]
        self.assertEqual(got, want)
        self.assertEqual(check_source(src)["summary"]["exit_code"], 0)

if __name__ == "__main__":
    unittest.main()
