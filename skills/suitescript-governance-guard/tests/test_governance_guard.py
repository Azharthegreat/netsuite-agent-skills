"""Tests for scripts/governance_guard.py.

Run from the skill folder:

    python -B -m unittest discover -s tests -v
"""

import copy
import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
FIXTURES = ROOT / "fixtures"
SCRIPT = SCRIPTS / "governance_guard.py"

sys.path.insert(0, str(SCRIPTS))
import governance_guard as gg  # noqa: E402

COSTS = gg.load_table(SCRIPTS / "costs.json", "costs")
LIMITS = gg.load_table(SCRIPTS / "limits.json", "limits")

UE_HEAD = "/**\n * @NApiVersion 2.1\n * @NScriptType UserEventScript\n */\n"
SCHED_HEAD = "/**\n * @NApiVersion 2.1\n * @NScriptType ScheduledScript\n */\n"


def analyze(files, rows=None, target=None, **kw):
    """Write the given {name: source} files to a temp folder and analyse it."""
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        for name, source in files.items():
            path = base / name
            path.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(source, bytes):
                path.write_bytes(source)
            else:
                path.write_bytes(source.encode("utf-8"))
        return gg.analyze_path(str(base / target) if target else str(base), rows, **kw)


def entry(result, name, file=None):
    for f in result["files"]:
        if file and f["file"] != file:
            continue
        for e in f["entry_points"]:
            if e["name"] == name:
                return e
    raise AssertionError("entry point %s not found" % name)


def findings(result, code=None):
    out = [fd for f in result["files"] for fd in f["findings"]]
    return [fd for fd in out if code is None or fd["code"] == code]


def calls(e):
    return [(c["line"], c["call"], c["units"], c["counted_as"]) for c in e["contributors"]]


