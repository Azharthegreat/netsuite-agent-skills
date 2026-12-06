"""ST007 SuiteScript 1.0 names and ST008 language level."""

import unittest

from helpers import Project, check_source, findings, header, names, ss_check

BODY = ("define(['N/record'], (record) => {\n"
        "    const beforeLoad = (context) => {\n"
        "        let total = 0;\n"
        "        const label = `total ${total}`;\n"
        "        const copy = { ...context };\n"
        "        const id = context.newRecord?.id ?? 0;\n"
        "        return label;\n"
        "    };\n"
        "    return { beforeLoad };\n"
        "});\n")


class LegacyNames(unittest.TestCase):
    def test_nlapi_calls_in_2x_file_are_reported(self):
        src = (header("UserEventScript") + "define(['N/record'], function (record) {\n"
               "    function beforeLoad(context) {\n"
               "        var rec = nlapiLoadRecord('customer', 1);\n"
               "        nlapiLogExecution('DEBUG', 'a', 'b');\n"
               "        var f = new nlobjSearchFilter('entity', null, 'is', 1);\n"
               "        nlapiLogExecution('DEBUG', 'c', 'd');\n"
               "    }\n    return { beforeLoad: beforeLoad };\n});\n")
        hits = findings(check_source(src), rule="ST007")
        self.assertEqual(names(hits), ["nlapiLoadRecord", "nlapiLogExecution", "nlobjSearchFilter"])
        self.assertTrue(all(h["status"] == "invalid" for h in hits))
        by_name = {h["name"]: h for h in hits}
        self.assertEqual(by_name["nlapiLoadRecord"]["suggestion"], "record.load(options)")
        self.assertEqual(by_name["nlapiLogExecution"]["lines"], [8, 10])
        self.assertIn("log.debug(options)", by_name["nlapiLogExecution"]["suggestion"])
        self.assertEqual(by_name["nlobjSearchFilter"]["suggestion"], "search.createFilter(options)")

    def test_mapping_that_is_a_sentence_goes_to_advice(self):
        src = header("ScheduledScript") + "define([], function () { function execute() { nlapiYieldScript(); } return { execute: execute }; });\n"
        hits = findings(check_source(src), rule="ST007")
        self.assertEqual(hits[0]["suggestion"], None)
        self.assertIn("Map/Reduce", hits[0]["advice"])

    def test_unmapped_nlapi_name_is_still_reported(self):
        src = header("Suitelet") + "define([], function () { function onRequest() { nlapiMadeUp(); } return { onRequest: onRequest }; });\n"
        hits = findings(check_source(src), rule="ST007")
        self.assertEqual([(h["name"], h["suggestion"]) for h in hits], [("nlapiMadeUp", None)])

    def test_pure_1_0_file_is_skipped_not_judged(self):
        with Project() as p:
            p.write("old.js", "function beforeLoad(type, form) { nlapiLogExecution('DEBUG', 'x'); }\n")
            p.write("new.js", header("Suitelet") + "define([], function () { return { onRequest: function () {} }; });\n")
            result = p.check()
            self.assertEqual([f["path"] for f in result["files"]], ["new.js"])
            self.assertEqual(findings(result), [])
            self.assertEqual([x["path"] for x in result["skipped"]], ["old.js"])
            self.assertIn("SuiteScript 1.0", result["skipped"][0]["reason"])

    def test_similar_identifiers_are_not_matched(self):
        src = header("Suitelet") + "define([], function () { var nlapi = 1, mynlapiThing = 2, o = { nlapiX: 3 }; var x = o.nlapiX; return { onRequest: function () {} }; });\n"
        self.assertEqual(findings(check_source(src), rule="ST007"), [])


