"""ST010 object methods on tracked variables and ST011 dynamic mode methods."""

import unittest

from helpers import check_source, findings, header, inventory


def ue(body, deps="'N/record', 'N/search', 'N/runtime', 'N/file'", params="record, search, runtime, file"):
    return (header("UserEventScript") + "define([%s], function (%s) {\n" % (deps, params)
            + "    function afterSubmit(context) {\n" + body + "\n    }\n"
            + "    return { afterSubmit: afterSubmit };\n});\n")


class ObjectMethods(unittest.TestCase):
    def test_legacy_method_on_loaded_record_is_invalid_with_2x_name(self):
        body = ("        var rec = record.load({ type: 'customer', id: 1 });\n"
                "        rec.setFieldValue('memo', 'x');\n"
                "        var n = rec.getLineItemCount('item');\n"
                "        rec.submit();")
        hits = findings(check_source(ue(body)), rule="ST010")
        self.assertEqual([(h["status"], h["name"], h["suggestion"], h["line"]) for h in hits], [
            ("invalid", "rec.setFieldValue", "rec.setValue", 8),
            ("invalid", "rec.getLineItemCount", "rec.getLineCount", 9),
            ("invalid", "rec.submit", "rec.save", 10),
        ])

    def test_every_record_factory_is_tracked(self):
        for factory in ("load", "create", "copy", "transform"):
            body = ("        var rec = record.%s({ type: 'customer', id: 1 });\n" % factory
                    + "        rec.getFieldValue('memo');")
            hits = findings(check_source(ue(body)), rule="ST010")
            self.assertEqual([(h["status"], h["suggestion"]) for h in hits], [("invalid", "rec.getValue")], factory)

    def test_method_on_untracked_variable_is_not_judged(self):
        body = ("        var rec = getRecordSomehow();\n"
                "        rec.setFieldValue('memo', 'x');\n"
                "        var other = helper.rec;\n"
                "        other.getLineItemCount('item');\n"
                "        function inner(rec2) { rec2.setFieldValue('a', 1); }")
        result = check_source(ue(body))
        self.assertEqual(findings(result, rule="ST010"), [])
        self.assertEqual(result["summary"]["exit_code"], 0)

    def test_unknown_name_on_tracked_record_is_unverified_with_closest(self):
        body = ("        var rec = record.load({ type: 'customer', id: 1 });\n"
                "        rec.getSublistLineCount({ sublistId: 'item' });")
        hits = findings(check_source(ue(body)), rule="ST010")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["status"], "unverified")
        self.assertIn("Record.getLineCount", hits[0]["suggestion"])

    def test_real_record_members_are_valid(self):
        body = ("        var rec = record.load({ type: 'customer', id: 1 });\n"
                "        rec.setValue({ fieldId: 'memo', value: rec.getValue({ fieldId: 'memo' }) });\n"
                "        var id = rec.save();\n"
                "        var t = rec.type + rec.id + rec.isDynamic;\n"
                "        rec.save.promise();")
        result = check_source(ue(body))
        self.assertEqual(findings(result), [])
        self.assertIn("rec.setValue", [i["name"] for i in inventory(result, "object member")])

    def test_search_and_result_set_are_tracked(self):
        body = ("        var s = search.create({ type: 'customer' });\n"
                "        var rs = s.run();\n"
                "        rs.forEachResult(function (r) { return true; });\n"
                "        s.runSearch();\n"
                "        var loaded = search.load({ id: 'customsearch_a' });\n"
                "        loaded.getFilters();")
        hits = findings(check_source(ue(body)), rule="ST010")
        self.assertEqual([(h["name"], h["suggestion"]) for h in hits], [
            ("rs.forEachResult", "rs.each"),
            ("s.runSearch", "s.run"),
            ("loaded.getFilters", "loaded.filters (property)"),
        ])

    def test_direct_chain_on_factory_call_is_checked(self):
        body = ("        search.create({ type: 'customer' }).run().getResults(0, 10);\n"
                "        record.load({ type: 'customer', id: 1 }).getFieldValue('memo');")
        hits = findings(check_source(ue(body)), rule="ST010")
        self.assertEqual([(h["name"], h["line"]) for h in hits], [
            ("search.create().run().getResults", 7),
            ("record.load().getFieldValue", 8),
        ])

    def test_context_records_are_tracked(self):
        body = ("        context.newRecord.setFieldValue('memo', 'x');\n"
                "        var old = context.oldRecord;\n"
                "        old.getFieldText('entity');\n"
                "        var cur = context.currentRecord;\n"
                "        cur.getLineItemValue('item', 'rate', 1);")
        hits = findings(check_source(ue(body)), rule="ST010")
        self.assertEqual([(h["status"], h["name"], h["suggestion"]) for h in hits], [
            ("invalid", "context.newRecord.setFieldValue", "context.newRecord.setValue"),
            ("invalid", "old.getFieldText", "old.getText"),
            ("invalid", "cur.getLineItemValue", "cur.getSublistValue"),
        ])

    def test_destructured_new_record_is_tracked_by_name(self):
        src = (header("UserEventScript") + "define([], () => {\n"
               "    const beforeSubmit = ({ newRecord, type }) => {\n"
               "        newRecord.setFieldValue('memo', type);\n    };\n    return { beforeSubmit };\n});\n")
        hits = findings(check_source(src), rule="ST010")
        self.assertEqual([(h["name"], h["line"]) for h in hits], [("newRecord.setFieldValue", 7)])

    def test_shadowed_alias_holding_a_record_is_tracked(self):
        body = ("        var record = context.newRecord;\n"
                "        record.setFieldValue('memo', 'x');\n"
                "        record.setValue({ fieldId: 'memo', value: 'y' });")
        result = check_source(ue(body))
        self.assertEqual(findings(result, rule="ST002"), [])
        self.assertEqual([h["name"] for h in findings(result, rule="ST010")], ["record.setFieldValue"])

    def test_conflicting_assignments_drop_the_variable(self):
        body = ("        var rec = record.load({ type: 'customer', id: 1 });\n"
                "        rec = somethingElse();\n"
                "        rec.setFieldValue('memo', 'x');")
        self.assertEqual(findings(check_source(ue(body)), rule="ST010"), [])

    def test_tracking_is_per_function(self):
        src = (header("UserEventScript") + "define(['N/record'], function (record) {\n"
               "    function a() { var rec = record.load({ type: 'customer', id: 1 }); return rec; }\n"
               "    function b(rec) { rec.setFieldValue('memo', 'x'); }\n"
               "    function afterSubmit() { var rec = legacy(); rec.setFieldValue('memo', 'x'); }\n"
               "    return { afterSubmit: afterSubmit };\n});\n")
        self.assertEqual(findings(check_source(src), rule="ST010"), [])

    def test_runtime_and_file_objects(self):
        body = ("        var script = runtime.getCurrentScript();\n"
                "        var units = script.getRemainingUsage();\n"
                "        var p = script.getSetting('SCRIPT', 'custscript_a');\n"
                "        var role = runtime.getCurrentUser().getRole();\n"
                "        var f = file.load({ id: 10 });\n"
                "        var text = f.getValue();")
        hits = findings(check_source(ue(body)), rule="ST010")
        self.assertEqual([(h["name"], h["suggestion"]) for h in hits], [
            ("script.getSetting", "script.getParameter"),
            ("runtime.getCurrentUser().getRole", "runtime.getCurrentUser().role (property)"),
            ("f.getValue", "f.getContents"),
        ])
        by_name = {h["name"]: h["message"] for h in hits}
        self.assertIn("options object", by_name["script.getSetting"])
        self.assertIn("not a method call", by_name["runtime.getCurrentUser().getRole"])

    def test_awaited_promise_factory_is_tracked(self):
        src = (header("Suitelet") + "define(['N/record'], (record) => {\n"
               "    const onRequest = async () => {\n"
               "        const rec = await record.load.promise({ type: 'customer', id: 1 });\n"
               "        rec.setFieldValue('a', 1);\n"
               "        const pending = record.load.promise({ type: 'customer', id: 2 });\n"
               "        pending.setFieldValue('a', 1);\n"
               "    };\n    return { onRequest };\n});\n")
        hits = findings(check_source(src), rule="ST010")
        self.assertEqual([h["name"] for h in hits], ["rec.setFieldValue"])


