"""ST005 entry points and ST006 annotations."""

import unittest

from helpers import check_source, findings, header, inventory, rules


def module(script_type, ret, api="2.1", body=""):
    return (header(script_type, api) + "define(['N/log'], function (log) {\n"
            + "    function go(context) {}\n" + body + "    return " + ret + ";\n});\n")


class EntryPoints(unittest.TestCase):
    def test_wrong_name_is_invalid_with_closest_allowed_name(self):
        hits = findings(check_source(module("UserEventScript", "{ beforeSave: go, afterSubmit: go }")), rule="ST005")
        self.assertEqual(len(hits), 1)
        self.assertEqual((hits[0]["status"], hits[0]["name"]), ("invalid", "beforeSave"))
        self.assertTrue(hits[0]["suggestion"].startswith("beforeSubmit"))

    def test_difflib_suggestion_without_hint(self):
        hits = findings(check_source(module("UserEventScript", "{ beforeSubmitt: go }")), rule="ST005",
                        name="beforeSubmitt")
        self.assertEqual((hits[0]["status"], hits[0]["suggestion"]), ("invalid", "beforeSubmit"))

    def test_no_allowed_entry_point_is_invalid(self):
        hits = findings(check_source(module("Suitelet", "{ handler: go }")), rule="ST005", status="invalid")
        self.assertIn("(none for Suitelet)", [h["name"] for h in hits])

    def test_callback_without_return_is_invalid(self):
        src = header("ScheduledScript") + "define(['N/log'], function (log) {\n    function execute() {}\n});\n"
        hits = findings(check_source(src), rule="ST005")
        self.assertEqual([(h["status"], h["name"]) for h in hits], [("invalid", "(no return)")])

    def test_entry_point_of_another_script_type_is_invalid(self):
        hits = findings(check_source(module("UserEventScript", "{ beforeLoad: go, onRequest: go }")), rule="ST005")
        self.assertEqual([(h["status"], h["name"]) for h in hits], [("invalid", "onRequest")])
        self.assertIn("Suitelet", hits[0]["message"])

    def test_every_script_type_accepts_its_own_entry_points(self):
        for name, tdef in rules()["script_types"].items():
            if not tdef["entry_points"]:
                continue
            ret = "{ " + ", ".join("'%s': go" % ep for ep in tdef["entry_points"]) + " }"
            result = check_source(module(name, ret))
            self.assertEqual(findings(result, rule="ST005"), [], name)

    def test_spec_entry_point_sets(self):
        types = rules()["script_types"]
        expected = {
            "UserEventScript": {"beforeLoad", "beforeSubmit", "afterSubmit"},
            "Suitelet": {"onRequest"},
            "Restlet": {"get", "post", "put", "delete"},
            "ScheduledScript": {"execute"},
            "MapReduceScript": {"getInputData", "map", "reduce", "summarize"},
            "MassUpdateScript": {"each"},
            "Portlet": {"render"},
            "WorkflowActionScript": {"onAction"},
            "BundleInstallationScript": {"beforeInstall", "afterInstall", "beforeUpdate", "afterUpdate",
                                         "beforeUninstall"},
        }
        for name, eps in expected.items():
            self.assertEqual(set(types[name]["entry_points"]), eps, name)
        client = set(types["ClientScript"]["entry_points"])
        self.assertTrue({"pageInit", "fieldChanged", "postSourcing", "sublistChanged", "lineInit",
                         "validateField", "validateLine", "validateInsert", "validateDelete",
                         "saveRecord"} <= client)

    def test_shorthand_quoted_and_method_keys_are_read(self):
        src = (header("Restlet") + "define([], () => {\n    const get = () => 1;\n    const post = () => 2;\n"
               "    return {\n        get,\n        post,\n        'delete': get,\n        put(body) { return body; }\n    };\n});\n")
        result = check_source(src)
        self.assertEqual(findings(result, rule="ST005"), [])
        self.assertEqual(sorted(i["name"] for i in inventory(result, "entry point")), ["delete", "get", "post", "put"])

    def test_returned_variable_and_assignments_are_followed(self):
        src = (header("ClientScript", "2.0") + "define([], function () {\n    var exports = {};\n"
               "    exports.pageInit = function () {};\n    exports['saveRecord'] = function () {};\n"
               "    exports.onLoad = function () {};\n    return exports;\n});\n")
        result = check_source(src)
        hits = findings(result, rule="ST005")
        # pageInit is already returned, so onLoad may be a handler the page calls. It is reported
        # for a look with the real entry point as the closest name, never as invalid.
        self.assertEqual([(h["status"], h["name"], h["suggestion"], h["line"]) for h in hits],
                         [("unverified", "onLoad", "pageInit", 9)])

    def test_arrow_callback_returning_object_expression(self):
        src = header("Suitelet") + "define(['N/log'], (log) => ({ onRequest: () => log.debug({ title: 'x' }) }));\n"
        result = check_source(src)
        self.assertEqual(result["summary"]["exit_code"], 0)
        self.assertEqual([i["name"] for i in inventory(result, "entry point")], ["onRequest"])

    def test_client_script_extra_handler_is_unverified_not_invalid(self):
        result = check_source(module("ClientScript", "{ pageInit: go, onPrintClick: go, validateForm: go }"))
        hits = findings(result, rule="ST005")
        self.assertEqual(sorted((h["status"], h["name"]) for h in hits),
                         [("unverified", "onPrintClick"), ("unverified", "validateForm")])
        self.assertEqual(result["summary"]["exit_code"], 1)

    def test_client_script_near_miss_is_invalid(self):
        hits = findings(check_source(module("ClientScript", "{ pageinit: go, fieldChange: go }")), rule="ST005")
        self.assertEqual(sorted((h["status"], h["name"], h["suggestion"]) for h in hits if h["name"] in ("pageinit", "fieldChange")),
                         [("invalid", "fieldChange", "fieldChanged"), ("invalid", "pageinit", "pageInit")])

    def test_map_reduce_required_entry_points(self):
        hits = findings(check_source(module("MapReduceScript", "{ map: go, summarize: go }")), rule="ST005")
        self.assertEqual([(h["status"], h["name"]) for h in hits], [("invalid", "getInputData")])
        hits = findings(check_source(module("MapReduceScript", "{ getInputData: go, summarize: go }")), rule="ST005")
        self.assertEqual([(h["status"], h["name"]) for h in hits], [("invalid", "map or reduce")])

    def test_map_reduce_config_key_is_accepted(self):
        src = module("MapReduceScript", "{ getInputData: go, map: go, summarize: go, config: { retryCount: 2 } }")
        self.assertEqual(findings(check_source(src)), [])

    def test_unreadable_return_is_unverified(self):
        hits = findings(check_source(module("Suitelet", "buildHandlers(go)")), rule="ST005")
        self.assertEqual([h["status"] for h in hits], ["unverified"])

    def test_spread_in_returned_object_is_unverified_never_invalid(self):
        hits = findings(check_source(module("Suitelet", "{ ...handlers }")), rule="ST005")
        self.assertEqual([h["status"] for h in hits], ["unverified"])
        hits = findings(check_source(module("Suitelet", "{ ...handlers, helper: go }")), rule="ST005")
        self.assertEqual([h["status"] for h in hits], ["unverified"])

    def test_nested_function_return_is_not_mistaken_for_the_module_return(self):
        src = (header("Suitelet") + "define([], function () {\n"
               "    function helper() { return { notAnEntryPoint: 1 }; }\n"
               "    function onRequest() { return helper(); }\n"
               "    return { onRequest: onRequest };\n});\n")
        self.assertEqual(findings(check_source(src), rule="ST005"), [])

    def test_compiled_typescript_exports_object_is_read(self):
        src = (header("UserEventScript") + 'define(["require", "exports", "N/log"], function (require, exports, log) {\n'
               '    "use strict";\n'
               '    Object.defineProperty(exports, "__esModule", { value: true });\n'
               '    exports.afterSubmit = exports.beforeSubmit = void 0;\n'
               '    const beforeSubmit = (context) => { log.debug({ title: "x" }); };\n'
               '    exports.beforeSubmit = beforeSubmit;\n'
               '    exports.afterSubmit = beforeSubmit;\n'
               '    exports.beforeSave = beforeSubmit;\n});\n')
        result = check_source(src)
        hits = findings(result, rule="ST005")
        self.assertEqual([(h["status"], h["name"], h["line"]) for h in hits], [("invalid", "beforeSave", 12)])
        self.assertEqual(sorted(i["name"] for i in inventory(result, "entry point")),
                         ["afterSubmit", "beforeSave", "beforeSubmit"])
        self.assertEqual(findings(result, rule="ST009"), [])

    def test_named_factory_function_is_followed(self):
        src = (header("Suitelet") + "define(['N/record'], factory);\n"
               "function factory(record) {\n    function onRequest() { record.loadRecord({}); }\n"
               "    return { onRequest: onRequest };\n}\n")
        result = check_source(src)
        self.assertEqual([h["name"] for h in findings(result)], ["record.loadRecord"])

    def test_object_literal_module(self):
        src = header("Suitelet") + "define({ onRequest: function () {}, onLoad: 1 });\n"
        hits = findings(check_source(src), rule="ST005")
        self.assertEqual([h["name"] for h in hits], ["onLoad"])

    def test_custom_module_exports_are_not_judged(self):
        src = header(None) + "define([], function () { return { helper: function () {}, format: 1 }; });\n"
        result = check_source(src)
        self.assertEqual(findings(result), [])
        self.assertEqual(sorted(i["name"] for i in inventory(result, "returned key")), ["format", "helper"])