class LanguageLevel(unittest.TestCase):
    def test_modern_syntax_under_2_0_is_invalid(self):
        hits = findings(check_source(header("UserEventScript", "2.0") + BODY), rule="ST008")
        self.assertEqual(names(hits), ["arrow function", "const declaration", "let declaration",
                                       "nullish coalescing", "optional chaining", "spread or rest syntax",
                                       "template literal"])
        self.assertTrue(all(h["status"] == "invalid" for h in hits))
        by_name = {h["name"]: h for h in hits}
        self.assertEqual(by_name["arrow function"]["lines"], [5, 6])
        self.assertEqual(by_name["const declaration"]["lines"], [6, 8, 9, 10])
        self.assertEqual(by_name["let declaration"]["lines"], [7])
        self.assertEqual(by_name["template literal"]["lines"], [8])

    def test_same_file_under_2_1_is_clean(self):
        result = check_source(header("UserEventScript", "2.1") + BODY)
        self.assertEqual(findings(result), [])
        self.assertEqual(result["summary"]["exit_code"], 0)

    def test_same_file_under_2_x_is_a_warning(self):
        result = check_source(header("UserEventScript", "2.x") + BODY)
        hits = findings(result, rule="ST008")
        self.assertEqual(len(hits), 7)
        self.assertTrue(all((h["status"], h["severity"]) == ("unverified", "warning") for h in hits))
        self.assertEqual(result["summary"]["exit_code"], 1)

    def test_client_script_under_2_0_is_a_warning(self):
        src = header("ClientScript", "2.0") + "define([], () => {\n    const pageInit = () => {};\n    return { pageInit };\n});\n"
        hits = findings(check_source(src), rule="ST008")
        self.assertTrue(hits)
        self.assertTrue(all(h["severity"] == "warning" for h in hits))

    def test_class_and_async(self):
        src = (header("Suitelet", "2.0") + "define([], function () {\n"
               "    class Helper { run() { return 1; } }\n"
               "    async function load() { await Promise.resolve(1); }\n"
               "    return { onRequest: function () {} };\n});\n")
        hits = findings(check_source(src), rule="ST008")
        self.assertEqual(names(hits), ["async or await", "class declaration"])

    def test_es5_file_under_2_0_is_clean(self):
        src = (header("Suitelet", "2.0") + "define(['N/log'], function (log) {\n"
               "    function onRequest(context) {\n"
               "        var a = context.x ? 1.5 : 2;\n"
               "        var b = a >= 1 && a <= 2 ? 'const let => `x`' : null;\n"
               "        var o = { 'class': 1, let: 2 };\n"
               "        // const x = () => `y`; class A {}\n"
               "        log.debug({ title: 'x', details: b });\n"
               "    }\n    return { onRequest: onRequest };\n});\n")
        self.assertEqual(findings(check_source(src)), [])


class MoreLanguageLevel(unittest.TestCase):
    SRC = ("define([], function () {\n"
           "    function execute() {\n"
           "        var a = [1, 2];\n"
           "        for (var g of a) { g; }\n"
           "        var { e, f } = { e: 1, f: 2 };\n"
           "        var [h, i] = a;\n"
           "        function withDefault(p = 1) { return p; }\n"
           "        var big = 2 ** 3;\n"
           "    }\n"
           "    return { execute: execute };\n});\n")

    def test_more_2_1_features_are_flagged_under_2_0(self):
        hits = findings(check_source(header("ScheduledScript", "2.0") + self.SRC), rule="ST008")
        self.assertEqual(sorted((h["name"], h["lines"]) for h in hits), [
            ("default parameter value", [11]),
            ("destructuring declaration", [9, 10]),
            ("exponent operator", [12]),
            ("for...of loop", [8]),
        ])
        self.assertTrue(all(h["status"] == "invalid" for h in hits))
        self.assertIn("plans to retire", hits[0]["advice"])

    def test_the_same_code_under_2_1_is_clean(self):
        self.assertEqual(findings(check_source(header("ScheduledScript", "2.1") + self.SRC)), [])

    def test_es5_loops_comments_and_comparisons_are_not_mistaken(self):
        src = (header("ScheduledScript", "2.0") + "define([], function () {\n"
               "    /** counts ** things */\n"
               "    function execute(context) {\n"
               "        var list = [1, 2], total = 0, k;\n"
               "        for (var i = 0; i < list.length; i++) { total += list[i] * 2; }\n"
               "        for (k in context) { if (k === 'type' || k == 'of') { total = total * total; } }\n"
               "        var label = 'a ** b for (x of y) (p = 1)';\n"
               "        var check = /a**/.test(label), ready = total >= 2 && total <= 9;\n"
               "        helper(total = total + 1);\n"
               "    }\n"
               "    function helper(value) { return value; }\n"
               "    return { execute: execute };\n});\n")
        self.assertEqual(findings(check_source(src), rule="ST008"), [])

    def test_shorthand_properties_are_a_documented_gap(self):
        src = (header("ScheduledScript", "2.0") + "define([], function () {\n"
               "    function execute() { var a = 1, b = 2; var o = { a, b }; return o; }\n"
               "    return { execute: execute };\n});\n")
        self.assertEqual(findings(check_source(src), rule="ST008"), [])
        self.assertTrue([line for line in ss_check.LIMITS if "shorthand properties" in line])


if __name__ == "__main__":
    unittest.main()