class DynamicMode(unittest.TestCase):
    def test_dynamic_methods_on_standard_mode_record_warn(self):
        body = ("        var so = record.create({ type: record.Type.SALES_ORDER });\n"
                "        so.selectNewLine({ sublistId: 'item' });\n"
                "        so.setCurrentSublistValue({ sublistId: 'item', fieldId: 'item', value: 5 });\n"
                "        so.commitLine({ sublistId: 'item' });")
        result = check_source(ue(body))
        hits = findings(result, rule="ST011")
        self.assertEqual(len(hits), 1)
        self.assertEqual((hits[0]["status"], hits[0]["severity"], hits[0]["lines"]),
                         ("unverified", "warning", [8, 9, 10]))
        self.assertEqual(result["summary"]["exit_code"], 1)
        self.assertEqual(result["summary"]["warnings"], 1)

    def test_load_with_is_dynamic_false_warns(self):
        body = ("        var so = record.load({ type: 'salesorder', id: 1, isDynamic: false });\n"
                "        so.selectLine({ sublistId: 'item', line: 0 });")
        self.assertEqual(len(findings(check_source(ue(body)), rule="ST011")), 1)

    def test_is_dynamic_true_is_clean(self):
        body = ("        var so = record.load({ type: 'salesorder', id: 1, isDynamic: true });\n"
                "        so.selectLine({ sublistId: 'item', line: 0 });\n"
                "        so.commitLine({ sublistId: 'item' });")
        self.assertEqual(findings(check_source(ue(body))), [])

    def test_unknown_mode_is_not_judged(self):
        body = ("        var a = record.load(options);\n"
                "        a.selectLine({ sublistId: 'item', line: 0 });\n"
                "        var b = record.load({ type: 'salesorder', id: 1, isDynamic: flag });\n"
                "        b.selectLine({ sublistId: 'item', line: 0 });\n"
                "        context.newRecord.selectLine({ sublistId: 'item', line: 0 });")
        self.assertEqual(findings(check_source(ue(body)), rule="ST011"), [])

    def test_standard_mode_methods_do_not_warn(self):
        body = ("        var so = record.create({ type: 'salesorder' });\n"
                "        so.setSublistValue({ sublistId: 'item', fieldId: 'item', line: 0, value: 5 });\n"
                "        so.insertLine({ sublistId: 'item', line: 0 });")
        self.assertEqual(findings(check_source(ue(body))), [])


