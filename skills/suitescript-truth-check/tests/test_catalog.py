"""Integrity of the bundled catalog.json and rules.json."""

import json
import re
import unittest

from helpers import SCRIPTS, catalog, rules, ss_check


def load_with_duplicate_check(path):
    duplicates = []

    def hook(pairs):
        seen = set()
        for key, _ in pairs:
            if key in seen:
                duplicates.append(key)
            seen.add(key)
        return dict(pairs)

    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=hook)
    return data, duplicates


class CatalogIntegrity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw, cls.duplicates = load_with_duplicate_check(SCRIPTS / "catalog.json")
        cls.cat = catalog()

    def test_no_duplicate_keys_anywhere(self):
        self.assertEqual(self.duplicates, [])

    def test_no_duplicate_modules_ignoring_case(self):
        names = [n.lower() for n in self.raw["modules"]]
        self.assertEqual(len(names), len(set(names)))

    def test_every_module_has_side_and_completeness_flag(self):
        for name, mod in self.raw["modules"].items():
            self.assertTrue(name.startswith("N/"), name)
            self.assertIn(mod.get("side"), ("client", "server", "both", "verify"), name)
            self.assertIsInstance(mod.get("complete"), bool, name)

    def test_release_and_date_are_recorded(self):
        self.assertTrue(self.raw["release"])
        self.assertRegex(self.raw["checked_date"], r"^\d{4}-\d{2}-\d{2}$")

    def test_no_duplicate_members_or_enum_values(self):
        for name, mod in self.raw["modules"].items():
            members = mod["methods"] + mod["properties"] + mod["objects"] + list(mod["enums"])
            self.assertEqual(len(members), len(set(members)), name)
            for ename, edef in mod["enums"].items():
                self.assertEqual(len(edef["values"]), len(set(edef["values"])), name + "." + ename)
                self.assertIsInstance(edef["complete"], bool)
                for value in edef["values"]:
                    self.assertRegex(value, r"^[A-Z][A-Z0-9_]*$", name + "." + ename)

    def test_complete_module_has_members_and_name_only_module_is_partial(self):
        for name, mod in self.raw["modules"].items():
            has_members = bool(mod["methods"] or mod["properties"] or mod["objects"] or mod["enums"])
            if mod["complete"]:
                self.assertTrue(has_members, name)
            if not has_members:
                self.assertFalse(mod["complete"], name)

    def test_promise_and_returns_refer_to_real_methods_and_objects(self):
        for name, mod in self.raw["modules"].items():
            for method in mod["promise"]:
                self.assertIn(method, mod["methods"], name)
            for method, otype in mod["returns"].items():
                self.assertIn(method, mod["methods"], name)
                self.assertIn(otype, self.raw["objects"], name)
        for name, obj in self.raw["objects"].items():
            for method in obj["promise"]:
                self.assertIn(method, obj["methods"], name)
            for method, otype in obj["returns"].items():
                self.assertIn(method, obj["methods"], name)
                self.assertIn(otype, self.raw["objects"], name)

    def test_core_facts(self):
        mods = self.raw["modules"]
        self.assertEqual(mods["N/currentRecord"]["side"], "client")
        self.assertEqual(mods["N/ui/dialog"]["side"], "client")
        self.assertEqual(mods["N/file"]["side"], "server")
        self.assertEqual(mods["N/record"]["side"], "both")
        self.assertEqual(len(mods["N/search"]["enums"]["Operator"]["values"]), 38)
        self.assertEqual(set(mods["N/log"]["methods"]), {"audit", "debug", "emergency", "error"})
        record = self.raw["objects"]["record.Record"]
        for real in ("getValue", "setValue", "getSublistValue", "setSublistValue", "getLineCount", "save"):
            self.assertIn(real, record["methods"])
        for invented in ("getFieldValue", "setFieldValue", "getLineItemCount", "submit"):
            self.assertNotIn(invented, record["methods"])

    def test_text_is_ascii_without_long_dashes(self):
        for name in ("catalog.json", "rules.json"):
            text = (SCRIPTS / name).read_text(encoding="utf-8")
            self.assertTrue(all(ord(ch) < 128 for ch in text), name)


