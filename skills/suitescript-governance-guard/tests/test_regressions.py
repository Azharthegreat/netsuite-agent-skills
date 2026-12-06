"""Regression tests: one group for every defect found in review.

Run from the skill folder:

    python -B -m unittest discover -s tests -v
"""

import ast
import copy
import io
import json
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
FIXTURES = ROOT / "fixtures"

sys.path.insert(0, str(SCRIPTS))
import governance_guard as gg  # noqa: E402

COSTS = gg.load_table(SCRIPTS / "costs.json", "costs")
LIMITS = gg.load_table(SCRIPTS / "limits.json", "limits")


def head(script_type):
    return "/**\n * @NApiVersion 2.1\n * @NScriptType %s\n */\n" % script_type


UE = head("UserEventScript")
SCHED = head("ScheduledScript")


def analyze(files, rows=None, target=None, **kw):
    """Write the given {name: source} files to a temp folder and analyse it."""
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        for name, source in files.items():
            path = base / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(source if isinstance(source, bytes) else source.encode("utf-8"))
        return gg.analyze_path(str(base / target) if target else str(base), rows, **kw)


def entry(result, name, file=None):
    for f in result["files"]:
        if file and f["file"] != file:
            continue
        for e in f["entry_points"]:
            if e["name"] == name:
                return e
    raise AssertionError("entry point %s not found" % name)


def rows_of(e):
    return [(c["line"], c["call"], c["units"], c["counted_as"]) for c in e["contributors"]]


def findings(result, code):
    return [fd for f in result["files"] for fd in f["findings"] if fd["code"] == code]


def swap(text, old, new):
    """str.replace that fails loudly when the text to replace is not there."""
    if old not in text:
        raise AssertionError("text to replace not found: %r" % old[:60])
    return text.replace(old, new)


def run_main(*args):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = gg.main([str(a) for a in args])
    return code, out.getvalue(), err.getvalue()


class OutputOnOldPythonTests(unittest.TestCase):
    """--out must work on Python 3.8 and 3.9, where Path.write_text has no newline argument."""

    def test_out_does_not_need_write_text_newline(self):
        original = Path.write_text

        def write_text_38(self, data, encoding=None, errors=None):
            return original(self, data, encoding=encoding, errors=errors)

        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(Path, "write_text", write_text_38):
            code, out, err = run_main(FIXTURES / "ue_so_lines.js", "--assume-rows", 400, "--out", tmp)
            self.assertEqual(err, "")
            self.assertEqual(code, 2)
            for name in ("governance.json", "GOVERNANCE.md"):
                data = (Path(tmp) / name).read_bytes()
                self.assertGreater(len(data), 500, name)
                self.assertNotIn(b"\r", data, name)
            self.assertEqual(json.loads((Path(tmp) / "governance.json").read_bytes().decode("utf-8"))
                             ["files"][0]["entry_points"][0]["projected_units"], 3230)

    def test_script_avoids_apis_newer_than_python_38(self):
        source = (SCRIPTS / "governance_guard.py").read_text(encoding="utf-8")
        self.assertFalse("write_text(" in source, "write_text is used: its newline argument needs 3.10")
        for name in ("removeprefix", "removesuffix", "zip(strict", "math.lcm", "bit_count"):
            self.assertFalse(name in source, name + " needs a newer Python than 3.8")
        ast.parse(source, feature_version=(3, 8))       # raises SyntaxError on newer grammar


class ScopeResolutionTests(unittest.TestCase):
    SAME_NAME = UE + """define(['N/record'], (record) => {
    const beforeSubmit = (context) => {
        const process = (id) => { return id; };
        process(1);
    };
    const afterSubmit = (context) => {
        const n = context.newRecord.getLineCount({ sublistId: 'item' });
        const process = (id) => {
            const so = record.load({ type: record.Type.SALES_ORDER, id });
            so.save();
        };
        for (let i = 0; i < n; i++) { process(i); }
    };
    return { beforeSubmit, afterSubmit };
});
"""

    def test_same_name_inner_helpers_do_not_mix(self):
        r = analyze({"ue.js": self.SAME_NAME}, 300)
        before = entry(r, "beforeSubmit")
        after = entry(r, "afterSubmit")
        self.assertEqual((before["fixed_units"], before["per_iteration_units"], before["verdict"]), (0, 0, "PASS"))
        self.assertEqual(rows_of(after), [(13, "record.load", 10, "per_iteration"),
                                          (14, "Record.save", 20, "per_iteration")])
        self.assertEqual((after["per_iteration_units"], after["max_safe_iterations"]), (30, 33))
        self.assertEqual((after["projected_units"], after["verdict"]), (9000, "FAIL"))
        self.assertEqual(r["summary"]["exit_code"], 2)

    def test_inner_function_wins_over_module_level_one(self):
        src = UE + """define(['N/record'], function (record) {
    function work(id) { record.load({ type: 'salesorder', id: id }); }
    function beforeSubmit(context) {
        function work(id) { return id; }
        [1, 2].forEach(function (id) { work(id); });
    }
    function afterSubmit(context) {
        [1, 2].forEach(function (id) { work(id); });
    }
    return { beforeSubmit: beforeSubmit, afterSubmit: afterSubmit };
});
"""
        r = analyze({"ue.js": src})
        self.assertEqual(entry(r, "beforeSubmit")["per_iteration_units"], 0)
        self.assertEqual(entry(r, "afterSubmit")["per_iteration_units"], 10)

    def test_parameter_hides_a_function_of_the_same_name(self):
        src = UE + """define(['N/record'], function (record) {
    function save(id) { record.delete({ type: 'salesorder', id: id }); }
    function run(save) { save(1); }
    function afterSubmit(context) { run(function () {}); save(2); }
    return { afterSubmit: afterSubmit };
});
"""
        e = entry(analyze({"ue.js": src}), "afterSubmit")
        self.assertEqual(rows_of(e), [(6, "record.delete", 20, "fixed")])

    def test_this_call_goes_to_the_method_on_the_same_object(self):
        src = UE + """define(['N/record'], function (record) {
    var cheap = { step: function () { return 1; }, go: function () { this.step(); } };
    var costly = {
        step: function () { record.load({ type: 'salesorder', id: 1 }); },
        go: function () { this.step(); }
    };
    function beforeSubmit(context) { cheap.go(); }
    function afterSubmit(context) { costly.go(); }
    return { beforeSubmit: beforeSubmit, afterSubmit: afterSubmit };
});
"""
        r = analyze({"ue.js": src})
        self.assertEqual(entry(r, "beforeSubmit")["fixed_units"], 0)
        self.assertEqual(entry(r, "afterSubmit")["fixed_units"], 10)


