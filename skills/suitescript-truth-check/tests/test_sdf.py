"""ST012: SDF script objects against the File Cabinet."""

import unittest

from helpers import Project, findings, header, inventory, ss_check

JS = header("UserEventScript") + "define([], function () { return { beforeLoad: function () {} }; });\n"


def xml(tag="usereventscript", scriptid="customscript_ue_demo", scriptfile="[/SuiteScripts/ue_demo.js]",
        deploy="customdeploy_ue_demo"):
    return ('<%s scriptid="%s">\n  <name>Demo</name>\n  <scriptfile>%s</scriptfile>\n'
            '  <scriptdeployments>\n    <scriptdeployment scriptid="%s">\n      <status>TESTING</status>\n'
            '    </scriptdeployment>\n  </scriptdeployments>\n</%s>\n') % (tag, scriptid, scriptfile, deploy, tag)


def project(xml_text, xml_name="customscript_ue_demo.xml", js=JS, js_name="ue_demo.js", root="src/"):
    p = Project()
    p.write(root + "FileCabinet/SuiteScripts/" + js_name, js)
    p.write(root + "Objects/" + xml_name, xml_text)
    return p


class SdfObjects(unittest.TestCase):
    def test_clean_project_has_no_findings(self):
        with project(xml()) as p:
            result = p.check()
            self.assertEqual(findings(result), [])
            self.assertEqual(result["summary"]["sdf_object_files"], 1)
            self.assertEqual(result["summary"]["exit_code"], 0)

    def test_script_file_path_differing_only_by_case_is_reported(self):
        with project(xml(scriptfile="[/SuiteScripts/UE_Demo.js]")) as p:
            hits = findings(p.check(), rule="ST012")
            self.assertEqual(len(hits), 1)
            self.assertEqual((hits[0]["status"], hits[0]["line"], hits[0]["suggestion"]),
                             ("invalid", 3, "[/SuiteScripts/ue_demo.js]"))
            self.assertIn("letter case", hits[0]["message"])

    def test_folder_case_difference_is_reported(self):
        with project(xml(scriptfile="[/suitescripts/ue_demo.js]")) as p:
            hits = findings(p.check(), rule="ST012")
            self.assertEqual([h["suggestion"] for h in hits], ["[/SuiteScripts/ue_demo.js]"])

    def test_missing_script_file_is_reported(self):
        with project(xml(scriptfile="[/SuiteScripts/other.js]")) as p:
            hits = findings(p.check(), rule="ST012")
            self.assertEqual([(h["status"], h["message"]) for h in hits],
                             [("invalid", "No such file under FileCabinet.")])

    def test_object_type_mismatching_annotation_is_reported(self):
        with project(xml(tag="suitelet")) as p:
            hits = findings(p.check(), rule="ST012")
            self.assertEqual(len(hits), 1)
            self.assertEqual((hits[0]["status"], hits[0]["name"]), ("invalid", "object type suitelet"))
            self.assertIn("@NScriptType UserEventScript", hits[0]["message"])
            self.assertIn("@NScriptType Suitelet", hits[0]["message"])

    def test_mismatch_is_still_reported_when_case_differs(self):
        with project(xml(tag="clientscript", scriptfile="[/SuiteScripts/UE_DEMO.js]")) as p:
            hits = findings(p.check(), rule="ST012")
            self.assertEqual(sorted(h["name"] for h in hits),
                             ["object type clientscript", "scriptfile [/SuiteScripts/UE_DEMO.js]"])

    def test_referenced_file_without_script_type(self):
        js = header(None) + "define([], function () { return { helper: 1 }; });\n"
        with project(xml(), js=js) as p:
            result = p.check()
            self.assertEqual([h["name"] for h in findings(result, rule="ST012")], ["object type usereventscript"])
            hits = findings(result, rule="ST006")
            self.assertEqual([(h["status"], h["name"]) for h in hits], [("invalid", "@NScriptType")])

    def test_script_id_rules(self):
        cases = [
            (dict(scriptid="ue_demo"), "ue_demo.xml", "invalid", "start with 'customscript'"),
            (dict(scriptid="customscript_" + "a" * 28), "customscript_" + "a" * 28 + ".xml", "invalid", "limit"),
            (dict(scriptid="customscript_UE_Demo"), "customscript_UE_Demo.xml", "unverified", "characters"),
            (dict(deploy="deploy_ue_demo"), "customscript_ue_demo.xml", "invalid", "start with 'customdeploy'"),
        ]
        for kwargs, name, status, text in cases:
            with project(xml(**kwargs), xml_name=name) as p:
                hits = findings(p.check(), rule="ST012")
                self.assertEqual([h["status"] for h in hits], [status], kwargs)
                self.assertIn(text, hits[0]["message"])

    def test_forty_character_script_id_is_accepted(self):
        sid = "customscript_" + "a" * 27
        self.assertEqual(len(sid), 40)
        with project(xml(scriptid=sid), xml_name=sid + ".xml") as p:
            self.assertEqual(findings(p.check()), [])

    def test_object_file_name_must_match_script_id(self):
        with project(xml(), xml_name="ue_demo.xml") as p:
            hits = findings(p.check(), rule="ST012")
            self.assertEqual([(h["status"], h["suggestion"]) for h in hits],
                             [("invalid", "customscript_ue_demo.xml")])

    def test_script_file_must_be_javascript_and_bracketed(self):
        with project(xml(scriptfile="[/SuiteScripts/ue_demo.ts]")) as p:
            self.assertEqual([h["status"] for h in findings(p.check(), rule="ST012")], ["invalid"])
        with project(xml(scriptfile="/SuiteScripts/ue_demo.js")) as p:
            hits = findings(p.check(), rule="ST012")
            self.assertEqual([(h["status"], h["severity"]) for h in hits], [("unverified", "warning")])

    def test_non_script_objects_are_ignored(self):
        with project(xml()) as p:
            p.write("src/Objects/customrecord_thing.xml", '<customrecordtype scriptid="customrecord_thing"/>\n')
            result = p.check()
            self.assertEqual(findings(result), [])
            self.assertEqual(result["skipped"], [])
            self.assertEqual(result["summary"]["exit_code"], 0)

    def test_object_file_that_is_not_well_formed_xml_is_invalid_not_skipped(self):
        broken = ('<suitelet scriptid="customscript_broken">\n  <name>x</name>\n'
                  '  <scriptfile>[/SuiteScripts/ue_demo.js]</scriptfile>\n</suitlet>\n')
        with project(xml()) as p:
            p.write("src/Objects/customscript_broken.xml", broken)
            result = p.check()
            hits = findings(result)
            self.assertEqual([(h["rule"], h["status"], h["name"], h["line"], h["file"]) for h in hits],
                             [("ST012", "invalid", "XML parse error", 4, "src/Objects/customscript_broken.xml")])
            self.assertIn("mismatched tag", hits[0]["message"])
            self.assertEqual(result["skipped"], [])
            self.assertEqual(result["summary"]["invalid"], 1)
            self.assertEqual(result["summary"]["exit_code"], 2)
            self.assertEqual(result["summary"]["sdf_object_files"], 2)
            text = ss_check.render_markdown(result)
            self.assertIn("SDF object, not parsed", text)
            self.assertNotIn("<None>", text)

    def test_truncated_object_file_is_invalid(self):
        with project(xml()) as p:
            p.write("src/Objects/broken.xml", "<usereventscript scriptid=\n")
            result = p.check()
            self.assertEqual([(h["status"], h["name"]) for h in findings(result)], [("invalid", "XML parse error")])
            self.assertEqual(result["summary"]["exit_code"], 2)

    def test_document_type_declaration_is_not_parsed_and_gives_a_warning(self):
        with project(xml()) as p:
            p.write("src/Objects/entity.xml", '<!DOCTYPE x [<!ENTITY a "b">]>\n<suitelet scriptid="customscript_x"/>\n')
            result = p.check()
            hits = findings(result)
            self.assertEqual([(h["rule"], h["status"], h["severity"], h["line"]) for h in hits],
                             [("ST012", "unverified", "warning", 1)])
            self.assertEqual(result["summary"]["exit_code"], 1)

    def test_sdf_rules_run_only_when_objects_folder_exists(self):
        with Project() as p:
            p.write("SuiteScripts/ue_demo.js", JS)
            result = p.check()
            self.assertIsNone(result["sdf_project"])
            self.assertEqual(result["summary"]["sdf_object_files"], 0)

    def test_project_root_without_src_folder(self):
        with project(xml(scriptfile="[/SuiteScripts/UE_demo.js]"), root="") as p:
            self.assertEqual(len(findings(p.check(), rule="ST012", status="invalid")), 1)

    def test_crlf_object_file_keeps_line_numbers(self):
        with project(xml(scriptfile="[/SuiteScripts/Ue_demo.js]").replace("\n", "\r\n")) as p:
            hits = findings(p.check(), rule="ST012")
            self.assertEqual([h["line"] for h in hits], [3])


