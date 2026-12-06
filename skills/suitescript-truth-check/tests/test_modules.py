"""ST001 unknown modules, ST004 module side, ST009 define shape, ST013 custom modules."""

import unittest

from helpers import Project, check_source, findings, header, inventory


def script(deps, params, body="", script_type="UserEventScript", api="2.1", ret="{ beforeLoad: go }"):
    return (header(script_type, api)
            + "define([%s], function (%s) {\n" % (", ".join("'%s'" % d for d in deps), ", ".join(params))
            + "    function go(context) {\n%s\n    }\n" % body
            + "    return %s;\n});\n" % ret)


class UnknownModules(unittest.TestCase):
    def test_close_match_is_invalid_with_suggestion(self):
        result = check_source(script(["N/records"], ["record"]))
        hits = findings(result, rule="ST001")
        self.assertEqual(len(hits), 1)
        self.assertEqual((hits[0]["status"], hits[0]["suggestion"], hits[0]["line"]), ("invalid", "N/record", 5))

    def test_wrong_case_is_invalid_with_suggestion(self):
        hits = findings(check_source(script(["N/Record", "N/ui/serverwidget"], ["a", "b"])), rule="ST001")
        self.assertEqual(sorted(h["suggestion"] for h in hits), ["N/record", "N/ui/serverWidget"])
        self.assertTrue(all(h["status"] == "invalid" for h in hits))

    def test_no_close_match_is_unverified(self):
        hits = findings(check_source(script(["N/quantumLedger"], ["q"])), rule="ST001")
        self.assertEqual(len(hits), 1)
        self.assertEqual((hits[0]["status"], hits[0]["suggestion"]), ("unverified", None))

    def test_unlisted_family_is_unverified(self):
        hits = findings(check_source(script(["N/commerce/recordView"], ["rv"])), rule="ST001")
        self.assertEqual([h["status"] for h in hits], ["unverified"])

    def test_known_module_is_valid(self):
        result = check_source(script(["N/record", "N/datasetLink"], ["record", "link"]))
        self.assertEqual(findings(result, rule="ST001"), [])
        self.assertEqual(sorted(i["name"] for i in inventory(result, "module")), ["N/datasetLink", "N/record"])

    def test_members_of_unknown_module_are_not_judged(self):
        result = check_source(script(["N/records"], ["record"], "        record.anything();"))
        self.assertEqual(findings(result, rule="ST002"), [])

    def test_deprecated_module_is_a_warning(self):
        hits = findings(check_source(script(["N/sso"], ["sso"])), rule="ST001")
        self.assertEqual([(h["status"], h["severity"]) for h in hits], [("unverified", "warning")])


class ModuleSide(unittest.TestCase):
    def test_client_only_module_in_user_event(self):
        hits = findings(check_source(script(["N/currentRecord"], ["currentRecord"])), rule="ST004")
        self.assertEqual(len(hits), 1)
        self.assertEqual((hits[0]["status"], hits[0]["name"]), ("invalid", "N/currentRecord"))

    def test_client_only_dialog_in_suitelet(self):
        src = script(["N/ui/dialog"], ["dialog"], script_type="Suitelet", ret="{ onRequest: go }")
        self.assertEqual(len(findings(check_source(src), rule="ST004", status="invalid")), 1)

    def test_server_only_module_in_client_script(self):
        src = script(["N/file", "N/task"], ["file", "task"], script_type="ClientScript", ret="{ pageInit: go }")
        hits = findings(check_source(src), rule="ST004")
        self.assertEqual(sorted(h["name"] for h in hits), ["N/file", "N/task"])
        self.assertTrue(all(h["status"] == "invalid" for h in hits))

    def test_side_verify_produces_nothing(self):
        for stype, ret in (("ClientScript", "{ pageInit: go }"), ("UserEventScript", "{ beforeLoad: go }")):
            src = script(["N/error", "N/ui/message"], ["error", "message"], script_type=stype, ret=ret)
            result = check_source(src)
            self.assertEqual(findings(result, rule="ST004"), [], stype)
            self.assertEqual(result["summary"]["exit_code"], 0, stype)

    def test_both_sides_module_is_fine_everywhere(self):
        src = script(["N/record", "N/search"], ["record", "search"], script_type="ClientScript",
                     ret="{ pageInit: go }")
        self.assertEqual(findings(check_source(src), rule="ST004"), [])

    def test_custom_module_without_script_type_is_not_side_checked(self):
        src = header(None) + "define(['N/currentRecord', 'N/file'], function (cr, file) { return { a: 1 }; });\n"
        self.assertEqual(findings(check_source(src), rule="ST004"), [])