class Annotations(unittest.TestCase):
    def test_accepted_api_versions(self):
        for version in ("2.0", "2.x", "2.X", "2.1"):
            result = check_source(module("Suitelet", "{ onRequest: go }", api=version))
            self.assertEqual(findings(result, rule="ST006"), [], version)

    def test_wrong_api_version_is_invalid(self):
        for version in ("2", "2.2", "1.0", "v2.1"):
            hits = findings(check_source(module("Suitelet", "{ onRequest: go }", api=version)), rule="ST006")
            self.assertEqual([h["status"] for h in hits], ["invalid"], version)
            self.assertIn("@NApiVersion", hits[0]["suggestion"])

    def test_missing_api_version_with_script_type_is_invalid(self):
        hits = findings(check_source(module("Suitelet", "{ onRequest: go }", api=None)), rule="ST006")
        self.assertEqual([(h["status"], h["name"]) for h in hits], [("invalid", "@NApiVersion")])

    def test_misspelled_script_type_value_is_invalid_with_suggestion(self):
        hits = findings(check_source(module("UserEventScripts", "{ beforeLoad: go }")), rule="ST006")
        self.assertEqual([(h["status"], h["suggestion"]) for h in hits], [("invalid", "@NScriptType UserEventScript")])

    def test_common_script_type_misspellings_suggest_the_right_type(self):
        cases = {"RestletScript": "Restlet", "SuiteletScript": "Suitelet", "UserEvent": "UserEventScript",
                 "MapReduce": "MapReduceScript", "Scheduled": "ScheduledScript", "Client": "ClientScript"}
        for typed, want in cases.items():
            hits = findings(check_source(module(typed, "{ get: go }")), rule="ST006")
            self.assertEqual([(h["status"], h["suggestion"]) for h in hits],
                             [("invalid", "@NScriptType " + want)], typed)
            self.assertNotIn("rules.json", hits[0]["message"])
            self.assertIn("Valid:", hits[0]["message"])

    def test_restlet_script_never_suggests_client_script(self):
        src = "\n".join(["/**", " * @NApiVersion 2.1", " * @NScriptType RestletScript", " */",
                         "define(['N/record'], (record) => ({ get: () => 1 }));", ""])
        hits = findings(check_source(src), rule="ST006")
        self.assertEqual([h["suggestion"] for h in hits], ["@NScriptType Restlet"])

    def test_no_suggestion_for_a_weak_script_type_guess(self):
        hits = findings(check_source(module("Zzqx", "{ get: go }")), rule="ST006")
        self.assertEqual([(h["status"], h["suggestion"]) for h in hits], [("unverified", None)])

    def test_invalid_script_type_still_checks_entry_points(self):
        src = module("RestletScript", "{ getx: go }")
        rules_hit = findings(check_source(src), rule="ST005")
        self.assertTrue(rules_hit)

    def test_script_type_case_difference_is_accepted(self):
        result = check_source(module("RESTlet", "{ get: go }"))
        self.assertEqual(findings(result), [])
        self.assertEqual(result["files"][0]["script_type"], "Restlet")

    def test_unknown_plugin_type_is_unverified(self):
        hits = findings(check_source(module("FiParserPlugin", "{ parseData: go }")), rule="ST006")
        self.assertEqual([h["status"] for h in hits], ["unverified"])

    def test_misspelled_tag_is_invalid_once(self):
        src = "/**\n * @NApiVersion 2.1\n * @NScriptTyp Suitelet\n */\ndefine([], function () { return { onRequest: function () {} }; });\n"
        hits = findings(check_source(src), rule="ST006")
        self.assertEqual([(h["status"], h["name"], h["suggestion"], h["line"]) for h in hits],
                         [("invalid", "@NScriptTyp", "@NScriptType", 3)])

    def test_missing_script_type_with_entry_point_names_is_invalid(self):
        src = "/**\n * @NApiVersion 2.1\n */\ndefine([], function () { return { beforeSubmit: function () {} }; });\n"
        hits = findings(check_source(src), rule="ST006")
        self.assertEqual([(h["status"], h["name"], h["suggestion"]) for h in hits],
                         [("invalid", "@NScriptType", "@NScriptType UserEventScript")])

    def test_library_with_generic_export_names_is_not_flagged(self):
        src = "/**\n * @NApiVersion 2.1\n */\ndefine([], function () { return { get: function () {}, map: 1, run: 2 }; });\n"
        self.assertEqual(findings(check_source(src)), [])

    def test_module_scope_values(self):
        ok = check_source(header("Suitelet", scope="Public") + "define([], function () { return { onRequest: function () {} }; });\n")
        self.assertEqual(findings(ok), [])
        self.assertEqual(ok["files"][0]["module_scope"], "Public")
        bad = check_source(header("Suitelet", scope="SameAcount") + "define([], function () { return { onRequest: function () {} }; });\n")
        hits = findings(bad, rule="ST006")
        self.assertEqual([(h["status"], h["suggestion"]) for h in hits], [("invalid", "@NModuleScope SameAccount")])

    def test_amd_config_tag_is_listed_and_not_resolved(self):
        src = ("/**\n * @NApiVersion 2.1\n * @NScriptType Suitelet\n * @NAmdConfig ./config.json\n */\n"
               "define(['vendorlib'], function (lib) { return { onRequest: function () {} }; });\n")
        result = check_source(src)
        self.assertEqual(findings(result), [])
        self.assertIn("@NAmdConfig ./config.json", [i["name"] for i in inventory(result, "annotation")])
        custom = inventory(result, "custom module")[0]
        self.assertIn("@NAmdConfig", custom["detail"])

    def test_tag_in_line_comment_is_a_warning_and_not_read(self):
        src = "// @NApiVersion 2.1\n// @NScriptType Suitelet\ndefine([], function () { return { helper: 1 }; });\n"
        result = check_source(src)
        hits = findings(result, rule="ST006")
        self.assertEqual(sorted((h["status"], h["severity"]) for h in hits), [("unverified", "warning")] * 2)
        self.assertIsNone(result["files"][0]["script_type"])