class RulesIntegrity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw, cls.duplicates = load_with_duplicate_check(SCRIPTS / "rules.json")

    def test_no_duplicate_keys(self):
        self.assertEqual(self.duplicates, [])

    def test_entry_point_sets_carry_a_verify_note(self):
        self.assertIn("erify", self.raw["verify_note"])
        self.assertIn("erify", self.raw["sdf"]["verify"])

    def test_hints_point_at_real_names(self):
        cat = catalog()
        all_entry_points = {ep for t in self.raw["script_types"].values() for ep in (t["entry_points"] or [])}
        for wrong, right in self.raw["entry_point_hints"].items():
            self.assertIn(right, all_entry_points, wrong)
            self.assertNotIn(wrong, all_entry_points - {"run"}, wrong)
        for path, table in self.raw["member_hints"].items():
            mod = cat["modules"][path]
            members = mod["methods"] + mod["properties"] + mod["objects"] + list(mod["enums"])
            for wrong, right in table.items():
                self.assertNotIn(wrong, members, "%s.%s is a real member" % (path, wrong))
                if re.fullmatch(r"[A-Za-z]+", right):
                    self.assertIn(right, members, "%s hint %s" % (path, wrong))
        for key, table in self.raw["enum_hints"].items():
            path, enum_name = key.rsplit(".", 1)
            values = cat["modules"][path]["enums"][enum_name]["values"]
            for wrong, rights in table.items():
                self.assertNotIn(wrong, values)
                for right in rights:
                    self.assertIn(right, values)

    def test_legacy_tables_never_shadow_a_real_member(self):
        cat = catalog()
        for otype, table in self.raw["legacy_object_methods"].items():
            obj = cat["objects"][otype]
            real = obj["methods"] + obj["properties"]
            for old, new in table.items():
                self.assertNotIn(old, real, "%s.%s is a real 2.x member" % (otype, old))
                target = new.split(" ")[0]
                if re.fullmatch(r"[A-Za-z]+", target):
                    self.assertIn(target, real, "%s: %s -> %s" % (otype, old, new))

    def test_sdf_objects_map_to_one_script_type_each(self):
        seen = {}
        for name, tdef in self.raw["script_types"].items():
            if tdef.get("sdf_object"):
                self.assertNotIn(tdef["sdf_object"], seen)
                seen[tdef["sdf_object"]] = name
        for tag in ("clientscript", "usereventscript", "suitelet", "restlet", "scheduledscript",
                    "mapreducescript", "massupdatescript", "portlet", "workflowactionscript",
                    "bundleinstallationscript"):
            self.assertIn(tag, seen)

    def test_validators_reject_broken_files(self):
        with self.assertRaises(ss_check.InputError):
            ss_check.validate_catalog({"release": "x", "checked_date": "y", "objects": {},
                                       "modules": {"N/x": {"side": "sideways", "complete": True}}})
        with self.assertRaises(ss_check.InputError):
            ss_check.validate_catalog({"release": "x", "checked_date": "y", "objects": {},
                                       "modules": {"N/x": {"side": "both"}}})
        with self.assertRaises(ss_check.InputError):
            ss_check.validate_rules({"api_versions": []})
        self.assertTrue(ss_check.validate_rules(rules()))

    def test_validators_name_the_key_with_the_wrong_inner_type(self):
        cat = catalog()
        cat["modules"]["N/record"]["methods"] = [1, 2]
        with self.assertRaisesRegex(ss_check.InputError, "catalog module N/record: 'methods'"):
            ss_check.validate_catalog(cat)
        cat = catalog()
        cat["objects"]["record.Record"]["returns"] = ["save"]
        with self.assertRaisesRegex(ss_check.InputError, "catalog object record.Record: 'returns'"):
            ss_check.validate_catalog(cat)
        rul = rules()
        rul["annotation_tags"] = None
        with self.assertRaisesRegex(ss_check.InputError, "rules 'annotation_tags'"):
            ss_check.validate_rules(rul)
        rul = rules()
        rul["script_types"]["Suitelet"]["entry_points"] = {"onRequest": True}
        with self.assertRaisesRegex(ss_check.InputError, "rules script type Suitelet: 'entry_points'"):
            ss_check.validate_rules(rul)
        rul = rules()
        rul["script_types"]["CustomTool"]["entry_points"] = None
        self.assertTrue(ss_check.validate_rules(rul))

    def test_global_modules_and_account_folders_are_declared(self):
        rul = rules()
        self.assertEqual(rul["global_modules"], {"N/log": "log", "N/util": "util"})
        for path in rul["global_modules"]:
            self.assertIn(path, catalog()["modules"])
        self.assertEqual(rul["sdf"]["account_folders"], ["SuiteBundles", "SuiteApps", ".bundle"])
        self.assertEqual(rul["context_record_parameter_names"], ["newRecord", "oldRecord"])

    def test_record_move_line_is_listed(self):
        record = catalog()["objects"]["record.Record"]
        self.assertIn("moveLine", record["methods"])
        self.assertNotIn("moveLine", rules()["dynamic_mode_methods"])


if __name__ == "__main__":
    unittest.main()