class ShadowedAliasTests(unittest.TestCase):
    def test_save_on_parameter_named_like_the_module(self):
        src = UE + """define(['N/record'], (record) => {
    const touch = (record) => {
        record.setValue({ fieldId: 'memo', value: 'x' });
        record.save();
    };
    const afterSubmit = (context) => {
        const recs = context.recs;
        for (let i = 0; i < recs.length; i++) { touch(recs[i]); }
    };
    return { afterSubmit };
});
"""
        r = analyze({"ue.js": src}, 30)
        e = entry(r, "afterSubmit")
        self.assertEqual(rows_of(e), [(8, "Record.save", 20, "per_iteration")])
        self.assertEqual(e["contributors"][0]["flags"], ["assumed"])
        self.assertEqual((e["max_safe_iterations"], e["verdict"]), (50, "WARN"))
        self.assertEqual(r["summary"]["exit_code"], 1)

    def test_file_parameter_and_callback_parameter(self):
        src = UE + """define(['N/file', 'N/record'], (file, record) => {
    const store = (file) => { file.save(); };
    const afterSubmit = (context) => {
        store(context.file);
        context.recs.forEach((record) => { record.save(); });
    };
    return { afterSubmit };
});
"""
        e = entry(analyze({"ue.js": src}), "afterSubmit")
        self.assertEqual(rows_of(e), [(6, "Record.save", 20, "fixed"), (9, "Record.save", 20, "per_iteration")])
        self.assertTrue(all(c["flags"] == ["assumed"] for c in e["contributors"]))

    def test_block_scoped_name_does_not_hide_the_module_outside_its_block(self):
        src = SCHED + """define(['N/record', 'N/task'], (record, task) => {
    const execute = (context) => {
        for (const record of context.recs) {
            record.save();
        }
        const so = record.load({ type: 'salesorder', id: 1 });
        so.save();
        for (const task of context.tasks) { context.seen(task); }
        task.create({ taskType: task.TaskType.MAP_REDUCE, scriptId: 'customscript_x' }).submit();
    };
    return { execute };
});
"""
        e = entry(analyze({"s.js": src}), "execute")
        self.assertEqual(rows_of(e), [
            (8, "Record.save", 20, "per_iteration"),
            (10, "record.load", 10, "fixed"),
            (11, "Record.save", 20, "fixed"),
            (13, "Task.submit", 20, "fixed"),
        ])
        self.assertEqual([c["flags"] for c in e["contributors"]], [["assumed"], [], [], []])

    def test_module_call_through_a_hidden_name_is_priced_and_flagged(self):
        src = UE + """define(['N/record'], (record) => {
    const afterSubmit = (context) => {
        var record = context.pick();
        record.load({ type: 'customer', id: 1 });
    };
    return { afterSubmit };
});
"""
        e = entry(analyze({"ue.js": src}), "afterSubmit")
        self.assertEqual(rows_of(e), [(8, "record.load", 5, "fixed")])
        self.assertEqual(e["contributors"][0]["flags"], ["assumed"])
        self.assertIn("ASSUMED module call", e["contributors"][0]["detail"])
        self.assertEqual(e["verdict"], "WARN")

    def test_copied_alias_and_destructured_members_are_priced(self):
        src = UE + """define(['N/record', 'N/search'], (record, { lookupFields }) => {
    const { load, submitFields: submit } = record;
    const r = record;
    const touch = (record) => { const rec = record; rec.save(); };
    const afterSubmit = (context) => {
        context.lines.forEach((id) => {
            const so = load({ type: 'salesorder', id });
            so.save();
            submit({ type: 'customrecord_a', id, values: { name: 'x' } });
            lookupFields({ type: 'customer', id, columns: ['email'] });
            r.delete({ type: 'customer', id });
            touch(so);
        });
    };
    return { afterSubmit };
});
"""
        e = entry(analyze({"ue.js": src}, 10), "afterSubmit")
        self.assertEqual(rows_of(e), [
            (8, "Record.save", 20, "per_iteration"),
            (11, "record.load", 10, "per_iteration"),
            (12, "Record.save", 20, "per_iteration"),
            (13, "record.submitFields", 2, "per_iteration"),
            (14, "search.lookupFields", 1, "per_iteration"),
            (15, "record.delete", 10, "per_iteration"),
        ])
        self.assertEqual(e["contributors"][0]["flags"], ["assumed"])     # rec is a copy of a parameter


