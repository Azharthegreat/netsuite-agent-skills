"""ST002 module members, ST003 enums, and the rule that comments and strings are ignored."""

import unittest

from helpers import catalog, check_source, findings, header, inventory

HEAD = header("Suitelet")


def suitelet(deps, params, body):
    return (HEAD + "define([%s], function (%s) {\n" % (", ".join("'%s'" % d for d in deps), ", ".join(params))
            + "    function onRequest(context) {\n" + body + "\n    }\n"
            + "    return { onRequest: onRequest };\n});\n")


class Members(unittest.TestCase):
    def test_invented_member_on_complete_module_is_invalid(self):
        result = check_source(suitelet(["N/record"], ["record"], "        record.loadRecord({});"))
        hits = findings(result, rule="ST002")
        self.assertEqual(len(hits), 1)
        self.assertEqual((hits[0]["status"], hits[0]["name"], hits[0]["suggestion"], hits[0]["line"]),
                         ("invalid", "record.loadRecord", "record.load", 7))

    def test_invented_member_on_partial_module_is_unverified(self):
        result = check_source(suitelet(["N/task"], ["task"], "        task.schedule({});"))
        hits = findings(result, rule="ST002")
        self.assertEqual([(h["status"], h["name"]) for h in hits], [("unverified", "task.schedule")])
        self.assertEqual(result["summary"]["exit_code"], 1)

    def test_same_name_flips_with_the_complete_flag(self):
        cat = catalog()
        cat["modules"]["N/record"]["complete"] = False
        result = check_source(suitelet(["N/record"], ["record"], "        record.loadRecord({});"), cat=cat)
        self.assertEqual([h["status"] for h in findings(result, rule="ST002")], ["unverified"])

    def test_closest_member_comes_from_difflib(self):
        result = check_source(suitelet(["N/search"], ["search"], "        search.createFilters({});"))
        hits = findings(result, rule="ST002")
        self.assertEqual(hits[0]["suggestion"], "search.createFilter")

    def test_no_suggestion_below_cutoff(self):
        result = check_source(suitelet(["N/log"], ["log"], "        log.zzzzqqqq({});"))
        hits = findings(result, rule="ST002")
        self.assertEqual((hits[0]["status"], hits[0]["suggestion"]), ("invalid", None))

    def test_real_members_properties_and_promise_are_valid(self):
        body = ("        record.load.promise({});\n"
                "        var ctx = runtime.executionContext;\n"
                "        var id = runtime.accountId;\n"
                "        search.lookupFields({});")
        result = check_source(suitelet(["N/record", "N/runtime", "N/search"], ["record", "runtime", "search"], body))
        self.assertEqual(result["summary"]["exit_code"], 0)
        self.assertIn("record.load.promise", [i["name"] for i in inventory(result, "member")])

    def test_promise_on_method_without_variant_is_unverified(self):
        result = check_source(suitelet(["N/log"], ["log"], "        log.debug.promise({});"))
        hits = findings(result, rule="ST002")
        self.assertEqual([(h["status"], h["name"]) for h in hits], [("unverified", "log.debug.promise")])

    def test_name_only_module_gives_one_unverified_finding(self):
        body = "        llm.generateText({});\n        llm.embed({});\n        llm.generateText({});"
        result = check_source(suitelet(["N/llm"], ["llm"], body))
        hits = findings(result, rule="ST002")
        self.assertEqual(len(hits), 1)
        self.assertEqual((hits[0]["status"], hits[0]["lines"]), ("unverified", [7, 8, 9]))

    def test_repeated_use_is_one_finding_with_all_lines(self):
        body = "        record.loadRecord({});\n\n        record.loadRecord({});"
        hits = findings(check_source(suitelet(["N/record"], ["record"], body)), rule="ST002")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["lines"], [7, 9])

    def test_member_of_another_object_with_alias_name_is_ignored(self):
        body = "        var x = context.record.loadRecord();\n        this.search.nothing();"
        result = check_source(suitelet(["N/record", "N/search"], ["record", "search"], body))
        self.assertEqual(findings(result, rule="ST002"), [])