LEGACY_JS = "function beforeLoad(type, form) { nlapiLogExecution('DEBUG', 'a', 'b'); }\n"


def legacy_xml(tag="usereventscript", function_tag="beforeloadfunction", function="beforeLoad"):
    return ('<%s scriptid="customscript_ue_demo">\n  <name>Demo</name>\n  <%s>%s</%s>\n'
            '  <scriptfile>[/SuiteScripts/ue_demo.js]</scriptfile>\n</%s>\n'
            % (tag, function_tag, function, function_tag, tag))


class LegacyScriptObjects(unittest.TestCase):
    """SuiteScript 1.0 files have no JSDoc tags and are legitimate SDF script objects."""

    def test_object_backed_by_a_1_0_file_is_valid_and_type_is_not_checked(self):
        with project(legacy_xml(), js=LEGACY_JS) as p:
            p.write("src/FileCabinet/SuiteScripts/ok.js", JS)
            result = p.check()
            self.assertEqual(findings(result), [])
            self.assertEqual(result["summary"]["exit_code"], 0)
            notes = {i["name"]: i for i in inventory(result, "sdf")}
            self.assertEqual(notes["object type usereventscript"]["status"], "valid")
            self.assertEqual(notes["object type usereventscript"]["detail"],
                             "SuiteScript 1.0 file, type not checked")
            self.assertIn("SuiteScript 1.0", result["skipped"][0]["reason"])
            self.assertFalse(result["skipped"][0]["unchecked"])

    def test_1_0_file_is_valid_without_function_elements_too(self):
        js = "function run() { var x = 1; return x; }\n"
        with project(xml(tag="scheduledscript"), js=js) as p:
            result = p.check()
            self.assertEqual(findings(result), [])
            self.assertEqual(result["summary"]["sdf_object_files"], 1)

    def test_1_0_file_never_gets_an_annotation_suggestion(self):
        with project(legacy_xml(tag="suitelet", function_tag="defaultfunction", function="main"),
                     js="function main(request, response) { response.write('ok'); }\n") as p:
            result = p.check()
            self.assertEqual(findings(result), [])
            self.assertNotIn("@NScriptType", ss_check.render_markdown(result).split("## Limits")[0])

    def test_case_mismatch_is_still_reported_for_a_1_0_file(self):
        text = legacy_xml().replace("ue_demo.js", "UE_Demo.js")
        with project(text, js=LEGACY_JS) as p:
            hits = findings(p.check())
            self.assertEqual([(h["status"], h["suggestion"]) for h in hits],
                             [("invalid", "[/SuiteScripts/ue_demo.js]")])

    def test_function_elements_with_a_2x_module_without_script_type_are_a_warning(self):
        js = header(None) + "define([], function () { return { helper: 1 }; });\n"
        with project(legacy_xml(), js=js) as p:
            result = p.check()
            hits = findings(result)
            self.assertEqual([(h["rule"], h["status"], h["severity"], h["name"]) for h in hits],
                             [("ST012", "unverified", "warning", "object type usereventscript")])
            self.assertIn("<beforeloadfunction>", hits[0]["message"])
            self.assertEqual(findings(result, rule="ST006"), [])

    def test_2x_module_without_script_type_and_without_function_elements_stays_invalid(self):
        js = header(None) + "define([], function () { return { helper: 1 }; });\n"
        with project(xml(), js=js) as p:
            result = p.check()
            self.assertEqual([(h["status"], h["suggestion"]) for h in findings(result, rule="ST012")],
                             [("invalid", "@NScriptType UserEventScript")])

    def test_2x_file_with_function_elements_and_matching_type_is_valid(self):
        with project(legacy_xml()) as p:
            self.assertEqual(findings(p.check()), [])


if __name__ == "__main__":
    unittest.main()