class DefineShape(unittest.TestCase):
    def test_more_parameters_than_dependencies_is_invalid(self):
        hits = findings(check_source(script(["N/record"], ["record", "search"])), rule="ST009")
        self.assertEqual(len(hits), 1)
        self.assertEqual((hits[0]["status"], hits[0]["name"]), ("invalid", "1 dependencies, 2 parameters"))
        self.assertIn("search", hits[0]["message"])

    def test_fewer_parameters_is_reported_as_warning(self):
        hits = findings(check_source(script(["N/record", "N/log"], ["record"])), rule="ST009")
        self.assertEqual(len(hits), 1)
        self.assertEqual((hits[0]["status"], hits[0]["severity"]), ("unverified", "warning"))
        self.assertIn("N/log", hits[0]["message"])

    def test_fewer_parameters_with_use_of_unbound_name_is_invalid(self):
        src = script(["N/record", "N/search"], ["record"], "        search.create({ type: 'customer' });")
        hits = findings(check_source(src), rule="ST009")
        self.assertEqual([h["status"] for h in hits], ["invalid"])
        self.assertIn("'search'", hits[0]["message"])

    def test_unbound_log_and_util_are_global_objects_so_only_a_warning(self):
        for path, call in (("N/log", "log.debug('a', 'b');"), ("N/util", "util.isArray([]);")):
            src = script(["N/record", path], ["record"], "        " + call)
            result = check_source(src)
            hits = findings(result, rule="ST009")
            self.assertEqual([(h["status"], h["severity"]) for h in hits], [("unverified", "warning")], path)
            self.assertIn("global object", hits[0]["message"])
            self.assertIn("add the missing parameter", hits[0]["advice"])
            self.assertEqual(result["summary"]["invalid"], 0)

    def test_unbound_global_does_not_hide_an_unbound_module_that_is_used(self):
        src = script(["N/record", "N/log", "N/search"], ["record"],
                     "        log.debug('a', 'b');\n        search.create({ type: 'customer' });")
        hits = findings(check_source(src), rule="ST009")
        self.assertEqual([h["status"] for h in hits], ["invalid"])
        self.assertIn("'search'", hits[0]["message"])
        self.assertNotIn("'log'", hits[0]["message"])

    def test_equal_counts_are_clean(self):
        self.assertEqual(findings(check_source(script(["N/record", "N/log"], ["record", "log"])), rule="ST009"), [])

    def test_order_mismatch_is_invalid_and_members_are_skipped(self):
        src = script(["N/record", "N/log", "N/search"], ["record", "search", "log"],
                     "        search.create({ type: 'customer' });\n        log.debug({ title: 'x' });")
        result = check_source(src)
        hits = findings(result, rule="ST009")
        self.assertEqual(sorted(h["name"] for h in hits), ["parameter log", "parameter search"])
        self.assertTrue(all(h["status"] == "invalid" for h in hits))
        self.assertEqual(findings(result, rule="ST002"), [])

    def test_arrow_callback_and_single_parameter(self):
        src = header("Suitelet") + "define(['N/log'], log => {\n  const onRequest = () => log.debug({ title: 'x' });\n  return { onRequest };\n});\n"
        result = check_source(src)
        self.assertEqual(result["summary"]["exit_code"], 0)
        self.assertEqual([i["name"] for i in inventory(result, "member")], ["log.debug"])

    def test_inline_require_binds_an_alias(self):
        src = (header("Suitelet") + "define(function (require) {\n"
               "    var record = require('N/record');\n"
               "    function onRequest() { record.loadRecord({}); }\n"
               "    return { onRequest: onRequest };\n});\n")
        hits = findings(check_source(src), rule="ST002")
        self.assertEqual([(h["name"], h["line"]) for h in hits], [("record.loadRecord", 7)])


class CustomModules(unittest.TestCase):
    def build(self, dep):
        project = Project()
        project.write("FileCabinet/SuiteScripts/app/main.js", script([dep], ["helper"]))
        project.write("FileCabinet/SuiteScripts/app/lib/helper.js",
                      header(None) + "define([], function () { return { run: function () {} }; });\n")
        return project

    def test_existing_relative_module_is_valid(self):
        with self.build("./lib/helper") as project:
            self.assertEqual(findings(project.check(), rule="ST013"), [])
        with self.build("./lib/helper.js") as project:
            self.assertEqual(findings(project.check(), rule="ST013"), [])

    def test_missing_relative_module_is_invalid(self):
        with self.build("./lib/nothere") as project:
            hits = findings(project.check(), rule="ST013")
            self.assertEqual([(h["status"], h["name"]) for h in hits], [("invalid", "./lib/nothere")])

    def test_case_only_difference_is_invalid_with_actual_path(self):
        with self.build("./Lib/Helper") as project:
            hits = findings(project.check(), rule="ST013")
            self.assertEqual(len(hits), 1)
            self.assertEqual((hits[0]["status"], hits[0]["suggestion"]), ("invalid", "lib/helper.js"))
            self.assertIn("letter case", hits[0]["message"])

    def test_parent_relative_path(self):
        with Project() as project:
            project.write("a/b/main.js", script(["../shared/util"], ["util"]))
            project.write("a/shared/util.js", "define([], function () { return {}; });\n")
            self.assertEqual(findings(project.check(), rule="ST013"), [])

    def test_absolute_path_resolves_under_file_cabinet(self):
        with Project() as project:
            project.write("FileCabinet/SuiteScripts/main.js", script(["/SuiteScripts/Lib/util"], ["util"]))
            project.write("FileCabinet/SuiteScripts/lib/util.js", "define([], function () { return {}; });\n")
            hits = findings(project.check(), rule="ST013")
            self.assertEqual([(h["status"], h["suggestion"]) for h in hits],
                             [("invalid", "/SuiteScripts/lib/util.js")])
            self.assertIn("under FileCabinet", hits[0]["message"])
            self.assertNotIn("relative to the script", hits[0]["message"])

    def test_bare_names_are_not_judged(self):
        result = check_source(script(["lodash", "SuiteScripts/lib/x"], ["_", "x"]))
        self.assertEqual(findings(result, rule="ST013"), [])
        self.assertEqual(result["summary"]["exit_code"], 0)