class Shadowing(unittest.TestCase):
    def test_local_variable_shadows_the_alias(self):
        body = ("        var record = context.request;\n"
                "        record.loadRecord();")
        self.assertEqual(findings(check_source(suitelet(["N/record"], ["record"], body)), rule="ST002"), [])

    def test_function_parameter_shadows_the_alias(self):
        body = "        [1].forEach(function (search) { search.nothing(); });"
        self.assertEqual(findings(check_source(suitelet(["N/search"], ["search"], body)), rule="ST002"), [])

    def test_arrow_parameter_shadows_the_alias(self):
        body = "        var ids = [].map(record => record.internalid);\n        var more = [].map((file) => { return file.nothing; });"
        result = check_source(suitelet(["N/record", "N/file"], ["record", "file"], body))
        self.assertEqual(findings(result, rule="ST002"), [])

    def test_catch_parameter_shadows_the_alias(self):
        body = "        try { x(); } catch (error) { var m = error.message; }\n        error.create({ name: 'A', message: 'b' });"
        result = check_source(suitelet(["N/error"], ["error"], body))
        self.assertEqual(findings(result, rule="ST002"), [])

    def test_alias_is_still_checked_outside_the_shadowing_function(self):
        body = ("        [1].forEach(function (record) { record.whatever(); });\n"
                "        record.loadRecord({});")
        hits = findings(check_source(suitelet(["N/record"], ["record"], body)), rule="ST002")
        self.assertEqual([(h["name"], h["line"]) for h in hits], [("record.loadRecord", 8)])


class Enums(unittest.TestCase):
    def test_nonexistent_operator_is_flagged_with_closest_value(self):
        body = "        var f = search.createFilter({ name: 'a', operator: search.Operator.CONTAIN });"
        hits = findings(check_source(suitelet(["N/search"], ["search"], body)), rule="ST003")
        self.assertEqual(len(hits), 1)
        self.assertEqual((hits[0]["status"], hits[0]["name"], hits[0]["suggestion"]),
                         ("invalid", "search.Operator.CONTAIN", "search.Operator.CONTAINS"))

    def test_hint_table_wins_for_common_inventions(self):
        body = "        var op = search.Operator.IN;"
        hits = findings(check_source(suitelet(["N/search"], ["search"], body)), rule="ST003")
        self.assertEqual(hits[0]["suggestion"], "search.Operator.ANYOF")

    def test_missing_underscore_is_matched_exactly(self):
        body = "        var t = task.TaskType.MAPREDUCE;"
        hits = findings(check_source(suitelet(["N/task"], ["task"], body)), rule="ST003")
        self.assertEqual((hits[0]["status"], hits[0]["suggestion"]), ("invalid", "task.TaskType.MAP_REDUCE"))

    def test_partial_enum_value_that_differs_only_by_underscore_or_case_is_invalid(self):
        body = "        var t = record.Type.SALESORDER;\n        var u = record.Type.sales_order;"
        hits = findings(check_source(suitelet(["N/record"], ["record"], body)), rule="ST003")
        self.assertEqual([(h["status"], h["name"], h["suggestion"]) for h in hits], [
            ("invalid", "record.Type.SALESORDER", "record.Type.SALES_ORDER"),
            ("invalid", "record.Type.sales_order", "record.Type.SALES_ORDER"),
        ])
        self.assertIn("differs only by underscores or letter case", hits[0]["message"])

    def test_partial_enum_value_with_no_exact_match_is_unverified(self):
        body = "        var t = record.Type.SALES_ORDERS;\n        var u = record.Type.QZXWV;"
        hits = findings(check_source(suitelet(["N/record"], ["record"], body)), rule="ST003")
        self.assertEqual([(h["status"], h["name"], h["suggestion"]) for h in hits], [
            ("unverified", "record.Type.SALES_ORDERS", "record.Type.SALES_ORDER"),
            ("unverified", "record.Type.QZXWV", None),
        ])

    def test_unknown_enum_on_complete_module_is_invalid(self):
        body = "        var op = search.Operators.ANYOF;"
        hits = findings(check_source(suitelet(["N/search"], ["search"], body)), rule="ST003")
        self.assertEqual((hits[0]["status"], hits[0]["name"], hits[0]["suggestion"]),
                         ("invalid", "search.Operators", "search.Operator"))

    def test_enum_known_by_name_only_is_unverified_once(self):
        body = "        var a = format.Timezone.AMERICA_NEW_YORK;\n        var b = format.Timezone.ASIA_TOKYO;"
        hits = findings(check_source(suitelet(["N/format"], ["format"], body)), rule="ST003")
        self.assertEqual(len(hits), 1)
        self.assertEqual((hits[0]["status"], hits[0]["lines"]), ("unverified", [7, 8]))

    def test_real_values_are_valid(self):
        body = ("        var a = [search.Operator.ANYOF, search.Sort.DESC, search.Summary.GROUP];\n"
                "        var b = [record.Type.SALES_ORDER, search.Type.TRANSACTION, message.Type.WARNING];\n"
                "        var c = serverWidget.FieldType.TEXT;")
        result = check_source(suitelet(["N/search", "N/record", "N/ui/message", "N/ui/serverWidget"],
                                       ["search", "record", "message", "serverWidget"], body))
        self.assertEqual(findings(result), [])
        self.assertEqual(len(inventory(result, "enum")), 7)