class ContextRecordNames(unittest.TestCase):
    """The names newRecord, oldRecord and currentRecord start tracking only in documented cases."""

    def clean(self, body):
        result = check_source(ue(body, deps="'N/record', 'N/task'", params="record, task"))
        self.assertEqual(findings(result, rule="ST010"), [], body)
        self.assertEqual(result["summary"]["invalid"], 0, body)

    def test_variable_named_new_record_assigned_from_something_else_is_not_judged(self):
        self.clean("        const newRecord = JSON.parse('{}');\n        newRecord.getId();")

    def test_variable_named_old_record_assigned_from_another_factory_is_not_judged(self):
        self.clean("        const oldRecord = task.create({ taskType: task.TaskType.MAP_REDUCE });\n"
                   "        oldRecord.submit();")

    def test_property_named_new_record_on_a_local_object_is_not_judged(self):
        self.clean("        const payload = { newRecord: { submit: () => 1 } };\n"
                   "        payload.newRecord.submit();")

    def test_property_on_something_that_is_not_a_parameter_is_not_judged(self):
        self.clean("        var holder = buildHolder();\n"
                   "        holder.oldRecord.getFieldValue('memo');\n"
                   "        state.currentRecord.getFieldValue('memo');\n"
                   "        this.newRecord.setFieldValue('memo', 'x');")

    def test_reassigned_parameter_is_not_a_context_object(self):
        self.clean("        context = { newRecord: makeFake() };\n"
                   "        context.newRecord.setFieldValue('memo', 'x');")

    def test_declared_but_never_assigned_variable_is_not_judged(self):
        self.clean("        var newRecord;\n        newRecord.setFieldValue('memo', 'x');")

    def test_destructuring_from_a_non_parameter_is_not_judged(self):
        self.clean("        const { newRecord } = JSON.parse('{}');\n"
                   "        newRecord.setFieldValue('memo', 'x');\n"
                   "        const holder = makeHolder();\n"
                   "        const { oldRecord } = holder;\n"
                   "        oldRecord.getFieldValue('memo');")

    def test_property_of_a_parameter_is_still_tracked_in_a_nested_callback(self):
        body = ("        [1, 2].forEach(function (n) {\n"
                "            context.newRecord.setFieldValue('memo', n);\n"
                "        });")
        hits = findings(check_source(ue(body)), rule="ST010")
        self.assertEqual([h["name"] for h in hits], ["context.newRecord.setFieldValue"])

    def test_destructuring_from_a_parameter_is_tracked_with_rename(self):
        body = ("        const { newRecord, oldRecord: before, type } = context;\n"
                "        newRecord.setFieldValue('memo', type);\n"
                "        before.getFieldValue('memo');\n"
                "        type.getFieldValue('memo');")
        hits = findings(check_source(ue(body)), rule="ST010")
        self.assertEqual([(h["name"], h["suggestion"]) for h in hits], [
            ("newRecord.setFieldValue", "newRecord.setValue"),
            ("before.getFieldValue", "before.getValue"),
        ])

    def test_parameter_named_new_record_is_tracked(self):
        src = (header("UserEventScript") + "define([], function () {\n"
               "    function stamp(newRecord, label) { newRecord.setFieldValue('memo', label); }\n"
               "    function afterSubmit(context) { stamp(context.newRecord, 'x'); }\n"
               "    return { afterSubmit: afterSubmit };\n});\n")
        hits = findings(check_source(src), rule="ST010")
        self.assertEqual([(h["status"], h["name"]) for h in hits], [("invalid", "newRecord.setFieldValue")])

    def test_move_line_is_a_cataloged_record_method(self):
        body = ("        var rec = record.load({ type: 'salesorder', id: 1 });\n"
                "        rec.moveLine({ sublistId: 'item', from: 1, to: 2 });")
        result = check_source(ue(body))
        self.assertEqual(findings(result), [])
        self.assertIn("rec.moveLine", [i["name"] for i in inventory(result, "object member")])


if __name__ == "__main__":
    unittest.main()