class AccountHostedModules(unittest.TestCase):
    """Absolute dependency paths can point at files that exist only in the account."""

    DEPS = ["N/record", "/SuiteBundles/Bundle 12345/lib/helper", "/SuiteApps/com.example.app/util.js",
            "/.bundle/12345/lib/shared", "/Templates/lib/x"]

    def build(self, deps, params):
        project = Project()
        project.write("src/Objects/.keep", "")
        project.write("src/FileCabinet/SuiteScripts/proj/ue_a.js", script(deps, params))
        return project

    def test_bundle_and_suiteapp_paths_are_never_invalid(self):
        with self.build(self.DEPS, ["record", "helper", "util", "shared", "x"]) as project:
            for target in (None, "src/FileCabinet/SuiteScripts/proj/ue_a.js"):
                result = project.check(target)
                self.assertEqual(findings(result), [], target)
                self.assertEqual(result["summary"]["exit_code"], 0, target)
                notes = {i["name"]: i["detail"] for i in inventory(result, "custom module")}
                self.assertEqual(sorted(notes), sorted(self.DEPS[1:]))
                self.assertIn("installed in the account", notes["/SuiteBundles/Bundle 12345/lib/helper"])
                self.assertIn("installed in the account", notes["/SuiteApps/com.example.app/util.js"])
                self.assertIn("installed in the account", notes["/.bundle/12345/lib/shared"])
                self.assertIn("top folder is not under FileCabinet", notes["/Templates/lib/x"])

    def test_missing_file_under_an_existing_top_folder_is_a_lookup_not_invalid(self):
        with self.build(["/SuiteScripts/proj/missing"], ["m"]) as project:
            result = project.check()
            hits = findings(result, rule="ST013")
            self.assertEqual([(h["status"], h["severity"], h["suggestion"]) for h in hits],
                             [("unverified", "lookup", None)])
            self.assertIn("Not found under FileCabinet in this project", hits[0]["message"])
            self.assertNotIn("relative to the script", hits[0]["message"])
            self.assertEqual(result["summary"]["exit_code"], 1)

    def test_absolute_path_that_exists_is_valid(self):
        with self.build(["/SuiteScripts/proj/lib/tool", "/SuiteApps/com.example.app/util.js"],
                        ["tool", "util"]) as project:
            project.write("src/FileCabinet/SuiteScripts/proj/lib/tool.js", "define([], function () { return {}; });\n")
            project.write("src/FileCabinet/SuiteApps/com.example.app/util.js",
                          "define([], function () { return {}; });\n")
            result = project.check()
            self.assertEqual(findings(result, rule="ST013"), [])
            details = {i["name"]: i["detail"] for i in inventory(result, "custom module")}
            self.assertEqual(details["/SuiteApps/com.example.app/util.js"], "alias util")

    def test_case_only_mismatch_in_a_suiteapp_folder_is_a_lookup(self):
        with self.build(["/SuiteApps/com.example.app/Util.js"], ["util"]) as project:
            project.write("src/FileCabinet/SuiteApps/com.example.app/util.js",
                          "define([], function () { return {}; });\n")
            hits = findings(project.check(), rule="ST013")
            self.assertEqual([(h["status"], h["suggestion"]) for h in hits],
                             [("unverified", "/SuiteApps/com.example.app/util.js")])

    def test_relative_paths_keep_the_strict_rule(self):
        with self.build(["./lib/nothere"], ["x"]) as project:
            hits = findings(project.check(), rule="ST013")
            self.assertEqual([h["status"] for h in hits], ["invalid"])
            self.assertIn("relative to the script's folder", hits[0]["message"])


if __name__ == "__main__":
    unittest.main()