class CommentsAndStrings(unittest.TestCase):
    def test_names_in_comments_and_strings_are_ignored(self):
        body = ("        // record.loadRecord() and nlapiLoadRecord were here\n"
                "        /* search.Operator.EQUALS\n           record.submit() */\n"
                "        var a = 'record.loadRecord and nlapiSubmitRecord';\n"
                "        var b = \"search.Operator.EQUALS\";\n"
                "        var c = `text record.loadRecord text`;\n"
                "        var d = /record\\.loadRecord\\(/.test(a);\n"
                "        var e = a.length / 2 / record.Type.CUSTOMER.length;")
        result = check_source(suitelet(["N/record", "N/search"], ["record", "search"], body))
        self.assertEqual(findings(result), [])
        self.assertEqual(result["summary"]["exit_code"], 0)

    def test_code_inside_template_interpolation_is_checked(self):
        body = "        var c = `id ${record.loadRecord({}).id} and ${'record.nothing'}`;"
        hits = findings(check_source(suitelet(["N/record"], ["record"], body)), rule="ST002")
        self.assertEqual([h["name"] for h in hits], ["record.loadRecord"])

    def test_line_numbers_survive_multiline_comments_and_strings(self):
        body = ("        /* line one\n           line two\n           line three */\n"
                "        var s = 'a\\\n continued';\n"
                "        record.loadRecord({});")
        hits = findings(check_source(suitelet(["N/record"], ["record"], body)), rule="ST002")
        self.assertEqual(hits[0]["line"], 12)

    def test_annotation_inside_string_is_not_read(self):
        src = "var x = '@NScriptType ClientScript';\ndefine(['N/log'], function (log) { return { a: 1 }; });\n"
        result = check_source(src)
        self.assertIsNone(result["files"][0]["script_type"])


TS_HEAD = (header("UserEventScript")
           + 'var __importDefault = (this && this.__importDefault) || function (mod) {\n'
           + '    return (mod && mod.__esModule) ? mod : { "default": mod };\n};\n')


