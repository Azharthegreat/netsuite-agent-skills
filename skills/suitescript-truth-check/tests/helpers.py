"""Shared helpers for the ss_check test suite. Standard library only."""

import contextlib
import copy
import io
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
FIXTURES = ROOT / "fixtures"

if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import ss_check  # noqa: E402

_CATALOG = ss_check.validate_catalog(ss_check.load_json(SCRIPTS / "catalog.json", "catalog"))
_RULES = ss_check.validate_rules(ss_check.load_json(SCRIPTS / "rules.json", "rules"))


def catalog():
    return copy.deepcopy(_CATALOG)


def rules():
    return copy.deepcopy(_RULES)


def header(script_type=None, api="2.1", scope=None):
    lines = ["/**"]
    if api:
        lines.append(" * @NApiVersion " + api)
    if script_type:
        lines.append(" * @NScriptType " + script_type)
    if scope:
        lines.append(" * @NModuleScope " + scope)
    lines.append(" */")
    return "\n".join(lines) + "\n"


class Project:
    """A temporary folder of files to check."""

    def __init__(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self._tmp.cleanup()

    def write(self, rel, content):
        path = self.root.joinpath(*rel.split("/"))
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, str):
            content = content.encode("utf-8")
        path.write_bytes(content)
        return path

    def check(self, rel=None, cat=None, rul=None):
        target = self.root if rel is None else self.root.joinpath(*rel.split("/"))
        return ss_check.run_check(target, cat or catalog(), rul or rules())


def check_source(source, name="script.js", cat=None, rul=None):
    """Check one script given as text. Returns the result dictionary."""
    with Project() as project:
        project.write(name, source)
        return project.check(cat=cat, rul=rul)


def findings(result, rule=None, status=None, name=None):
    out = []
    for f in result["files"]:
        for item in f["findings"]:
            if rule and item["rule"] != rule:
                continue
            if status and item["status"] != status:
                continue
            if name and item["name"] != name:
                continue
            out.append(item)
    return out


def inventory(result, kind=None):
    out = []
    for f in result["files"]:
        for item in f["inventory"]:
            if kind is None or item["kind"] == kind:
                out.append(item)
    return out


def names(items):
    return sorted(item["name"] for item in items)


def run_cli(args):
    """Run ss_check.main in process. Returns (exit_code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    code = None
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = ss_check.main([str(a) for a in args])
        except SystemExit as exc:
            code = exc.code
    return code, out.getvalue(), err.getvalue()