class PagingTests(unittest.TestCase):
    BEFORE = SCHED + """define(['N/record', 'N/search'], (record, search) => {
    const execute = (context) => {
        search.load({ id: 'customsearch_open_bills' }).run().each((result) => {
            record.submitFields({ type: 'customrecord_bill_flag', id: result.id, values: { name: 'x' } });
            return true;
        });
    };
    return { execute };
});
"""
    WRAP = SCHED + """define(['N/record', 'N/search'], (record, search) => {
    const execute = (context) => {
%s
    };
    return { execute };
});
"""
    WORK = ("            record.submitFields({ type: 'customrecord_bill_flag', id: id, "
            "values: { name: 'x' } });")

    def _pattern5(self):
        """The 'after' code block of pattern 5, exactly as printed in references/fix-patterns.md."""
        doc = (ROOT / "references" / "fix-patterns.md").read_text(encoding="utf-8").replace("\r\n", "\n")
        section = doc[doc.index("## 5. Paged search"):doc.index("## 6. ")]
        blocks = re.findall(r"```javascript\n(.*?)```", section, flags=re.S)
        self.assertEqual(len(blocks), 2)
        after = blocks[1]
        self.assertIn("// governed work for one row", after)
        return after.replace("// governed work for one row", self.WORK.strip())

    def test_printed_paged_search_pattern_does_not_look_like_a_regression(self):
        before = entry(analyze({"s.js": self.BEFORE}, 3000), "execute")
        self.assertEqual((before["fixed_units"], before["per_iteration_units"], before["projected_units"],
                          before["verdict"]), (15, 2, 6015, "PASS"))
        body = "\n".join("        " + line for line in self._pattern5().splitlines())
        r = analyze({"s.js": self.WRAP % body}, 3000)
        after = entry(r, "execute")
        self.assertEqual((after["fixed_units"], after["per_iteration_units"], after["nested_units"]), (10, 2, 0))
        self.assertEqual(after["page_costs"], [{"page_size": 1000, "units": 5, "pages": 3}])
        self.assertEqual(after["per_page_units"], 5)
        self.assertEqual((after["projected_units"], after["verdict"]), (6025, "PASS"))
        self.assertEqual(after["max_safe_iterations"], 4982)       # 10 + 2 x 4,982 + 5 x 5 = 9,999
        fetch = [c for c in after["contributors"] if c["call"] == "PagedData.fetch"][0]
        self.assertEqual((fetch["counted_as"], fetch["page_size"], fetch["flags"]), ("per_page", 1000, []))
        md = gg.render_markdown(r)
        self.assertIn("| 10 | 2 + 5 per page of 1,000 | 4,982 | 6,025 | PASS |", md)
        self.assertIn("- At 3,000 rows: 10 + 2 x 3,000 + 5 x 3 pages = 6,025 units", md)
        self.assertIn("| PagedData.fetch | 5 | per page of 1,000 | one page |", md)

    def test_row_work_inside_the_page_loop_is_per_iteration_not_nested(self):
        body = """        const paged = search.load({ id: 'customsearch_x' }).runPaged({ pageSize: 500 });
        paged.pageRanges.forEach((range) => {
            const page = paged.fetch({ index: range.index });
            page.data.forEach((result) => {
                const id = result.id;
%s
            });
        });""" % self.WORK
        e = entry(analyze({"s.js": self.WRAP % body}, 3000), "execute")
        self.assertEqual((e["fixed_units"], e["per_iteration_units"], e["nested_units"]), (10, 2, 0))
        self.assertEqual(e["page_costs"], [{"page_size": 500, "units": 5, "pages": 6}])
        self.assertEqual((e["projected_units"], e["verdict"]), (6040, "PASS"))

    def test_page_size_default_constant_and_unknown(self):
        loop = """        for (let i = 0; i < paged.pageRanges.length; i++) {
            const page = paged.fetch({ index: i });
        }"""
        default = entry(analyze({"s.js": self.WRAP % (
            "        const paged = search.load({ id: 'customsearch_x' }).runPaged();\n" + loop)}, 1000), "execute")
        self.assertEqual(default["page_costs"], [{"page_size": 50, "units": 5, "pages": 20}])
        self.assertEqual((default["projected_units"], default["verdict"]), (110, "PASS"))
        const = entry(analyze({"s.js": self.WRAP % (
            "        const PAGE = 200;\n"
            "        const paged = search.load({ id: 'customsearch_x' }).runPaged({ pageSize: PAGE });\n"
            + loop)}, 1000), "execute")
        self.assertEqual(const["page_costs"], [{"page_size": 200, "units": 5, "pages": 5}])
        unknown = entry(analyze({"s.js": self.WRAP % (
            "        const paged = search.load({ id: 'customsearch_x' }).runPaged({ pageSize: context.size });\n"
            + loop)}, 1000), "execute")
        self.assertEqual(unknown["page_costs"], [{"page_size": 50, "units": 5, "pages": 20}])
        self.assertEqual(unknown["verdict"], "WARN")
        fetch = [c for c in unknown["contributors"] if c["call"] == "PagedData.fetch"][0]
        self.assertEqual(fetch["flags"], ["assumed"])
        self.assertIn("ASSUMED page size 50", fetch["detail"])

    def test_getrange_paging_loop_is_per_page(self):
        body = """        var rs = search.create({ type: 'customer' }).run();
        var start = 0; var rows;
        do {
            rows = rs.getRange({ start: start, end: start + 1000 });
            start += 1000;
        } while (rows.length === 1000);"""
        e = entry(analyze({"s.js": self.WRAP % body}, 2500), "execute")
        self.assertEqual((e["fixed_units"], e["per_iteration_units"]), (0, 0))
        self.assertEqual(e["page_costs"], [{"page_size": 1000, "units": 10, "pages": 3}])
        self.assertEqual(e["projected_units"], 30)
        step = entry(analyze({"s.js": self.WRAP % body.replace("start + 1000", "start + step")}, 2500), "execute")
        self.assertEqual(step["page_costs"][0]["page_size"], 1000)
        self.assertEqual(step["verdict"], "WARN")      # step not readable: 1,000 assumed and flagged

    def test_search_made_inside_the_loop_stays_per_iteration(self):
        body = """        context.ids.forEach((id) => {
            const paged = search.create({ type: 'customer', filters: [['internalid', 'is', id]] }).runPaged();
            const page = paged.fetch({ index: 0 });
            const rs = search.create({ type: 'customer' }).run();
            const rows = rs.getRange({ start: id, end: id + 10 });
        });"""
        e = entry(analyze({"s.js": self.WRAP % body}, 100), "execute")
        self.assertEqual(e["page_costs"], [])
        self.assertEqual(e["per_iteration_units"], 20)       # runPaged 5, fetch 5, getRange 10

    def test_page_loop_inside_a_row_loop_is_nested(self):
        body = """        const paged = search.load({ id: 'customsearch_x' }).runPaged({ pageSize: 1000 });
        context.ids.forEach((id) => {
            paged.pageRanges.forEach((range) => { paged.fetch({ index: range.index }); });
        });"""
        e = entry(analyze({"s.js": self.WRAP % body}, 100), "execute")
        self.assertEqual((e["nested_units"], e["page_costs"], e["verdict"]), (5, [], "WARN"))

    def test_named_callback_on_page_ranges(self):
        src = SCHED + """define(['N/record', 'N/search'], (record, search) => {
    const execute = (context) => {
        const paged = search.load({ id: 'customsearch_x' }).runPaged({ pageSize: 1000 });
        const onPage = (range) => {
            paged.fetch({ index: range.index }).data.forEach((result) => {
                record.submitFields({ type: 'customrecord_a', id: result.id, values: { name: 'x' } });
            });
        };
        paged.pageRanges.forEach(onPage);
    };
    return { execute };
});
"""
        e = entry(analyze({"s.js": src}, 2000), "execute")
        self.assertEqual((e["fixed_units"], e["per_iteration_units"], e["nested_units"]), (10, 2, 0))
        self.assertEqual(e["page_costs"], [{"page_size": 1000, "units": 5, "pages": 2}])

    def test_max_safe_iterations_with_page_costs(self):
        costs = {1000: 5}

        def cost_at(n):
            return 10 + 2 * n + sum(u * (-(-n // size)) for size, u in costs.items())

        self.assertEqual(gg._largest_n(cost_at, 1000), 492)      # 10 + 984 + 5 = 999, and 493 gives 1,001
        self.assertEqual(gg._largest_n(lambda n: 2000 + n, 1000), 0)
        self.assertEqual(gg._largest_n(lambda n: 5 * (-(-n // 50)), 1000), 10000)


class UsageGuardTests(unittest.TestCase):
    GUARDED = SCHED + """define(['N/record', 'N/runtime', 'N/task', 'N/log'], (record, runtime, task, log) => {
    const reschedule = (nextIndex) => {
        const script = runtime.getCurrentScript();
        task.create({
            taskType: task.TaskType.SCHEDULED_SCRIPT,
            scriptId: script.id,
            deploymentId: script.deploymentId,
            params: { custscript_resume_index: nextIndex }
        }).submit();
    };
    const processRow = (id) => {
        record.submitFields({ type: record.Type.SALES_ORDER, id: id, values: { memo: 'x' } });
    };
    const execute = (context) => {
        const script = runtime.getCurrentScript();
        const ids = context.ids;
        for (let i = 0; i < ids.length; i++) {
            if (script.getRemainingUsage() < 130) {
                log.audit({ title: 'stopping early', details: 'next index ' + i });
                reschedule(i);
                break;
            }
            processRow(ids[i]);
        }
    };
    return { execute };
});
"""

    def test_reschedule_inside_the_guard_is_counted_once(self):
        r = analyze({"s.js": self.GUARDED}, 300)
        e = entry(r, "execute")
        self.assertEqual(rows_of(e), [(13, "Task.submit", 20, "fixed"),
                                      (16, "record.submitFields", 10, "per_iteration")])
        self.assertIn("runs once", e["contributors"][0]["detail"])
        self.assertEqual((e["fixed_units"], e["per_iteration_units"], e["projected_units"]), (20, 10, 3020))
        self.assertEqual(e["verdict"], "PASS")
        self.assertEqual(e["usage_guarded_loops"], [{"file": "s.js", "line": 21}])
        self.assertEqual(findings(r, "GOV005"), [])
        self.assertIn("- Usage guard: the loop at line 21 reads getRemainingUsage", gg.render_markdown(r))

    def test_same_call_outside_a_guard_is_charged_on_every_pass(self):
        src = swap(self.GUARDED, "if (script.getRemainingUsage() < 130) {", "if (ids[i] === 0) {")
        e = entry(analyze({"s.js": src}, 300), "execute")
        self.assertEqual((e["fixed_units"], e["per_iteration_units"]), (0, 30))
        self.assertEqual(e["usage_guarded_loops"], [])

    def test_guard_through_a_variable_and_with_return(self):
        src = swap(self.GUARDED, "            if (script.getRemainingUsage() < 130) {",
                   "            const left = script.getRemainingUsage();\n            if (left < 130) {")
        src = swap(src, "                break;", "                return;")
        e = entry(analyze({"s.js": src}, 300), "execute")
        self.assertEqual((e["fixed_units"], e["per_iteration_units"]), (20, 10))

    def test_guard_without_braces(self):
        src = swap(self.GUARDED, """            if (script.getRemainingUsage() < 130) {
                log.audit({ title: 'stopping early', details: 'next index ' + i });
                reschedule(i);
                break;
            }
""", "            if (script.getRemainingUsage() < 130) return reschedule(i);\n")
        e = entry(analyze({"s.js": src}, 300), "execute")
        self.assertEqual((e["fixed_units"], e["per_iteration_units"]), (20, 10))

    def test_block_that_does_not_leave_the_loop_is_not_a_guard(self):
        no_exit = swap(self.GUARDED, "                break;\n", "")
        e = entry(analyze({"s.js": no_exit}, 300), "execute")
        self.assertEqual((e["fixed_units"], e["per_iteration_units"]), (0, 30))
        in_callback = swap(self.GUARDED, "for (let i = 0; i < ids.length; i++) {", "ids.forEach((id, i) => {")
        in_callback = swap(in_callback, "                break;", "                return;")
        in_callback = swap(in_callback, "            processRow(ids[i]);\n        }",
                           "            processRow(ids[i]);\n        });")
        e = entry(analyze({"s.js": in_callback}, 300), "execute")
        self.assertEqual((e["fixed_units"], e["per_iteration_units"]), (0, 30))   # return only ends one pass
        in_switch = swap(self.GUARDED, "            if (script.getRemainingUsage() < 130) {",
                         "            switch (ids[i]) { case 1:\n            if (script.getRemainingUsage() < 130) {")
        in_switch = swap(in_switch, "            processRow(ids[i]);", "            }\n            processRow(ids[i]);")
        e = entry(analyze({"s.js": in_switch}, 300), "execute")
        self.assertEqual((e["fixed_units"], e["per_iteration_units"]), (0, 30))   # break leaves the switch


class ModuleResolutionTests(unittest.TestCase):
    LIB = "define([], () => {\n    const sync = (i) => i + 1;\n    return { sync };\n});\n"
    COSTLY = ("define(['N/record'], (record) => {\n"
              "    const sync = (i) => { record.load({ type: 'salesorder', id: i }); };\n"
              "    return { sync };\n});\n")

    def _main(self, dep):
        return UE + """define(['N/record', '%s'], (record, util) => {
    const afterSubmit = (context) => {
        for (let i = 0; i < 5; i++) { util.sync(i); }
    };
    return { afterSubmit };
});
""" % dep

    def _unresolved(self, e):
        return [c for c in e["contributors"] if "unresolved" in c["flags"]]

    def test_bundle_and_suiteapp_paths_are_never_bound_to_a_local_file(self):
        for dep in ("/SuiteBundles/Bundle 12345/vendor/util", "/SuiteApps/com.example.app/util",
                    "/.bundle/12345/util"):
            r = analyze({"ue_main.js": self._main(dep), "util.js": self.LIB, "vendor/util.js": self.LIB})
            e = entry(r, "afterSubmit")
            self.assertEqual(e["verdict"], "WARN", dep)
            self.assertEqual(len(self._unresolved(e)), 1, dep)
            self.assertIn("bundle or SuiteApp path", self._unresolved(e)[0]["detail"])
            self.assertEqual(r["summary"]["exit_code"], 1)
            notes = [n for f in r["files"] if f["file"] == "util.js" for n in f["notes"]]
            self.assertTrue(any("not called from a scanned entry point" in n for n in notes), dep)

    def test_bare_name_and_partial_suitescripts_path_are_unresolved(self):
        for dep in ("util", "lib/util", "/SuiteScripts/vendor/lib/util"):
            r = analyze({"ue_main.js": self._main(dep), "util.js": self.COSTLY, "lib/util.js": self.COSTLY})
            e = entry(r, "afterSubmit")
            if dep == "lib/util":
                # not relative and not under /SuiteScripts/: only @NAmdConfig could map it
                self.assertIn("@NAmdConfig", self._unresolved(e)[0]["detail"])
            self.assertEqual((e["per_iteration_units"], e["verdict"]), (0, "WARN"), dep)
            self.assertEqual(len(self._unresolved(e)), 1, dep)

    def test_full_suitescripts_path_and_relative_path_are_followed(self):
        for dep in ("/SuiteScripts/lib/util", "/SuiteScripts/lib/util.js", "./lib/util"):
            r = analyze({"ue_main.js": self._main(dep), "lib/util.js": self.COSTLY})
            e = entry(r, "afterSubmit")
            self.assertEqual((e["per_iteration_units"], self._unresolved(e)), (10, []), dep)
            self.assertEqual(e["contributors"][0]["file"], "lib/util.js")

    def test_suitescripts_folder_above_the_scan_root(self):
        files = {"SuiteScripts/proj/ue_main.js": self._main("/SuiteScripts/proj/lib/util"),
                 "SuiteScripts/proj/lib/util.js": self.COSTLY}
        with tempfile.TemporaryDirectory() as tmp:
            for name, source in files.items():
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(source.encode("utf-8"))
            r = gg.analyze_path(str(Path(tmp) / "SuiteScripts" / "proj"))
        self.assertEqual(entry(r, "afterSubmit")["per_iteration_units"], 10)


class CostTableTests(unittest.TestCase):
    def test_added_entries_match_the_help_topic_values(self):
        c = COSTS["calls"]
        for meth in ("get", "post", "put", "delete", "request"):
            self.assertEqual(c["N/https/clientCertificate." + meth]["units"], 10)
        self.assertEqual(c["N/machineTranslation.translate"]["units"], 100)
        for meth in ("createSigner", "createVerifier", "signXml", "verifyXmlSignature"):
            self.assertEqual(c["N/crypto/certificate." + meth]["units"], 10)
        for meth in ("createKey", "deleteKey", "findKeys", "loadKey"):
            self.assertEqual(c["N/keyControl." + meth]["units"], 10)
        self.assertEqual((c["N/auth.changeEmail"]["units"], c["N/auth.changePassword"]["units"]), (10, 10))
        self.assertEqual((c["N/translation.get"]["units"], c["N/translation.load"]["units"]), (1, 1))
        self.assertEqual(c["N/task/accounting/recognition.checkStatus"]["units"], 50)
        self.assertEqual(COSTS["methods"]["RecognitionTask.submit"]["units"], 20)
        self.assertEqual(LIMITS["result_caps"]["PagedData.defaultPageSize"]["rows"], 50)

    def test_free_modules_are_listed_once_and_validated(self):
        free = COSTS["free_modules"]["modules"]
        priced = set(key.rsplit(".", 1)[0] for key in COSTS["calls"])
        self.assertEqual(len(free), len(set(free)))
        self.assertEqual(priced & set(free), set())
        for name in ("N/log", "N/runtime", "N/task", "N/ui/serverWidget", "N/format", "N/url"):
            self.assertIn(name, free)
        broken = copy.deepcopy(COSTS)
        del broken["free_modules"]
        with self.assertRaises(gg.InputError):
            gg.validate_costs(broken)
        broken = copy.deepcopy(COSTS)
        del broken["free_modules"]["checked"]
        with self.assertRaises(gg.InputError):
            gg.validate_costs(broken)

    def test_certificate_translation_and_signing_calls_in_a_loop(self):
        src = head("MapReduceScript") + """define(['N/https/clientCertificate', 'N/machineTranslation', 'N/crypto/certificate'],
    (clientCert, mt, certificate) => {
    const getInputData = () => [1];
    const map = (context) => {
        JSON.parse(context.value).forEach((line) => {
            clientCert.post({ url: 'https://example.com/a', certId: 'custcertificate1', body: line });
            mt.translate({ documents: [], targetLanguage: 'fr' });
            certificate.signXml({ algorithm: 'SHA256', certId: 'custcertificate1', rootTag: 'a', xmlString: line });
        });
    };
    return { getInputData, map };
});
"""
        r = analyze({"mr.js": src}, 8)
        e = entry(r, "map")
        self.assertEqual((e["per_iteration_units"], e["max_safe_iterations"], e["projected_units"]), (120, 8, 960))
        self.assertEqual([f["line"] for f in findings(r, "GOV004")], [10])
        self.assertEqual(entry(analyze({"mr.js": src}, 9), "map")["verdict"], "FAIL")

    def test_unknown_n_module_is_flagged_and_free_modules_are_not(self):
        src = UE + """define(['N/pgp', 'N/log', 'N/runtime', 'N/format'], (pgp, log, runtime, format) => {
    const afterSubmit = (context) => {
        log.debug({ title: 'a', details: format.format({ value: 1, type: format.Type.FLOAT }) });
        runtime.getCurrentScript();
        context.lines.forEach((line) => { pgp.loadKeyFromSecret({ secret: { scriptId: 'custsecret_k' } }); });
    };
    return { afterSubmit };
});
"""
        r = analyze({"ue.js": src})
        e = entry(r, "afterSubmit")
        self.assertEqual(rows_of(e), [(9, "pgp.loadKeyFromSecret", 0, "per_iteration")])
        self.assertEqual(e["contributors"][0]["flags"], ["unpriced"])
        self.assertEqual(e["verdict"], "WARN")
        self.assertTrue(any("costs.json does not list" in reason for reason in e["reasons"]))
        self.assertIn("| NOT IN TABLE, not counted (inside a loop) |", gg.render_markdown(r))
        self.assertEqual(r["summary"]["exit_code"], 1)
        costs = copy.deepcopy(COSTS)
        costs["free_modules"]["modules"].append("N/pgp")
        self.assertEqual(entry(analyze({"ue.js": src}, costs=costs), "afterSubmit")["verdict"], "PASS")

    def test_recognition_task_submit(self):
        src = SCHED + """define(['N/task/accounting/recognition'], (recognition) => {
    const execute = (context) => {
        const t = recognition.create({ taskType: recognition.TaskType.MERGE_ARRANGEMENTS_TASK });
        t.submit();
        recognition.checkStatus({ taskId: context.id });
    };
    return { execute };
});
"""
        e = entry(analyze({"s.js": src}), "execute")
        self.assertEqual([(c["call"], c["units"]) for c in e["contributors"]],
                         [("RecognitionTask.submit", 20), ("task/accounting/recognition.checkStatus", 50)])

    def test_skill_no_longer_promises_every_governed_call(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("prices every governed", skill)
        self.assertIn("prices the governed calls listed in `scripts/costs.json`", skill)


class UnreachedCallTests(unittest.TestCase):
    CLASS = UE + """define(['N/record'], (record) => {
    class Worker {
        run(ids) {
            ids.forEach((id) => {
                record.load({ type: 'salesorder', id }).save();
            });
        }
    }
    const afterSubmit = (context) => {
        new Worker().run([1, 2, 3]);
    };
    return { afterSubmit };
});
"""
    DISPATCH = head("Suitelet") + """define(['N/record'], (record) => {
    const handlers = {
        GET: (context) => { context.response.write('ok'); },
        POST: (context) => {
            [1, 2, 3].forEach((id) => {
                record.delete({ type: 'salesorder', id });
            });
        }
    };
    const onRequest = (context) => handlers[context.request.method](context);
    return { onRequest };
});
"""

    def test_class_method_calls_are_listed_and_force_warn(self):
        r = analyze({"ue.js": self.CLASS})
        e = entry(r, "afterSubmit")
        self.assertEqual((e["fixed_units"], e["per_iteration_units"], e["verdict"]), (0, 0, "WARN"))
        self.assertTrue(any("not reached from any entry point" in reason for reason in e["reasons"]))
        self.assertEqual(r["files"][0]["unreached_calls"], [
            {"line": 9, "call": "Record.save", "units": 20, "function": "run"},
            {"line": 9, "call": "record.load", "units": 10, "function": "run"},
        ])
        self.assertEqual((r["summary"]["unreached_calls"], r["summary"]["exit_code"]), (2, 1))
        md = gg.render_markdown(r)
        self.assertIn("### Governed calls not reached from an entry point", md)
        self.assertIn("- line 9: record.load, 10 units, in run", md)

    def test_dynamic_dispatch_calls_are_listed_and_force_warn(self):
        r = analyze({"sl.js": self.DISPATCH})
        e = entry(r, "onRequest")
        self.assertEqual(e["verdict"], "WARN")
        self.assertEqual(r["files"][0]["unreached_calls"],
                         [{"line": 10, "call": "record.delete", "units": 20, "function": "POST"}])
        self.assertEqual(r["summary"]["exit_code"], 1)

    def test_cli_reports_unreached_calls(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sl.js"
            path.write_bytes(self.DISPATCH.encode("utf-8"))
            code, out, err = run_main(path, "--out", Path(tmp) / "out")
            self.assertEqual(code, 1)
            self.assertIn("NOT REACHED sl.js line 10: record.delete (20 units)", out)
            code, out, err = run_main(path)
            self.assertIn("| sl.js | Suitelet | onRequest | 1,000 | 0 | 0 | no loop cost | 0 | WARN |", out)

    def test_module_level_call_and_dead_helper_are_listed(self):
        src = UE + """define(['N/record', 'N/config'], (record, config) => {
    const prefs = config.load({ type: config.Type.COMPANY_PREFERENCES });
    const unused = (id) => record.delete({ type: 'customer', id });
    const afterSubmit = (context) => { record.load({ type: 'customer', id: 1 }); };
    return { afterSubmit };
});
"""
        r = analyze({"ue.js": src})
        self.assertEqual([(c["line"], c["call"], c["function"]) for c in r["files"][0]["unreached_calls"]],
                         [(6, "config.load", None), (7, "record.delete", "unused")])
        self.assertEqual(entry(r, "afterSubmit")["verdict"], "WARN")
        self.assertIn("- line 6: config.load, 10 units, at module level", gg.render_markdown(r))

    def test_fully_reached_files_report_nothing(self):
        for name in ("ue_so_lines.js", "ue_so_lines_fixed.js", "mr_sync.js"):
            r = gg.analyze_path(str(FIXTURES / name))
            self.assertEqual(r["files"][0]["unreached_calls"], [], name)
            self.assertEqual(r["summary"]["unreached_calls"], 0, name)
            self.assertNotIn("### Governed calls not reached", gg.render_markdown(r))

    def test_library_code_no_returned_function_leads_to(self):
        main = UE + """define(['./lib'], (lib) => {
    const afterSubmit = (context) => { lib.run(context.kind); };
    return { afterSubmit };
});
"""
        lib = """define(['N/record'], (record) => {
    const jobs = {
        heavy: () => { record.transform({ fromType: 'salesorder', fromId: 1, toType: 'invoice' }).save(); }
    };
    const run = (kind) => jobs[kind]();
    const other = () => { record.load({ type: 'customer', id: 1 }); };
    return { run, other };
});
"""
        r = analyze({"ue.js": main, "lib.js": lib})
        e = entry(r, "afterSubmit")
        self.assertEqual(e["verdict"], "WARN")
        self.assertTrue(any("in lib.js cannot be reached from the functions it returns (line 3, 3)" in reason
                            for reason in e["reasons"]), e["reasons"])
        lib_report = [f for f in r["files"] if f["file"] == "lib.js"][0]
        self.assertEqual([(c["line"], c["call"]) for c in lib_report["unreached_calls"]],
                         [(3, "Record.save"), (3, "record.transform")])
        self.assertEqual(r["summary"]["unreached_calls"], 2)       # `other` is returned, so it is reachable


class MinorFindingTests(unittest.TestCase):
    def _ue(self, body, modules="['N/record', 'N/search', 'N/query']", params="record, search, query"):
        return UE + ("define(%s, function (%s) {\n    function afterSubmit(context) {\n%s\n    }\n"
                     "    return { afterSubmit: afterSubmit };\n});\n") % (modules, params, body)

    def test_gov003_once_for_a_search_assigned_then_run(self):
        body = ("        context.ids.forEach(function (id) {\n"
                "            var s = search.create({ type: 'customer', filters: [['internalid', 'is', id]] });\n"
                "            s.run().each(function (r) { return false; });\n"
                "        });")
        r = analyze({"ue.js": self._ue(body)})
        self.assertEqual([f["line"] for f in findings(r, "GOV003")], [8])
        outside = ("        var s = search.create({ type: 'customer' });\n"
                   "        context.ids.forEach(function (id) {\n"
                   "            s.run().each(function (r) { return false; });\n"
                   "            s.run().getRange({ start: 0, end: 5 });\n"
                   "        });")
        r = analyze({"ue.js": self._ue(outside)})
        self.assertEqual([f["line"] for f in findings(r, "GOV003")], [9])

    def test_compiled_typescript_call_forms_are_priced(self):
        body = ("        for (var i = 0; i < context.n; i++) {\n"
                "            var item = record_1.default.load({ type: 'inventoryitem', id: i });\n"
                "            var so = (0, record_1.load)({ type: 'salesorder', id: i });\n"
                "            so.save();\n"
                "            (0, search_1.lookupFields)({ type: 'customer', id: i, columns: ['email'] });\n"
                "        }")
        src = self._ue(body, "['require', 'exports', 'N/record', 'N/search']", "require, exports, record_1, search_1")
        e = entry(analyze({"ue.js": src}), "afterSubmit")
        self.assertEqual(rows_of(e), [
            (8, "record.load", 5, "per_iteration"),
            (9, "record.load", 10, "per_iteration"),
            (10, "Record.save", 20, "per_iteration"),
            (11, "search.lookupFields", 1, "per_iteration"),
        ])
        self.assertEqual([c["flags"] for c in e["contributors"]], [[], [], [], []])
        masked = gg.normalise_calls("x = (0,\n  a.b)(1);")
        self.assertEqual((len(masked), masked.count("\n")), (len("x = (0,\n  a.b)(1);"), 1))
        self.assertEqual(masked.split(), ["x", "=", "a.b", "(1);"])
        self.assertEqual(gg.normalise_calls("pick(0, a.b)(1);"), "pick(0, a.b)(1);")     # a real call

    def test_runpaged_on_unknown_receiver_is_priced_at_the_higher_rate(self):
        body = ("        var a = search.load({ id: 'customsearch_a' }).runPaged();\n"
                "        var b = query.create({ type: 'customer' }).runPaged();\n"
                "        var c = context.q.runPaged({ pageSize: 10 });\n"
                "        var d = query.create({ type: 'customer' }).toSuiteQL().run();\n"
                "        var e = context.q.run().asMappedResults();")
        e = entry(analyze({"ue.js": self._ue(body)}), "afterSubmit")
        self.assertEqual([(c["line"], c["call"], c["units"], c["flags"]) for c in e["contributors"]], [
            (7, "search.load", 5, []),
            (7, "Search.runPaged", 5, []),
            (8, "Query.runPaged", 10, []),
            (9, "runPaged", 10, ["assumed"]),
            (10, "Query.run", 10, []),
            (11, "Query.run", 10, ["assumed"]),
        ])
        self.assertEqual(e["verdict"], "WARN")

    def test_deeply_nested_template_literals(self):
        template = "`" + "${`" * 3000 + "x" + "`}" * 3000 + "`"
        body = "        var a = %s;\n        record.load({ type: 'salesorder', id: 1 });" % template
        e = entry(analyze({"ue.js": self._ue(body)}), "afterSubmit")
        self.assertEqual(rows_of(e), [(8, "record.load", 10, "fixed")])
        self.assertEqual(gg._template_end("`a ${ `b ${c}` + '}' } d` x", 0), 25)
        self.assertEqual(gg._template_end("`never closed ${ {", 0), 18)

    def test_very_long_helper_chain_is_cut_and_flagged(self):
        lines = ["define(['N/record'], (record) => {"]
        for i in range(400):
            tail = "f%d(x)" % (i + 1) if i < 399 else "record.load({ type: 'salesorder', id: x })"
            lines.append("    const f%d = (x) => %s;" % (i, tail))
        lines += ["    const afterSubmit = (context) => { f0(1); };", "    return { afterSubmit };", "});", ""]
        r = analyze({"ue.js": UE + "\n".join(lines)})
        e = entry(r, "afterSubmit")
        self.assertEqual(e["verdict"], "WARN")
        self.assertTrue(any("longer than %d calls" % gg.MAX_CALL_DEPTH in reason for reason in e["reasons"]))
        self.assertEqual(r["summary"]["exit_code"], 1)

    def test_one_file_that_breaks_the_analyzer_does_not_lose_the_others(self):
        real = gg.FileCtx

        def flaky(path, rel, *args, **kw):
            if rel == "bad.js":
                raise RecursionError("maximum recursion depth exceeded")
            return real(path, rel, *args, **kw)

        good = (FIXTURES / "ue_so_lines_fixed.js").read_bytes()
        with mock.patch.object(gg, "FileCtx", flaky):
            r = analyze({"bad.js": good, "good.js": good})
        self.assertEqual(entry(r, "afterSubmit", "good.js")["verdict"], "PASS")
        bad = [f for f in r["files"] if f["file"] == "bad.js"][0]
        self.assertEqual(bad["role"], "skipped")
        self.assertIn("could not be analysed (RecursionError)", bad["notes"][0])
        self.assertEqual((r["summary"]["files_not_analysed"], r["summary"]["exit_code"]), (1, 1))
        self.assertIn("- `bad.js`: could not be analysed", gg.render_markdown(r))

    def test_helper_module_that_cannot_be_analysed_is_unresolved(self):
        real = gg.FileCtx

        def flaky(path, rel, *args, **kw):
            if rel == "lib.js":
                raise OSError("read failed")
            return real(path, rel, *args, **kw)

        main = UE + ("define(['./lib'], (lib) => {\n    const afterSubmit = (context) => { lib.run(); };\n"
                     "    return { afterSubmit };\n});\n")
        with mock.patch.object(gg, "FileCtx", flaky):
            r = analyze({"ue.js": main, "lib.js": "define([], () => ({ run: () => 1 }));\n"}, target="ue.js")
        e = entry(r, "afterSubmit")
        self.assertEqual(e["verdict"], "WARN")
        self.assertIn("could not be analysed", e["contributors"][0]["detail"])

    def test_script_is_pure_ascii(self):
        data = (SCRIPTS / "governance_guard.py").read_bytes()
        self.assertEqual([b for b in data if b > 127], [])
        self.assertIn(b'startswith("\\ufeff")', data)

    def test_utf16_files_are_decoded_and_noted(self):
        src = (FIXTURES / "ue_so_lines.js").read_bytes().decode("utf-8")
        for data in (src.encode("utf-16"), src.encode("utf-16-le"), src.encode("utf-16-be")):
            r = analyze({"ue.js": data}, 400)
            e = entry(r, "afterSubmit")
            self.assertEqual((e["fixed_units"], e["per_iteration_units"], e["projected_units"]), (30, 8, 3230))
            self.assertIn("UTF-16", r["files"][0]["notes"][0])
        self.assertIsNone(gg.decode_source(b"\xef\xbb\xbfdefine();\r\n")[1])
        self.assertEqual(gg.decode_source(b"\xef\xbb\xbfdefine();\r\n")[0], "define();\n")

    def test_folder_scan_finds_upper_case_extension(self):
        src = (FIXTURES / "ue_so_lines_fixed.js").read_bytes()
        r = analyze({"A.JS": src, "sub/B.Js": src, "C.MIN.JS": src, "notes.jsx": src})
        self.assertEqual(sorted(f["file"] for f in r["files"]), ["A.JS", "sub/B.Js"])


if __name__ == "__main__":
    unittest.main()