class CompiledTypeScript(unittest.TestCase):
    """SKILL.md tells TypeScript users to check the compiled JavaScript, so both import styles must work."""

    def test_default_import_output_is_not_reported_as_a_member_named_default(self):
        src = (TS_HEAD
               + 'define(["require", "exports", "N/record", "N/log"], function (require, exports, record_1, log_1) {\n'
               '    "use strict";\n'
               '    Object.defineProperty(exports, "__esModule", { value: true });\n'
               '    exports.beforeSubmit = void 0;\n'
               '    record_1 = __importDefault(record_1);\n'
               '    log_1 = __importDefault(log_1);\n'
               '    function beforeSubmit(ctx) {\n'
               '        var so = record_1.default.load({ type: record_1.default.Type.SALES_ORDER, id: 1 });\n'
               "        log_1.default.debug('x', so.id);\n"
               '        return record_1.default;\n'
               '    }\n'
               '    exports.beforeSubmit = beforeSubmit;\n});\n')
        result = check_source(src)
        self.assertEqual(findings(result), [])
        self.assertEqual(result["summary"]["exit_code"], 0)
        members = [i["name"] for i in inventory(result, "member")]
        self.assertEqual(sorted(members), ["log_1.default.debug", "record_1.default.load"])
        self.assertEqual([i["name"] for i in inventory(result, "enum")], ["record_1.default.Type.SALES_ORDER"])
        self.assertEqual([i["name"] for i in inventory(result, "entry point")], ["beforeSubmit"])

    def test_invented_names_behind_default_are_still_caught(self):
        src = (TS_HEAD
               + 'define(["require", "exports", "N/record", "N/search"], function (require, exports, record_1, search_1) {\n'
               '    record_1 = __importDefault(record_1);\n'
               '    search_1 = __importDefault(search_1);\n'
               '    function beforeSubmit(ctx) {\n'
               '        var so = record_1.default.loadRecord({ type: record_1.default.Type.SALESORDER, id: 1 });\n'
               '        var rec = record_1.default.load({ type: "customer", id: 2 });\n'
               "        rec.setFieldValue('memo', search_1.default.Operator.EQUALS);\n"
               "        record_1.default.load({ type: 'customer', id: 3 }).getFieldValue('memo');\n"
               '    }\n'
               '    exports.beforeSubmit = beforeSubmit;\n});\n')
        hits = findings(check_source(src), status="invalid")
        self.assertEqual(sorted((h["rule"], h["name"], h["suggestion"]) for h in hits), [
            ("ST002", "record_1.default.loadRecord", "record_1.default.load"),
            ("ST003", "record_1.default.Type.SALESORDER", "record_1.default.Type.SALES_ORDER"),
            ("ST003", "search_1.default.Operator.EQUALS",
             "search_1.default.Operator.EQUALTO or search_1.default.Operator.IS"),
            ("ST010", "rec.setFieldValue", "rec.setValue"),
            ("ST010", "record_1.default.load().getFieldValue", "record_1.default.load().getValue"),
        ])
        self.assertFalse([h for h in hits if h["name"].endswith(".default")])

    def test_namespace_import_output_is_checked_like_plain_amd(self):
        src = (header("UserEventScript")
               + 'define(["require", "exports", "N/record", "N/log"], function (require, exports, record, log) {\n'
               '    "use strict";\n'
               '    Object.defineProperty(exports, "__esModule", { value: true });\n'
               '    record = __importStar(record);\n'
               '    log = __importStar(log);\n'
               '    function beforeSubmit(ctx) {\n'
               '        var so = record.load({ type: record.Type.SALES_ORDER, id: 1 });\n'
               "        log.info('x', so.id);\n"
               '    }\n'
               '    exports.beforeSubmit = beforeSubmit;\n});\n')
        result = check_source(src)
        self.assertEqual([(h["rule"], h["name"], h["suggestion"]) for h in findings(result)],
                         [("ST002", "log.info", "log.audit")])
        self.assertIn("record.load", [i["name"] for i in inventory(result, "member")])


if __name__ == "__main__":
    unittest.main()
