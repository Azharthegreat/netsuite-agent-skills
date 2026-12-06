"""Package checks: files the listing promises exist, SKILL.md is well formed, text is clean.

Run from the skill folder:

    python -B -m unittest discover -s tests -v
"""

import ast
import hashlib
import json
import re
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent.parent

REFERENCES = (
    "unit-costs.md",
    "script-type-limits.md",
    "fix-patterns.md",
    "analyzer-limits.md",
    "verify-in-account.md",
)

# SHA-256 of the licence text with LF line endings and one trailing newline. The text itself
# lives only in LICENSE.txt.
LICENSE_SHA256 = "8ad8d8406066492f58a0ec7b71faa2f3990565fb83dbc24ddc6145dbb75ba53d"
LICENSE_TAIL = (
    'OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE\n'
    'SOFTWARE.\n'
)

# Built from pieces so this file does not contain the words it bans.
BANNED = [a + b for a, b in (
    ("lever", "age"), ("seam", "less"), ("rob", "ust"), ("comprehen", "sive"), ("power", "ful"),
    ("un", "lock"), ("stream", "line"), ("del", "ve"), ("game-", "changer"),
)]
DASHES = (chr(0x2014), chr(0x2013))


def text_files():
    for path in sorted(ROOT.rglob("*")):
        if path.is_file() and path.suffix.lower() in (".md", ".py", ".js", ".json", ".txt"):
            yield path


class PackageTests(unittest.TestCase):
    def test_expected_files_exist(self):
        for rel in ("SKILL.md", "LICENSE.txt", "scripts/governance_guard.py", "scripts/costs.json",
                    "scripts/limits.json", "fixtures/ue_so_lines.js", "fixtures/ue_so_lines_fixed.js",
                    "fixtures/mr_sync.js"):
            self.assertTrue((ROOT / rel).is_file(), rel)
        for name in REFERENCES:
            self.assertTrue((ROOT / "references" / name).is_file(), name)

    def test_skill_frontmatter(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8").replace("\r\n", "\n")
        self.assertTrue(text.startswith("---\n"))
        end = text.index("\n---\n", 4)
        front = text[4:end].split("\n")
        keys = [line.split(":", 1)[0] for line in front if line and not line.startswith(" ")]
        self.assertEqual(keys, ["name", "description"])
        self.assertEqual(front[0], "name: suitescript-governance-guard")
        description = front[1].split(":", 1)[1].strip()
        self.assertLess(len(description), 900)
        self.assertGreater(len(description), 200)
        self.assertLess(len(text.split("\n")), 260)

    def test_skill_links_resolve(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for name in REFERENCES:
            self.assertIn("references/" + name, text)
        for rel in set(re.findall(r"`((?:references|scripts|fixtures)/[\w./-]+)`", text)):
            self.assertTrue((ROOT / rel).exists(), rel)

    def test_license_text(self):
        text = (ROOT / "LICENSE.txt").read_text(encoding="utf-8").replace("\r\n", "\n").strip() + "\n"
        self.assertTrue(text.startswith("MIT License" + chr(10) + chr(10) + "Copyright (c) 2026 "))
        self.assertTrue(text.endswith(LICENSE_TAIL))
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(), LICENSE_SHA256)

    def test_no_dashes_or_filler_words(self):
        for path in text_files():
            text = path.read_text(encoding="utf-8", errors="replace")
            for dash in DASHES:
                self.assertNotIn(dash, text, "%s contains a long dash" % path.name)
            lowered = text.lower()
            for word in BANNED:
                self.assertIsNone(re.search(r"\b" + re.escape(word), lowered),
                                  "%s contains '%s'" % (path.name, word))

    def test_no_machine_paths_or_private_data(self):
        patterns = (r"[A-Za-z]:[\\/](?:Users|Project|code)\b", r"/home/\w+", r"/Users/\w+",
                    r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b")
        for path in text_files():
            text = path.read_text(encoding="utf-8", errors="replace")
            for pattern in patterns:
                for hit in re.findall(pattern, text):
                    self.assertTrue(hit.startswith("192.0.2."), "%s contains %s" % (path.name, hit))
            for mail in re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", text):
                self.assertTrue(mail.endswith("example.com"), "%s contains %s" % (path.name, mail))

    def test_script_uses_standard_library_only(self):
        source = (ROOT / "scripts" / "governance_guard.py").read_text(encoding="utf-8")
        imported = set(re.findall(r"^(?:import|from)\s+([\w.]+)", source, flags=re.M))
        self.assertEqual(imported, {"argparse", "bisect", "json", "re", "sys", "pathlib"})

    def test_reference_tables_match_shipped_json(self):
        costs = json.loads((ROOT / "scripts" / "costs.json").read_text(encoding="utf-8"))
        limits = json.loads((ROOT / "scripts" / "limits.json").read_text(encoding="utf-8"))
        doc = (ROOT / "references" / "unit-costs.md").read_text(encoding="utf-8")
        for key in list(costs["calls"]) + list(costs["methods"]):
            self.assertIn("`%s`" % key, doc, "unit-costs.md does not list %s" % key)
        for name in costs["free_modules"]["modules"]:
            self.assertIn("`%s`" % name, doc, "unit-costs.md does not list the free module %s" % name)
        self.assertIn(costs["table_checked"], doc)
        doc = (ROOT / "references" / "script-type-limits.md").read_text(encoding="utf-8")
        for row in limits["limits"]:
            self.assertIn(row["script_type"], doc)
            self.assertIn("{:,}".format(row["units"]), doc)
        for key, cap in limits["result_caps"].items():
            self.assertIn("`%s`" % key, doc, "script-type-limits.md does not list %s" % key)
            self.assertIn("{:,}".format(cap["rows"]), doc)
        self.assertIn(limits["table_checked"], doc)

    def test_python_files_are_ascii_and_parse_as_python_38(self):
        for path in sorted(ROOT.rglob("*.py")):
            data = path.read_bytes()
            self.assertEqual([b for b in data if b > 127], [], "%s has non-ASCII bytes" % path.name)
            ast.parse(data.decode("ascii"), feature_version=(3, 8))


if __name__ == "__main__":
    unittest.main()