def run_cli(*args):
    proc = subprocess.run([sys.executable, "-B", str(SCRIPT)] + [str(a) for a in args],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return proc.returncode, proc.stdout.decode("utf-8", "replace"), proc.stderr.decode("utf-8", "replace")


def ctx_of(source):
    return gg.FileCtx(Path("sample.js"), "sample.js", source.replace("\r\n", "\n"), COSTS)


class MaskingTests(unittest.TestCase):
    def test_mask_keeps_length_and_lines(self):
        src = "var a = 'x//y'; // record.load()\n/* record.save()\n */ var b = `t ${a} u`;\nvar r = /a\\/b[/]c/g;\n"
        masked = gg.mask_source(src)
        self.assertEqual(len(masked), len(src))
        self.assertEqual(masked.count("\n"), src.count("\n"))
        self.assertNotIn("record", masked)
        self.assertNotIn("x//y", masked)
        self.assertIn("var b =", masked)

    def test_division_is_not_a_regex(self):
        masked = gg.mask_source("var x = total / count; var y = record.load(z) / 2;\n")
        self.assertIn("record.load(z)", masked)
        self.assertIn("count", masked)

    def test_priced_call_in_comment_or_string_is_not_counted(self):
        src = UE_HEAD + """define(['N/record', 'N/log'], function (record, log) {
    function afterSubmit(context) {
        // record.load({ type: 'salesorder', id: 1 });
        /* record.load({ type: 'salesorder', id: 2 });
           rec.save(); */
        var note = "record.load({ type: 'salesorder', id: 3 })";
        var tpl = `record.submitFields(${note})`;
        var pattern = /record\\.load\\(/;
        log.debug({ title: 'record.load({})', details: note + tpl + pattern });
        record.load({ type: 'salesorder', id: context.newRecord.id });
    }
    return { afterSubmit: afterSubmit };
});
"""
        e = entry(analyze({"ue.js": src}), "afterSubmit")
        self.assertEqual(calls(e), [(14, "record.load", 10, "fixed")])
        self.assertEqual(e["verdict"], "PASS")


class AliasTests(unittest.TestCase):
    BODY = """{
    function afterSubmit(context) {
        r.load({ type: 'salesorder', id: 1 });
        s.lookupFields({ type: 'customer', id: 2, columns: ['email'] });
    }
    return { afterSubmit: afterSubmit };
});
"""

    def test_define_function_form(self):
        src = UE_HEAD + "define(['N/record', 'N/search'], function (r, s) " + self.BODY
        e = entry(analyze({"a.js": src}), "afterSubmit")
        self.assertEqual([(c[1], c[2]) for c in calls(e)], [("record.load", 10), ("search.lookupFields", 1)])

    def test_define_arrow_form(self):
        src = UE_HEAD + "define(['N/record', 'N/search'], (r, s) => " + self.BODY
        e = entry(analyze({"a.js": src}), "afterSubmit")
        self.assertEqual(e["fixed_units"], 11)

    def test_named_module_and_single_arrow_param(self):
        src = UE_HEAD + """define('my/module', ['N/record'], r => {
    const afterSubmit = () => { r.load({ type: 'invoice', id: 1 }); };
    return { afterSubmit };
});
"""
        self.assertEqual(entry(analyze({"a.js": src}), "afterSubmit")["fixed_units"], 10)

    def test_require_array_form(self):
        ctx = ctx_of("require(['N/record', 'N/search'], function (r, s) {\n    r.load({ type: 'salesorder', id: 1 });\n});\n")
        self.assertEqual(ctx.aliases, {"r": "N/record", "s": "N/search"})
        self.assertTrue(ctx.is_suitescript2)

    def test_require_inside_define(self):
        src = UE_HEAD + """define(function (require) {
    var rec = require('N/record');
    function beforeSubmit(context) {
        rec.submitFields({ type: 'customrecord_flag', id: 5, values: { name: 'x' } });
    }
    return { beforeSubmit: beforeSubmit };
});
"""
        e = entry(analyze({"a.js": src}), "beforeSubmit")
        self.assertEqual(calls(e), [(8, "record.submitFields", 2, "fixed")])

    def test_unrelated_object_with_same_method_name_is_not_priced(self):
        src = UE_HEAD + """define(['N/record'], function (record) {
    function afterSubmit(context) {
        var cache = {};
        cache.load({ type: 'salesorder' });
        other.record.load({ type: 'salesorder' });
    }
    return { afterSubmit: afterSubmit };
});
"""
        self.assertEqual(entry(analyze({"a.js": src}), "afterSubmit")["contributors"], [])


class EntryPointTests(unittest.TestCase):
    def _script(self, script_type, returned, body="record.load({ type: 'salesorder', id: 1 });"):
        return ("/**\n * @NApiVersion 2.x\n * @NScriptType %s\n */\n"
                "define(['N/record'], function (record) {\n"
                "    function work(ctx) { %s }\n"
                "    return %s;\n});\n") % (script_type, body, returned)

    def test_user_event(self):
        r = analyze({"a.js": self._script("UserEventScript", "{ beforeLoad: work, beforeSubmit: work, afterSubmit: work }")})
        self.assertEqual([e["name"] for e in r["files"][0]["entry_points"]],
                         ["beforeLoad", "beforeSubmit", "afterSubmit"])
        self.assertTrue(all(e["limit"] == 1000 for e in r["files"][0]["entry_points"]))

    def test_suitelet_inline_function(self):
        src = ("/**\n * @NApiVersion 2.1\n * @NScriptType Suitelet\n */\n"
               "define(['N/record'], function (record) {\n"
               "    return {\n        onRequest: function (context) {\n"
               "            record.create({ type: 'customrecord_req' }).save();\n        }\n    };\n});\n")
        e = entry(analyze({"sl.js": src}), "onRequest")
        self.assertEqual(e["limit"], 1000)
        self.assertEqual(e["fixed_units"], 6)

    def test_restlet_quoted_and_shorthand_keys(self):
        src = ("/**\n * @NApiVersion 2.1\n * @NScriptType Restlet\n */\n"
               "define(['N/record'], (record) => {\n"
               "    const get = (params) => record.load({ type: 'customer', id: params.id });\n"
               "    const post = (body) => { record.create({ type: 'salesorder' }); };\n"
               "    function remove(params) { record.delete({ type: 'customer', id: params.id }); }\n"
               "    return { get, post, 'delete': remove, put(body) { return body; } };\n});\n")
        r = analyze({"rl.js": src})
        self.assertEqual(entry(r, "get")["limit"], 5000)
        self.assertEqual(entry(r, "get")["fixed_units"], 5)
        self.assertEqual(entry(r, "post")["fixed_units"], 10)
        self.assertEqual(entry(r, "delete")["fixed_units"], 10)
        self.assertEqual(entry(r, "put")["fixed_units"], 0)

    def test_scheduled(self):
        e = entry(analyze({"a.js": self._script("ScheduledScript", "{ execute: work }")}), "execute")
        self.assertEqual(e["limit"], 10000)

    def test_map_reduce_stage_limits(self):
        r = analyze({"mr_sync.js": (FIXTURES / "mr_sync.js").read_bytes()})
        got = {e["name"]: (e["limit"], e["fixed_units"]) for e in r["files"][0]["entry_points"]}
        self.assertEqual(got, {"getInputData": (10000, 0), "map": (1000, 15), "reduce": (5000, 6),
                               "summarize": (10000, 20)})
        self.assertEqual(r["summary"]["verdict"], "PASS")

    def test_exports_object_variable(self):
        src = UE_HEAD + """define(['N/record'], function (record) {
    var exports = {};
    exports.afterSubmit = function (context) {
        record.load({ type: 'salesorder', id: 1 });
    };
    function beforeLoad(context) { record.load({ type: 'customer', id: 1 }); }
    exports.beforeLoad = beforeLoad;
    return exports;
});
"""
        r = analyze({"a.js": src})
        self.assertEqual(entry(r, "afterSubmit")["fixed_units"], 10)
        self.assertEqual(entry(r, "beforeLoad")["fixed_units"], 5)

    def test_amd_exports_dependency(self):
        src = ("/**\n * @NApiVersion 2.1\n * @NScriptType Suitelet\n */\n"
               "define([\"require\", \"exports\", \"N/record\"], function (require, exports, record) {\n"
               "    \"use strict\";\n"
               "    exports.onRequest = void 0;\n"
               "    const loadAll = (ids) => ids.map((id) => record.load({ type: record.Type.CUSTOMER, id }));\n"
               "    const onRequest = (context) => {\n"
               "        (function () { record.create({ type: record.Type.TASK }).save(); })();\n"
               "        loadAll([1, 2]);\n"
               "    };\n"
               "    exports.onRequest = onRequest;\n});\n")
        e = entry(analyze({"sl.js": src}, 50), "onRequest")
        self.assertEqual((e["fixed_units"], e["per_iteration_units"]), (15, 5))
        self.assertEqual(e["max_safe_iterations"], 197)
        self.assertEqual(e["verdict"], "PASS")

    def test_non_entry_export_is_not_budgeted(self):
        r = analyze({"a.js": self._script("UserEventScript", "{ afterSubmit: work, helperForTests: work }")})
        self.assertEqual([e["name"] for e in r["files"][0]["entry_points"]], ["afterSubmit"])
        self.assertTrue(any("helperForTests" in n for n in r["files"][0]["notes"]))

    def test_unknown_script_type_is_warn(self):
        r = analyze({"a.js": self._script("SomeFutureScript", "{ run: work }")})
        e = entry(r, "run")
        self.assertIsNone(e["limit"])
        self.assertEqual(e["verdict"], "WARN")

    def test_declared_type_without_entry_points_is_warn(self):
        src = UE_HEAD + "define(['N/record'], function (record) {\n    return makeHandlers(record);\n});\n"
        r = analyze({"a.js": src})
        self.assertEqual(r["summary"]["verdict"], "WARN")
        self.assertEqual(r["summary"]["files_not_analysed"], 1)


class LoopTests(unittest.TestCase):
    def _per_iteration(self, loop_code):
        src = UE_HEAD + ("define(['N/record', 'N/search'], function (record, search) {\n"
                         "    function afterSubmit(context) {\n"
                         "        var ids = [1, 2, 3];\n"
                         "        var i = 0;\n"
                         "%s\n"
                         "    }\n"
                         "    return { afterSubmit: afterSubmit };\n});\n") % loop_code
        return entry(analyze({"a.js": src}), "afterSubmit")

    CALL = "record.submitFields({ type: 'customrecord_x', id: ids[i], values: { name: 'a' } });"

    def test_for(self):
        e = self._per_iteration("        for (i = 0; i < ids.length; i++) { %s }" % self.CALL)
        self.assertEqual((e["fixed_units"], e["per_iteration_units"]), (0, 2))

    def test_for_without_braces(self):
        e = self._per_iteration("        for (i = 0; i < ids.length; i++)\n            %s\n        record.load({ type: 'customer', id: 1 });" % self.CALL)
        self.assertEqual((e["fixed_units"], e["per_iteration_units"]), (5, 2))

    def test_for_init_runs_once(self):
        e = self._per_iteration("        for (var rec = record.load({ type: 'customer', id: 1 }); i < 3; i++) { %s }" % self.CALL)
        self.assertEqual((e["fixed_units"], e["per_iteration_units"]), (5, 2))

    def test_for_of_and_for_in(self):
        e = self._per_iteration("        for (const id of ids) { %s }\n        for (var k in ids) { %s }" % (self.CALL, self.CALL))
        self.assertEqual((e["fixed_units"], e["per_iteration_units"]), (0, 4))

    def test_while_and_do_while(self):
        e = self._per_iteration("        while (i < ids.length) { %s i++; }\n        do { %s i--; } while (i > 0);\n        %s"
                                % (self.CALL, self.CALL, self.CALL))
        self.assertEqual((e["fixed_units"], e["per_iteration_units"]), (2, 4))

    def test_foreach_and_arrow_callbacks(self):
        e = self._per_iteration("        ids.forEach(function (id) { %s });\n        ids.map((id) => record.load({ type: 'customer', id: id }));"
                                % self.CALL)
        self.assertEqual((e["fixed_units"], e["per_iteration_units"]), (0, 7))

    def test_resultset_each_callback(self):
        e = self._per_iteration(
            "        search.create({ type: 'customer', columns: ['email'] }).run().each(function (result) {\n"
            "            record.submitFields({ type: 'customer', id: result.id, values: { comments: 'x' } });\n"
            "            return true;\n"
            "        });")
        self.assertEqual(calls(e), [(9, "ResultSet.each", 10, "fixed"), (10, "record.submitFields", 5, "per_iteration")])

    def test_resultset_variable_and_named_callback(self):
        e = self._per_iteration(
            "        var rs = search.load({ id: 'customsearch_open' }).run();\n"
            "        function handle(result) { record.delete({ type: 'customrecord_tmp', id: result.id }); return true; }\n"
            "        rs.each(handle);")
        self.assertEqual(sorted(calls(e)), [(9, "search.load", 5, "fixed"),
                                            (10, "record.delete", 4, "per_iteration"),
                                            (11, "ResultSet.each", 10, "fixed")])

    def test_each_on_non_search_receiver_is_not_priced(self):
        e = self._per_iteration("        ids.each(function (id) { return id; });\n        _.each(ids, function (id) { return id; });")
        self.assertEqual(e["contributors"], [])

    def test_nested_loops_are_never_pass(self):
        e = self._per_iteration(
            "        for (i = 0; i < ids.length; i++) {\n"
            "            ids.forEach(function (id) {\n"
            "                record.submitFields({ type: 'customrecord_x', id: id, values: { name: 'a' } });\n"
            "            });\n"
            "        }")
        self.assertEqual(e["nested_units"], 2)
        self.assertEqual(e["per_iteration_units"], 0)
        self.assertEqual(e["contributors"][0]["counted_as"], "nested")
        self.assertEqual(e["contributors"][0]["loop_depth"], 2)
        self.assertNotEqual(e["verdict"], "PASS")
        self.assertTrue(any("nested" in reason for reason in e["reasons"]))

    def test_nested_loop_without_governed_calls_can_pass(self):
        e = self._per_iteration(
            "        for (i = 0; i < ids.length; i++) {\n"
            "            ids.forEach(function (id) { i += id; });\n"
            "        }")
        self.assertEqual(e["verdict"], "PASS")


class HelperTests(unittest.TestCase):
    def test_cost_propagates_through_local_helper_in_loop(self):
        src = UE_HEAD + """define(['N/record'], function (record) {
    function stamp(id) {
        var rec = record.load({ type: 'customrecord_audit', id: id });
        rec.setValue({ fieldId: 'name', value: touch(id) });
        rec.save();
    }
    var touch = function (id) {
        record.submitFields({ type: 'customer', id: id, values: { comments: 'seen' } });
        return id;
    };
    function afterSubmit(context) {
        var n = context.newRecord.getLineCount({ sublistId: 'item' });
        stamp(0);
        for (var i = 0; i < n; i++) {
            stamp(i);
        }
    }
    return { afterSubmit: afterSubmit };
});
"""
        e = entry(analyze({"a.js": src}), "afterSubmit")
        self.assertEqual((e["fixed_units"], e["per_iteration_units"]), (11, 11))
        deep = [c for c in e["contributors"] if c["call"] == "record.submitFields" and c["counted_as"] == "per_iteration"]
        self.assertEqual(deep[0]["via"], ["stamp", "touch"])
        self.assertEqual(deep[0]["line"], 12)

    def test_recursion_is_guarded_and_warns(self):
        src = UE_HEAD + """define(['N/record'], function (record) {
    function walk(id) {
        record.load({ type: 'customer', id: id });
        if (id > 0) { walk(id - 1); }
    }
    function afterSubmit(context) { walk(3); }
    return { afterSubmit: afterSubmit };
});
"""
        e = entry(analyze({"a.js": src}), "afterSubmit")
        self.assertEqual(e["fixed_units"], 5)
        self.assertEqual(e["verdict"], "WARN")
        self.assertTrue(any("recursive" in r for r in e["reasons"]))

    def test_object_method_helper(self):
        src = UE_HEAD + """define(['N/record'], function (record) {
    var helpers = {
        fetchItem: function (id) { return record.load({ type: 'inventoryitem', id: id }); }
    };
    function afterSubmit(context) {
        [1, 2].forEach(function (id) { helpers.fetchItem(id); });
    }
    return { afterSubmit: afterSubmit };
});
"""
        e = entry(analyze({"a.js": src}), "afterSubmit")
        self.assertEqual(e["per_iteration_units"], 5)


class RecordClassTests(unittest.TestCase):
    def _entry(self, body):
        src = UE_HEAD + ("define(['N/record'], function (record) {\n"
                         "    var AUDIT_TYPE = 'customrecord_audit';\n"
                         "    function afterSubmit(context) {\n%s\n    }\n"
                         "    return { afterSubmit: afterSubmit };\n});\n") % body
        return entry(analyze({"a.js": src}), "afterSubmit")

    def test_transaction_custom_other_rates(self):
        e = self._entry("        record.load({ type: record.Type.SALES_ORDER, id: 1 });\n"
                        "        record.load({ type: 'customrecord_thing', id: 2 });\n"
                        "        record.load({ type: record.Type.INVENTORY_ITEM, id: 3 });\n"
                        "        record.load({ type: 'salesorder', id: 4, isDynamic: true });")
        self.assertEqual([c["units"] for c in e["contributors"]], [10, 2, 5, 10])
        self.assertEqual(e["verdict"], "PASS")

    def test_variable_type_is_assumed_at_transaction_rate(self):
        e = self._entry("        var t = context.newRecord.type;\n"
                        "        record.load({ type: t, id: 1 });\n"
                        "        record.load({ type: context.newRecord.type, id: 1 });")
        self.assertEqual([c["units"] for c in e["contributors"]], [10, 10])
        self.assertTrue(all("assumed" in c["flags"] for c in e["contributors"]))
        self.assertIn("ASSUMED", e["contributors"][0]["detail"])
        self.assertEqual(e["verdict"], "WARN")

    def test_string_constant_is_resolved(self):
        e = self._entry("        record.submitFields({ type: AUDIT_TYPE, id: 1, values: { name: 'x' } });")
        self.assertEqual(e["contributors"][0]["units"], 2)
        self.assertEqual(e["contributors"][0]["flags"], [])

    def test_object_constant_is_resolved_but_unrelated_property_is_not(self):
        src = UE_HEAD + """define(['N/record'], function (record) {
    const TYPES = { LOG: 'customrecord_job_log', ORDER: 'salesorder' };
    function afterSubmit(context) {
        record.load({ type: 'customer', id: 1 });
        record.load({ type: TYPES.LOG, id: 2 });
        record.load({ type: context.newRecord.type, id: 3 });
        record.load({ type: params.type, id: 4 });
    }
    return { afterSubmit: afterSubmit };
});
"""
        e = entry(analyze({"a.js": src}), "afterSubmit")
        self.assertEqual([(c["units"], c["flags"]) for c in e["contributors"]],
                         [(5, []), (2, []), (10, ["assumed"]), (10, ["assumed"])])

    def test_parameter_shadows_constant_and_record_variable(self):
        src = UE_HEAD + """define(['N/record'], function (record) {
    var type = 'customrecord_cheap';
    var rec = record.load({ type: 'customrecord_cheap', id: 1 });
    function loadAny(type, id) {
        return record.load({ type: type, id: id });
    }
    function persist(rec) {
        rec.save();
    }
    function afterSubmit(context) {
        loadAny(context.newRecord.type, 1);
        persist(context.newRecord);
        [1].forEach(function (rec) { rec.save(); });
        record.load({ type: type, id: 2 });
    }
    return { afterSubmit: afterSubmit };
});
"""
        e = entry(analyze({"a.js": src}), "afterSubmit")
        got = sorted((c["line"], c["units"], "assumed" in c["flags"]) for c in e["contributors"])
        self.assertEqual(got, [(9, 10, True), (12, 20, True), (17, 20, True), (18, 2, False)])

    def test_unknown_literal_is_assumed(self):
        e = self._entry("        record.load({ type: 'somethingnew', id: 1 });")
        self.assertEqual(e["contributors"][0]["units"], 10)
        self.assertIn("assumed", e["contributors"][0]["flags"])

    def test_save_priced_by_class_of_assigned_record(self):
        e = self._entry("        var so = record.load({ type: 'salesorder', id: 1 });\n"
                        "        var cr = record.create({ type: 'customrecord_thing' });\n"
                        "        var it = record.copy({ type: 'inventoryitem', id: 3 });\n"
                        "        var inv = record.transform({ fromType: 'salesorder', fromId: 1, toType: 'invoice' });\n"
                        "        so.save(); cr.save(); it.save(); inv.save();")
        saves = [c["units"] for c in e["contributors"] if c["call"] == "Record.save"]
        self.assertEqual(saves, [20, 4, 10, 20])
        self.assertEqual(e["fixed_units"], 10 + 2 + 5 + 10 + 54)
        self.assertEqual(e["verdict"], "PASS")

    def test_save_on_unknown_receiver_is_assumed(self):
        e = self._entry("        context.newRecord.save();\n        var x = getRecord(); x.save();")
        self.assertEqual([c["units"] for c in e["contributors"]], [20, 20])
        self.assertTrue(all("assumed" in c["flags"] for c in e["contributors"]))
        self.assertEqual(e["verdict"], "WARN")

    def test_delete_attach_and_misc_modules(self):
        src = SCHED_HEAD + """define(['N/record', 'N/file', 'N/email', 'N/https', 'N/task', 'N/query', 'N/search'],
    function (record, file, email, https, task, query, search) {
    function execute(context) {
        record.delete({ type: 'customrecord_thing', id: 1 });
        record.attach({ record: { type: 'file', id: 1 }, to: { type: 'customer', id: 2 } });
        var f = file.load({ id: 10 });
        f.save();
        file.create({ name: 'a.txt', fileType: file.Type.PLAINTEXT, contents: 'x', folder: 1 }).save();
        file.delete({ id: 11 });
        email.send({ author: 1, recipients: [2], subject: 's', body: 'b' });
        https.post({ url: 'https://example.com/hook', body: '{}' });
        task.create({ taskType: task.TaskType.MAP_REDUCE, scriptId: 'customscript_x' }).submit();
        var csv = task.create({ taskType: task.TaskType.CSV_IMPORT });
        csv.submit();
        query.runSuiteQL({ query: 'SELECT id FROM customer' });
        var q = query.create({ type: query.Type.CUSTOMER });
        q.run();
        var paged = search.create({ type: 'customer' }).runPaged({ pageSize: 1000 });
        paged.fetch({ index: 0 });
        var s = search.create({ type: 'customer' });
        s.save();
        s.run().getRange({ start: 0, end: 100 });
    }
    return { execute: execute };
});
"""
        e = entry(analyze({"a.js": src}), "execute")
        got = [(c["call"], c["units"]) for c in e["contributors"]]
        self.assertEqual(got, [
            ("record.delete", 4), ("record.attach", 10), ("file.load", 10), ("File.save", 20),
            ("File.save", 20), ("file.delete", 20), ("email.send", 20), ("https.post", 10),
            ("Task.submit", 20), ("Task.submit", 100), ("query.runSuiteQL", 10), ("Query.run", 10),
            ("Search.runPaged", 5), ("PagedData.fetch", 5), ("Search.save", 5), ("ResultSet.getRange", 10),
        ])
        self.assertEqual(e["verdict"], "PASS")


class FixtureTests(unittest.TestCase):
    def test_fixture_totals_are_exact(self):
        r = gg.analyze_path(str(FIXTURES / "ue_so_lines.js"), 400)
        e = entry(r, "afterSubmit")
        self.assertEqual(e["fixed_units"], 30)
        self.assertEqual(e["per_iteration_units"], 8)
        self.assertEqual(e["nested_units"], 0)
        self.assertEqual(e["limit"], 1000)
        self.assertEqual(e["max_safe_iterations"], 121)
        self.assertEqual(e["projected_units"], 3230)
        self.assertEqual(e["verdict"], "FAIL")
        self.assertEqual(calls(e), [
            (20, "record.load", 10, "fixed"),
            (34, "record.load", 5, "per_iteration"),
            (38, "search.lookupFields", 1, "per_iteration"),
            (45, "record.submitFields", 2, "per_iteration"),
            (59, "Record.save", 20, "fixed"),
        ])
        self.assertEqual(r["summary"]["exit_code"], 2)

    def test_fixture_line_numbers_point_at_the_calls(self):
        lines = (FIXTURES / "ue_so_lines.js").read_text(encoding="utf-8").splitlines()
        e = entry(gg.analyze_path(str(FIXTURES / "ue_so_lines.js"), 400), "afterSubmit")
        for c in e["contributors"]:
            needle = "order.save" if c["call"] == "Record.save" else c["call"]
            self.assertIn(needle, lines[c["line"] - 1])

    def test_fixture_findings(self):
        r = gg.analyze_path(str(FIXTURES / "ue_so_lines.js"), 400)
        self.assertEqual([(f["code"], f["line"]) for f in findings(r)], [("GOV001", 34)])

    def test_fixture_at_default_rows(self):
        r = gg.analyze_path(str(FIXTURES / "ue_so_lines.js"))
        e = entry(r, "afterSubmit")
        self.assertTrue(r["assume_rows_is_default"])
        self.assertEqual(r["assume_rows"], 200)
        self.assertEqual(e["projected_units"], 1630)
        self.assertEqual(e["verdict"], "FAIL")

    def test_fixed_fixture_passes_with_lower_per_iteration(self):
        before = entry(gg.analyze_path(str(FIXTURES / "ue_so_lines.js")), "afterSubmit")
        r = gg.analyze_path(str(FIXTURES / "ue_so_lines_fixed.js"))
        after = entry(r, "afterSubmit")
        self.assertEqual(after["verdict"], "PASS")
        self.assertEqual(r["summary"]["exit_code"], 0)
        self.assertLess(after["per_iteration_units"], before["per_iteration_units"])
        self.assertEqual((after["fixed_units"], after["per_iteration_units"]), (41, 2))
        self.assertEqual(after["max_safe_iterations"], 479)
        self.assertEqual(findings(r), [])

    def test_fixed_fixture_warns_above_70_percent(self):
        e = entry(gg.analyze_path(str(FIXTURES / "ue_so_lines_fixed.js"), 400), "afterSubmit")
        self.assertEqual(e["projected_units"], 841)
        self.assertEqual(e["verdict"], "WARN")

    def test_map_reduce_fixture_finding(self):
        r = gg.analyze_path(str(FIXTURES / "mr_sync.js"))
        self.assertEqual([(f["code"], f["line"], f["entry_points"]) for f in findings(r)],
                         [("GOV002", 21, ["map"])])

    def test_sample_report_matches_current_output(self):
        r = gg.analyze_path(str(FIXTURES / "ue_so_lines.js"), 400)
        expected = (FIXTURES / "expected" / "GOVERNANCE.md").read_text(encoding="utf-8").replace("\r\n", "\n")
        self.assertEqual(gg.render_markdown(r), expected)

    def test_sample_json_matches_current_output(self):
        r = gg.analyze_path(str(FIXTURES / "ue_so_lines.js"), 400)
        expected = json.loads((FIXTURES / "expected" / "governance.json").read_text(encoding="utf-8"))
        self.assertEqual(json.loads(json.dumps(r)), expected)

    def test_report_is_headed_as_a_static_estimate(self):
        r = gg.analyze_path(str(FIXTURES / "ue_so_lines.js"), 400)
        self.assertEqual(r["notice"], "static estimate, verify in your account")
        head = "\n".join(gg.render_markdown(r).splitlines()[:4]).lower()
        self.assertIn("static estimate, verify in your account", head)


class CrossFileTests(unittest.TestCase):
    MAIN = UE_HEAD + """define(['N/record', './lib/pricing', '/SuiteScripts/shared/notify'], function (record, pricing, notify) {
    function afterSubmit(context) {
        var lines = [1, 2, 3];
        lines.forEach(function (line) {
            pricing.reprice(line);
        });
        notify.send(context.newRecord.id);
    }
    return { afterSubmit: afterSubmit };
});
"""
    LIB = """/**
 * @NApiVersion 2.1
 */
define(['N/record'], function (record) {
    function reprice(line) {
        record.submitFields({ type: 'customrecord_price', id: line, values: { name: 'p' } });
    }
    return { reprice: reprice };
});
"""

    def test_unresolved_call_forces_warn_and_is_listed(self):
        r = analyze({"ue.js": self.MAIN})
        e = entry(r, "afterSubmit")
        self.assertEqual(e["verdict"], "WARN")
        unresolved = [c for c in e["contributors"] if "unresolved" in c["flags"]]
        self.assertEqual([(c["line"], c["call"], c["units"]) for c in unresolved],
                         [(9, "pricing.reprice()", 0), (11, "notify.send()", 0)])
        self.assertIn("unresolved cross-file call, units not counted", unresolved[0]["detail"])
        self.assertIn("UNRESOLVED", gg.render_markdown(r))
        self.assertIn("| UNRESOLVED, not counted (inside a loop) |", gg.render_markdown(r))
        self.assertEqual(r["summary"]["exit_code"], 1)

    def test_relative_library_is_followed(self):
        r = analyze({"ue.js": self.MAIN, "lib/pricing.js": self.LIB})
        e = entry(r, "afterSubmit")
        self.assertEqual(e["per_iteration_units"], 2)
        counted = [c for c in e["contributors"] if c["units"]]
        self.assertEqual((counted[0]["file"], counted[0]["line"], counted[0]["via"]),
                         ("lib/pricing.js", 6, ["reprice"]))
        self.assertEqual(len([c for c in e["contributors"] if "unresolved" in c["flags"]]), 1)
        lib_report = [f for f in r["files"] if f["file"] == "lib/pricing.js"][0]
        self.assertEqual(lib_report["role"], "library")
        self.assertEqual(lib_report["entry_points"], [])

    def test_absolute_suitescripts_path_and_ignore_module(self):
        notify = "define(['N/email'], function (email) {\n    function send(id) { email.send({ author: 1, recipients: 2, subject: 's', body: 'b' }); }\n    return { send: send };\n});\n"
        r = analyze({"ue.js": self.MAIN, "lib/pricing.js": self.LIB, "shared/notify.js": notify})
        e = entry(r, "afterSubmit")
        self.assertEqual((e["fixed_units"], e["per_iteration_units"]), (20, 2))
        self.assertEqual(e["verdict"], "PASS")
        r2 = analyze({"ue.js": self.MAIN, "lib/pricing.js": self.LIB},
                     ignore_modules=["/SuiteScripts/shared/notify"])
        self.assertEqual(entry(r2, "afterSubmit")["verdict"], "PASS")

    def test_single_file_target_still_finds_sibling_library(self):
        r = analyze({"ue.js": self.MAIN, "lib/pricing.js": self.LIB}, target="ue.js")
        self.assertEqual(entry(r, "afterSubmit")["per_iteration_units"], 2)
        self.assertEqual(len(r["files"]), 1)

    def test_library_only_input_is_an_input_error(self):
        with self.assertRaises(gg.InputError):
            analyze({"lib/pricing.js": self.LIB})


class FindingTests(unittest.TestCase):
    def _result(self, head, entry_name, body, rows=None, modules="['N/record', 'N/search', 'N/https', 'N/runtime']",
                params="record, search, https, runtime"):
        src = head + ("define(%s, function (%s) {\n    function %s(context) {\n        var ids = [1, 2];\n%s\n    }\n"
                      "    return { %s: %s };\n});\n") % (modules, params, entry_name, body, entry_name, entry_name)
        return analyze({"a.js": src}, rows)

    def test_gov001_not_raised_outside_loop_or_when_record_is_written(self):
        r = self._result(UE_HEAD, "afterSubmit",
                         "        var a = record.load({ type: 'customer', id: 1 });\n        a.getValue('email');\n"
                         "        ids.forEach(function (id) {\n"
                         "            var b = record.load({ type: 'customer', id: id });\n"
                         "            b.getValue('email'); b.getSublistValue({ sublistId: 'addressbook', fieldId: 'city', line: 0 });\n"
                         "        });")
        self.assertEqual(findings(r, "GOV001"), [])

    def test_gov002_requires_no_sublist_work_and_few_sets(self):
        body = ("        var a = record.load({ type: 'customer', id: 1 });\n"
                "        a.setValue({ fieldId: 'comments', value: 'x' });\n        a.save();\n"
                "        var b = record.load({ type: 'salesorder', id: 2 });\n"
                "        b.setSublistValue({ sublistId: 'item', fieldId: 'rate', line: 0, value: 1 });\n        b.save();\n"
                "        var c = record.load({ type: 'customer', id: 3 });\n"
                "        c.setValue('a', 1); c.setValue('b', 1); c.setValue('c', 1); c.setValue('d', 1); c.save();")
        r = self._result(UE_HEAD, "afterSubmit", body)
        self.assertEqual([f["line"] for f in findings(r, "GOV002")], [8])

    def test_gov003_search_in_loop_once_per_chain(self):
        body = ("        ids.forEach(function (id) {\n"
                "            search.create({ type: 'customer', filters: [['internalid', 'is', id]] })\n"
                "                .run()\n"
                "                .each(function (r) { return true; });\n"
                "        });\n"
                "        search.create({ type: 'customer' }).run().each(function (r) { return true; });")
        r = self._result(UE_HEAD, "afterSubmit", body)
        self.assertEqual([f["line"] for f in findings(r, "GOV003")], [9])
        e = entry(r, "afterSubmit")
        self.assertEqual((e["fixed_units"], e["per_iteration_units"]), (10, 10))

    def test_gov003_not_raised_for_paging_loop_over_one_search(self):
        body = ("        var rs = search.create({ type: 'customer' }).run();\n"
                "        var start = 0; var rows;\n"
                "        do {\n"
                "            rows = rs.getRange({ start: start, end: start + 1000 });\n"
                "            start += 1000;\n"
                "        } while (rows.length === 1000);")
        r = self._result(UE_HEAD, "afterSubmit", body)
        self.assertEqual(findings(r, "GOV003"), [])
        e = entry(r, "afterSubmit")
        # one getRange call for each page of 1,000 rows, not one for each assumed row
        self.assertEqual((e["per_iteration_units"], e["per_page_units"]), (0, 10))
        self.assertEqual(e["page_costs"], [{"page_size": 1000, "units": 10, "pages": 1}])

    def test_gov004_http_in_loop(self):
        body = ("        https.get({ url: 'https://example.com/ping' });\n"
                "        for (var i = 0; i < ids.length; i++) {\n"
                "            https.post({ url: 'https://example.com/items', body: String(ids[i]) });\n"
                "        }")
        r = self._result(UE_HEAD, "afterSubmit", body)
        self.assertEqual([f["line"] for f in findings(r, "GOV004")], [10])

    def test_gov005_scheduled_loop_without_usage_check(self):
        body = ("        for (var i = 0; i < ids.length; i++) {\n"
                "            record.submitFields({ type: 'customer', id: ids[i], values: { comments: 'x' } });\n"
                "        }")
        r = self._result(SCHED_HEAD, "execute", body)
        self.assertEqual([f["line"] for f in findings(r, "GOV005")], [8])
        ue = self._result(UE_HEAD, "afterSubmit", body)
        self.assertEqual(findings(ue, "GOV005"), [])

    def test_gov005_not_raised_with_usage_check_or_free_loop(self):
        body = ("        var script = runtime.getCurrentScript();\n"
                "        for (var i = 0; i < ids.length; i++) {\n"
                "            if (script.getRemainingUsage() < 200) { break; }\n"
                "            record.submitFields({ type: 'customer', id: ids[i], values: { comments: 'x' } });\n"
                "        }\n"
                "        ids.forEach(function (id) { return id + 1; });")
        r = self._result(SCHED_HEAD, "execute", body)
        self.assertEqual(findings(r, "GOV005"), [])

    def test_gov006_depends_on_assumed_rows_and_states_verify(self):
        body = ("        search.create({ type: 'customer' }).run().each(function (r) { return true; });\n"
                "        var first = search.create({ type: 'customer' }).run().getRange({ start: 0, end: 1000 });")
        low = self._result(UE_HEAD, "afterSubmit", body, 500)
        self.assertEqual(findings(low, "GOV006"), [])
        mid = self._result(UE_HEAD, "afterSubmit", body, 2500)
        self.assertEqual([f["line"] for f in findings(mid, "GOV006")], [9])
        high = self._result(UE_HEAD, "afterSubmit", body, 5000)
        got = findings(high, "GOV006")
        self.assertEqual([f["line"] for f in got], [8, 9])
        self.assertIn("4,000", got[0]["message"])
        self.assertIn("1,000", got[1]["message"])
        self.assertTrue(all("verify" in f["message"] for f in got))

    def test_gov006_literal_range_over_cap(self):
        body = "        var all = search.create({ type: 'customer' }).run().getRange({ start: 0, end: 5000 });"
        r = self._result(UE_HEAD, "afterSubmit", body, 10)
        self.assertEqual(len(findings(r, "GOV006")), 1)


class TableTests(unittest.TestCase):
    def test_shipped_tables_are_complete(self):
        costs = json.loads((SCRIPTS / "costs.json").read_text(encoding="utf-8"))
        limits = json.loads((SCRIPTS / "limits.json").read_text(encoding="utf-8"))
        entries = list(costs["calls"].items()) + list(costs["methods"].items())
        entries += [("limits[%d]" % i, row) for i, row in enumerate(limits["limits"])]
        self.assertGreater(len(entries), 40)
        for name, e in entries:
            self.assertIn("units", e, name)
            self.assertTrue(e.get("source", "").strip(), name)
            self.assertRegex(e.get("checked", ""), r"^\d{4}-\d{2}-\d{2}$", name)
        for name, e in limits["result_caps"].items():
            self.assertIsInstance(e["rows"], int, name)
            self.assertTrue(e["source"].strip(), name)
            self.assertRegex(e["checked"], r"^\d{4}-\d{2}-\d{2}$", name)
        gg.validate_costs(costs)
        gg.validate_limits(limits)

    def test_starting_values(self):
        c = COSTS["calls"]
        m = COSTS["methods"]
        for name in ("load", "create", "copy", "transform", "submitFields"):
            self.assertEqual(c["N/record." + name]["units"], {"transaction": 10, "custom": 2, "other": 5})
        self.assertEqual(c["N/record.delete"]["units"], {"transaction": 20, "custom": 4, "other": 10})
        self.assertEqual(m["Record.save"]["units"], {"transaction": 20, "custom": 4, "other": 10})
        self.assertEqual(c["N/search.lookupFields"]["units"], 1)
        self.assertEqual((c["N/search.load"]["units"], m["Search.save"]["units"]), (5, 5))
        self.assertEqual((m["ResultSet.each"]["units"], m["ResultSet.getRange"]["units"]), (10, 10))
        self.assertEqual((m["Search.runPaged"]["units"], m["PagedData.fetch"]["units"]), (5, 5))
        self.assertEqual((c["N/query.runSuiteQL"]["units"], m["Query.run"]["units"]), (10, 10))
        self.assertEqual((c["N/https.post"]["units"], c["N/http.get"]["units"]), (10, 10))
        self.assertEqual(c["N/email.send"]["units"], 20)
        self.assertEqual((c["N/file.load"]["units"], m["File.save"]["units"], c["N/file.delete"]["units"]), (10, 20, 20))
        self.assertEqual(m["Task.submit"]["units"]["SCHEDULED_SCRIPT"], 20)
        self.assertEqual((c["N/record.attach"]["units"], c["N/record.detach"]["units"]), (10, 10))
        got = {(r["script_type"], tuple(r["entry_points"])[0]): r["units"] for r in LIMITS["limits"]}
        self.assertEqual(got[("UserEventScript", "beforeLoad")], 1000)
        self.assertEqual(got[("Restlet", "get")], 5000)
        self.assertEqual(got[("ScheduledScript", "execute")], 10000)
        self.assertEqual(got[("MapReduceScript", "map")], 1000)
        self.assertEqual(got[("MapReduceScript", "reduce")], 5000)

    def test_missing_field_fails_integrity(self):
        for field in ("units", "source", "checked"):
            broken = copy.deepcopy(COSTS)
            del broken["calls"]["N/record.load"][field]
            with self.assertRaises(gg.InputError):
                gg.validate_costs(broken)
            broken = copy.deepcopy(LIMITS)
            del broken["limits"][0][field]
            with self.assertRaises(gg.InputError):
                gg.validate_limits(broken)
        broken = copy.deepcopy(COSTS)
        broken["calls"]["N/record.load"]["checked"] = "yesterday"
        with self.assertRaises(gg.InputError):
            gg.validate_costs(broken)
        broken = copy.deepcopy(COSTS)
        del broken["methods"]["Record.save"]
        with self.assertRaises(gg.InputError):
            gg.validate_costs(broken)

    def test_edited_cost_table_changes_the_estimate(self):
        costs = copy.deepcopy(COSTS)
        costs["calls"]["N/search.lookupFields"]["units"] = 3
        r = gg.analyze_path(str(FIXTURES / "ue_so_lines.js"), 400, costs=costs)
        self.assertEqual(entry(r, "afterSubmit")["per_iteration_units"], 10)

    def test_cli_rejects_broken_costs_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            broken = copy.deepcopy(COSTS)
            del broken["calls"]["N/email.send"]["source"]
            path = Path(tmp) / "costs.json"
            path.write_text(json.dumps(broken), encoding="utf-8")
            code, out, err = run_cli(FIXTURES / "ue_so_lines.js", "--costs", path)
            self.assertEqual(code, 3)
            self.assertIn("N/email.send", err)
            self.assertNotIn("Traceback", err)
            path.write_text("{ not json", encoding="utf-8")
            code, out, err = run_cli(FIXTURES / "ue_so_lines.js", "--costs", path)
            self.assertEqual(code, 3)
            self.assertEqual(len(err.strip().splitlines()), 1)


class CliTests(unittest.TestCase):
    def test_exit_code_0_pass(self):
        code, out, err = run_cli(FIXTURES / "ue_so_lines_fixed.js")
        self.assertEqual(code, 0)
        self.assertIn("static estimate, verify in your account", out.lower())

    def test_exit_code_1_warn(self):
        code, out, err = run_cli(FIXTURES / "ue_so_lines_fixed.js", "--assume-rows", 400)
        self.assertEqual(code, 1)
        self.assertIn("WARN", out)

    def test_exit_code_2_fail(self):
        code, out, err = run_cli(FIXTURES / "ue_so_lines.js", "--assume-rows", 400)
        self.assertEqual(code, 2)
        self.assertIn("3,230", out)
        self.assertIn("| ue_so_lines.js | UserEventScript | afterSubmit | 1,000 | 30 | 8 | 121 | 3,230 | FAIL |", out)

    def test_folder_scan_uses_worst_verdict(self):
        code, out, err = run_cli(FIXTURES, "--assume-rows", 400, "--format", "json")
        self.assertEqual(code, 2)
        data = json.loads(out)
        self.assertEqual(data["summary"]["entry_points"], 6)
        self.assertEqual((data["summary"]["pass"], data["summary"]["warn"], data["summary"]["fail"]), (4, 1, 1))
        self.assertEqual([f["file"] for f in data["files"]],
                         ["mr_sync.js", "ue_so_lines.js", "ue_so_lines_fixed.js"])

    def test_help(self):
        code, out, err = run_cli("--help")
        self.assertEqual(code, 0)
        self.assertIn("--assume-rows", out)
        self.assertIn("Exit codes", out)

    def test_input_errors_exit_3_on_one_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "empty.js").write_bytes(b"")
            (base / "notes.txt").write_text("hello", encoding="utf-8")
            (base / "old.js").write_text("function afterSubmit(type) { nlapiLoadRecord('salesorder', 1); }\n", encoding="utf-8")
            (base / "emptydir").mkdir()
            cases = [
                [base / "missing.js"],
                [base / "empty.js"],
                [base / "notes.txt"],
                [base / "old.js"],
                [base / "emptydir"],
                [FIXTURES / "ue_so_lines.js", "--assume-rows", "0"],
                [FIXTURES / "ue_so_lines.js", "--assume-rows", "many"],
                [FIXTURES / "ue_so_lines.js", "--limits", base / "missing.json"],
                [FIXTURES / "ue_so_lines.js", "--format", "pdf"],
                [],
            ]
            for args in cases:
                code, out, err = run_cli(*args)
                self.assertEqual(code, 3, args)
                self.assertNotIn("Traceback", err, args)
                self.assertTrue(err.strip().splitlines()[-1].startswith("error:"), (args, err))

    def test_out_dir_gets_exactly_the_two_reports(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "reports" / "run1"
            code, out, err = run_cli(FIXTURES / "ue_so_lines.js", "--assume-rows", 400, "--out", out_dir)
            self.assertEqual(code, 2)
            self.assertEqual(sorted(p.name for p in out_dir.iterdir()), ["GOVERNANCE.md", "governance.json"])
            data = json.loads((out_dir / "governance.json").read_text(encoding="utf-8"))
            self.assertEqual(data["notice"], "static estimate, verify in your account")
            self.assertEqual(data["files"][0]["entry_points"][0]["projected_units"], 3230)
            md = (out_dir / "GOVERNANCE.md").read_text(encoding="utf-8")
            self.assertIn("static estimate, verify in your account", md.splitlines()[0])
            self.assertIn("afterSubmit: FAIL", out + md)

    def test_format_md_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, out, err = run_cli(FIXTURES / "mr_sync.js", "--out", tmp, "--format", "md")
            self.assertEqual(code, 0)
            self.assertEqual([p.name for p in Path(tmp).iterdir()], ["GOVERNANCE.md"])

    def test_scan_does_not_write_into_the_source_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "src"
            src.mkdir()
            (src / "ue.js").write_bytes((FIXTURES / "ue_so_lines.js").read_bytes())
            before = sorted(p.name for p in src.iterdir())
            run_cli(src)
            self.assertEqual(sorted(p.name for p in src.iterdir()), before)

    def test_windows_style_path(self):
        win = str(FIXTURES / "ue_so_lines_fixed.js").replace("/", "\\")
        code, out, err = run_cli(win)
        self.assertEqual(code, 0, err)

    def test_main_in_process_never_raises(self):
        buf_out, buf_err = io.StringIO(), io.StringIO()
        with redirect_stdout(buf_out), redirect_stderr(buf_err):
            code = gg.main([str(FIXTURES / "does_not_exist")])
        self.assertEqual(code, 3)
        self.assertTrue(buf_err.getvalue().startswith("error: path not found"))


class EncodingTests(unittest.TestCase):
    def test_crlf_input_gives_same_numbers_and_lines(self):
        lf = (FIXTURES / "ue_so_lines.js").read_bytes().replace(b"\r\n", b"\n")
        crlf = lf.replace(b"\n", b"\r\n")
        a = entry(analyze({"ue.js": lf}, 400), "afterSubmit")
        b = entry(analyze({"ue.js": crlf}, 400), "afterSubmit")
        self.assertEqual(calls(a), calls(b))
        self.assertEqual(b["projected_units"], 3230)

    def test_non_utf8_bytes_and_bom(self):
        src = (b"\xef\xbb\xbf" + UE_HEAD.encode("utf-8") +
               b"define(['N/record'], function (record) {\n"
               b"    // caf\xe9 \xff\xfe latin-1 bytes in a comment\n"
               b"    var label = 'na\xefve';\n"
               b"    function afterSubmit(context) {\n"
               b"        record.load({ type: 'salesorder', id: 1 });\n"
               b"    }\n"
               b"    return { afterSubmit: afterSubmit };\n});\n")
        e = entry(analyze({"ue.js": src}), "afterSubmit")
        self.assertEqual(calls(e), [(9, "record.load", 10, "fixed")])

    def test_unbalanced_source_does_not_crash(self):
        src = UE_HEAD + "define(['N/record'], function (record) {\n    function afterSubmit(context) {\n        record.load({ type: 'salesorder', id: 1 ;\n"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "broken.js"
            path.write_text(src, encoding="utf-8")
            code, out, err = run_cli(path)
            self.assertIn(code, (1, 3))
            self.assertNotIn("Traceback", err)

    def test_skips_minified_and_dependency_folders(self):
        r = analyze({
            "ue.js": (FIXTURES / "ue_so_lines_fixed.js").read_bytes(),
            "node_modules/pkg/index.js": UE_HEAD + "define([], function () { return { afterSubmit: function () {} }; });",
            "vendor.min.js": "define([],function(){return{}});",
        })
        self.assertEqual([f["file"] for f in r["files"]], ["ue.js"])


if __name__ == "__main__":
    unittest.main()