class ReviewFixes(unittest.TestCase):
    def test_hint_gives_one_suggestion_only(self):
        hits = findings(check_source(module("UserEventScript", "{ beforeSave: go }")), rule="ST005",
                        name="beforeSave")
        self.assertEqual([(h["status"], h["suggestion"]) for h in hits], [("invalid", "beforeSubmit")])

    def test_client_button_handler_names_are_not_invalid_when_entry_points_exist(self):
        result = check_source(module(
            "ClientScript", "{ pageInit: go, onSubmit: go, onSave: go, onChange: go }"))
        hits = findings(result, rule="ST005")
        self.assertEqual(sorted((h["status"], h["name"], h["suggestion"]) for h in hits), [
            ("unverified", "onChange", "fieldChanged"),
            ("unverified", "onSave", "saveRecord"),
            ("unverified", "onSubmit", "saveRecord"),
        ])
        self.assertTrue(all("button handler" in h["message"] for h in hits))
        self.assertEqual(result["summary"]["invalid"], 0)
        self.assertEqual(result["summary"]["exit_code"], 1)

    def test_client_hint_names_are_invalid_when_no_entry_point_is_returned(self):
        hits = findings(check_source(module("ClientScript", "{ onLoad: go, onSave: go }")), rule="ST005")
        self.assertEqual(sorted((h["status"], h["name"], h["suggestion"]) for h in hits), [
            ("invalid", "(none for ClientScript)", None),
            ("invalid", "onLoad", "pageInit"),
            ("invalid", "onSave", "saveRecord"),
        ])

    def test_button_handler_wording_is_for_client_scripts_only(self):
        src = module("Restlet", "{ get: go, post: go, put: go, 'delete': go, patch: go }")
        hits = findings(check_source(src), rule="ST005")
        self.assertEqual([(h["status"], h["name"]) for h in hits], [("unverified", "patch")])
        self.assertNotIn("button", hits[0]["message"])
        client = findings(check_source(module("ClientScript", "{ pageInit: go, openHelp: go }")), rule="ST005")
        self.assertIn("button handler", client[0]["message"])

    def test_define_with_require_callback_and_no_dependency_array_is_not_reported(self):
        src = (header("ScheduledScript") + "define(function (require) {\n"
               "    var record = require('N/record');\n    var log = require('N/log');\n"
               "    function execute() { log.debug('a', 'b'); record.load({ type: 'customer', id: 1 }); }\n"
               "    return { execute: execute };\n});\n")
        result = check_source(src)
        self.assertEqual(findings(result), [])
        self.assertEqual(result["summary"]["exit_code"], 0)
        note = [i for i in inventory(result, "define")]
        self.assertEqual(len(note), 1)
        self.assertIn("AMD simplified wrapper", note[0]["detail"])
        self.assertEqual(sorted(i["name"] for i in inventory(result, "module")), ["N/log", "N/record"])

    def test_inline_require_modules_are_still_checked_in_the_wrapper_form(self):
        src = (header("ScheduledScript") + "define(function (require, exports, module) {\n"
               "    var record = require('N/record');\n"
               "    function execute() { record.loadRecord({}); }\n"
               "    return { execute: execute };\n});\n")
        result = check_source(src)
        self.assertEqual(findings(result, rule="ST009"), [])
        self.assertEqual([h["name"] for h in findings(result, rule="ST002")], ["record.loadRecord"])

    def test_extra_parameter_with_an_empty_dependency_array_is_still_invalid(self):
        src = (header("ScheduledScript") + "define([], function (require) {\n"
               "    return { execute: function () {} };\n});\n")
        hits = findings(check_source(src), rule="ST009")
        self.assertEqual([(h["status"], h["name"]) for h in hits], [("invalid", "0 dependencies, 1 parameters")])
        other = (header("ScheduledScript") + "define(function (record) {\n"
                 "    return { execute: function () {} };\n});\n")
        self.assertEqual([h["status"] for h in findings(check_source(other), rule="ST009")], ["invalid"])


if __name__ == "__main__":
    unittest.main()
