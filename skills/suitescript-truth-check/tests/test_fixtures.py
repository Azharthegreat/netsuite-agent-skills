"""The bundled fixtures: the valid script must pass, the agent-written project must fail as documented."""

import json
import unittest

from helpers import FIXTURES, catalog, findings, rules, ss_check


class ValidFixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = ss_check.run_check(FIXTURES / "valid", catalog(), rules())

    def test_no_invalid_findings(self):
        self.assertEqual(findings(self.result, status="invalid"), [])

    def test_no_unverified_findings_and_exit_zero(self):
        self.assertEqual(findings(self.result, status="unverified"), [])
        self.assertEqual(self.result["summary"]["exit_code"], 0)

    def test_inventory_is_populated(self):
        script = self.result["files"][0]
        self.assertEqual(script["script_type"], "UserEventScript")
        self.assertEqual(script["api_version"], "2.1")
        kinds = {item["kind"] for item in script["inventory"]}
        self.assertTrue({"annotation", "module", "member", "enum", "object member",
                         "entry point"} <= kinds)
        self.assertTrue(all(item["status"] == "valid" for item in script["inventory"]))


class AgentWrittenFixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = ss_check.run_check(FIXTURES / "agent_written", catalog(), rules())
        cls.js = [f for f in cls.result["files"] if f["path"].endswith("ue_set_memo.js")][0]
        cls.xml = [f for f in cls.result["files"] if f["path"].endswith(".xml")][0]

    def one(self, rule, name):
        hits = [x for x in self.js["findings"] if x["rule"] == rule and x["name"] == name]
        self.assertEqual(len(hits), 1, "%s %s: %r" % (rule, name, hits))
        return hits[0]

    def test_exit_code_is_invalid(self):
        self.assertEqual(self.result["summary"]["exit_code"], 2)
        self.assertEqual(self.result["sdf_project"], "src")

    def test_invented_load_function(self):
        hit = self.one("ST002", "record.loadRecord")
        self.assertEqual((hit["status"], hit["lines"], hit["suggestion"]), ("invalid", [16], "record.load"))

    def test_legacy_setter_on_loaded_record(self):
        hit = self.one("ST010", "order.setFieldValue")
        self.assertEqual((hit["status"], hit["lines"], hit["suggestion"]), ("invalid", [28], "order.setValue"))

    def test_nonexistent_operator(self):
        hit = self.one("ST003", "search.Operator.EQUALS")
        self.assertEqual((hit["status"], hit["lines"]), ("invalid", [23]))
        self.assertIn("search.Operator.EQUALTO", hit["suggestion"])

    def test_client_module_in_user_event(self):
        hit = self.one("ST004", "N/currentRecord")
        self.assertEqual((hit["status"], hit["lines"]), ("invalid", [8]))

    def test_entry_point(self):
        hit = self.one("ST005", "beforeSave")
        self.assertEqual((hit["status"], hit["lines"]), ("invalid", [36]))
        self.assertEqual(hit["suggestion"], "beforeSubmit")
        self.assertEqual(self.one("ST005", "(none for UserEventScript)")["status"], "invalid")

    def test_syntax_under_2_0(self):
        self.assertEqual(self.one("ST008", "arrow function")["lines"], [8, 10])
        self.assertEqual(self.one("ST008", "const declaration")["lines"], [10, 11, 16, 21])

    def test_parameter_count(self):
        hit = self.one("ST009", "3 dependencies, 2 parameters")
        self.assertEqual((hit["status"], hit["lines"]), ("invalid", [8]))

    def test_record_type_without_underscore(self):
        hit = self.one("ST003", "record.Type.SALESORDER")
        self.assertEqual((hit["status"], hit["lines"], hit["suggestion"]),
                         ("invalid", [12], "record.Type.SALES_ORDER"))

    def test_unverified_method_to_look_up(self):
        hit = self.one("ST010", "order.getSublistLineCount")
        self.assertEqual((hit["status"], hit["severity"], hit["lines"]), ("unverified", "lookup", [27]))
        self.assertIn("Record.getLineCount", hit["suggestion"])

    def test_script_file_case(self):
        hits = [x for x in self.xml["findings"] if x["name"].startswith("scriptfile")]
        self.assertEqual(len(hits), 1)
        self.assertEqual((hits[0]["rule"], hits[0]["status"], hits[0]["line"]), ("ST012", "invalid", 4))
        self.assertEqual(hits[0]["suggestion"], "[/SuiteScripts/ue_set_memo.js]")

    def test_totals(self):
        self.assertEqual(self.result["summary"]["invalid"], 11)
        self.assertEqual(self.result["summary"]["unverified"], 1)
        self.assertEqual(self.result["summary"]["unchecked_files"], 0)

    def test_stored_sample_report_matches_current_output(self):
        result = dict(self.result, scanned_path="fixtures/agent_written")
        expected = (FIXTURES / "expected" / "TRUTH-CHECK.md").read_text(encoding="utf-8")
        self.assertEqual(ss_check.render_markdown(result), expected)
        stored = json.loads((FIXTURES / "expected" / "findings.json").read_text(encoding="utf-8"))
        self.assertEqual(json.loads(json.dumps(result)), stored)

    def test_markdown_header_has_catalog_release_and_date(self):
        text = ss_check.render_markdown(self.result)
        first = text.split("\n")[2]
        self.assertIn(catalog()["release"], first)
        self.assertIn(catalog()["checked_date"], first)
        self.assertIn("## Limits", text)
        self.assertNotIn(chr(8212), text)
        self.assertNotIn(chr(8211), text)


if __name__ == "__main__":
    unittest.main()
