#!/usr/bin/env python3
"""ss_check.py: static truth check for SuiteScript 2.x files.

Compares the NetSuite API names used in a script (N/ modules, module members,
enum values, entry points, annotation values) with a bundled catalog and
reports each name as valid, invalid or unverified. When the path is an SDF
project it also checks script object XML files against the File Cabinet.

    invalid     the catalog or a structural rule says the name is wrong here
    unverified  the catalog does not cover the name, or a heuristic fired
    valid       the name matched the catalog

Exit codes: 0 nothing invalid or unverified, 1 unverified items only or a
file that could not be checked, 2 at least one invalid item, 3 input error.

Standard library only. No network, no subprocess. The tool reads source
files and writes only into the directory given with --out.
"""

import argparse
import bisect
import difflib
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

TOOL_VERSION = "1.1.0"
EXIT_OK, EXIT_UNVERIFIED, EXIT_INVALID, EXIT_INPUT = 0, 1, 2, 3

IDENT = r"[A-Za-z_$][\w$]*"
IDENT_RE = re.compile(IDENT)
NOT_MEMBER = r"(?<![\w$.])"
SIDES = ("client", "server", "both", "verify")
STATUS_RANK = {"valid": 0, "unverified": 1, "invalid": 2}
SKIP_DIRS = {"node_modules", ".git", ".svn", ".hg", "__pycache__"}
AMD_SPECIAL = {"require", "exports", "module"}
CONTROL_WORDS = {"if", "for", "while", "switch", "with", "function", "return", "typeof", "do", "else"}
REGEX_PREV_CHARS = set("(,=:[!&|?{};+-*%<>~^")
REGEX_PREV_WORDS = {"return", "typeof", "case", "in", "of", "delete", "void", "throw", "new", "else",
                    "do", "instanceof", "yield", "await"}

LIMITS = [
    "Static text analysis only. It does not run the script or contact a NetSuite account.",
    "A clean result does not prove that the script deploys or behaves correctly.",
    "The catalog covers the modules listed in it for one release. Names outside it are unverified.",
    "Argument shapes, option names, field ids, record ids and search column names are not checked.",
    "Object methods are checked only on variables assigned directly from a cataloged factory call "
    "or from a context record property of a function parameter, and on parameters named newRecord "
    "or oldRecord. A variable that is also assigned from anything else is not judged.",
    "Aliases that are destructured, renamed, passed to helpers or accessed with brackets are not followed.",
    "ST008 detects a fixed list of 2.1 syntax features. Other ES2015 and later syntax, such as "
    "shorthand properties and destructured parameters, is not detected.",
    "Absolute module paths are resolved only against FileCabinet in the project. A file that lives "
    "only in the account (a bundle or SuiteApp) is listed as not resolved.",
]


class InputError(Exception):
    """A problem with the command line, the catalog, the rules or the target path."""


# ---------------------------------------------------------------------------
# Source preprocessing
# ---------------------------------------------------------------------------

class Source:
    """JavaScript text with comments, string bodies and regex bodies blanked out.

    ``masked`` has the same length and line breaks as ``text`` so every offset
    and line number stays valid. String contents stay addressable through
    ``strings`` (offset of the opening quote -> text between the quotes).
    """

    def __init__(self, text):
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        if text.startswith("\ufeff"):
            text = " " + text[1:]
        self.text = text
        self.strings = {}
        self.comments = []
        self.templates = []
        self.masked = self._mask()
        self.line_starts = [0] + [i + 1 for i, ch in enumerate(text) if ch == "\n"]
        self.match = self._match_brackets()

    def line_of(self, pos):
        return bisect.bisect_right(self.line_starts, max(pos, 0))

    def skip_ws(self, i):
        m = self.masked
        n = len(m)
        while i < n and m[i] in " \t\n":
            i += 1
        return i

    def _mask(self):
        t = self.text
        n = len(t)
        out = list(t)
        frames = []
        prev_sig = ""
        last_word = ""
        i = 0

        def blank(a, b):
            for k in range(a, min(b, n)):
                if out[k] != "\n":
                    out[k] = " "

        while i < n:
            c = t[i]
            if frames and frames[-1][0] == "tpl":
                if c == "\\":
                    blank(i, i + 2)
                    i += 2
                elif c == "`":
                    frames.pop()
                    prev_sig = "a"
                    i += 1
                elif c == "$" and t[i + 1:i + 2] == "{":
                    blank(i, i + 2)
                    frames.append(["interp", 0])
                    prev_sig = "("
                    i += 2
                else:
                    if c != "\n":
                        out[i] = " "
                    i += 1
                continue
            nxt = t[i + 1] if i + 1 < n else ""
            if c == "/" and nxt == "/":
                j = t.find("\n", i)
                j = n if j < 0 else j
                self.comments.append((i, j, "line"))
                blank(i, j)
                i = j
                continue
            if c == "/" and nxt == "*":
                j = t.find("*/", i + 2)
                j = n if j < 0 else j + 2
                self.comments.append((i, j, "block"))
                blank(i, j)
                i = j
                continue
            if c in "\"'":
                j = i + 1
                while j < n and t[j] != c and t[j] != "\n":
                    if t[j] == "\\" and j + 1 < n:
                        j += 1
                    j += 1
                self.strings[i] = t[i + 1:j]
                blank(i + 1, j)
                i = j + 1 if j < n and t[j] == c else j
                prev_sig = "a"
                continue
            if c == "`":
                self.templates.append(i)
                frames.append(["tpl", 0])
                i += 1
                continue
            if c == "/":
                is_regex = (prev_sig == "" or prev_sig in REGEX_PREV_CHARS
                            or (prev_sig == "a" and last_word in REGEX_PREV_WORDS))
                if is_regex:
                    j = i + 1
                    in_class = False
                    while j < n and t[j] != "\n":
                        ch = t[j]
                        if ch == "\\":
                            j += 2
                            continue
                        if ch == "[":
                            in_class = True
                        elif ch == "]":
                            in_class = False
                        elif ch == "/" and not in_class:
                            break
                        j += 1
                    if j < n and t[j] == "/":
                        blank(i + 1, j)
                        j += 1
                        while j < n and t[j].isalpha():
                            j += 1
                        i = j
                        prev_sig = "a"
                        last_word = ""
                        continue
                prev_sig = "/"
                i += 1
                continue
            if c.isalnum() or c in "_$":
                j = i + 1
                while j < n and (t[j].isalnum() or t[j] in "_$"):
                    j += 1
                last_word = t[i:j]
                prev_sig = "a"
                i = j
                continue
            if c in " \t\n":
                i += 1
                continue
            if frames and frames[-1][0] == "interp":
                if c == "{":
                    frames[-1][1] += 1
                elif c == "}":
                    if frames[-1][1] == 0:
                        frames.pop()
                        out[i] = " "
                        prev_sig = "a"
                        i += 1
                        continue
                    frames[-1][1] -= 1
            prev_sig = c
            last_word = ""
            i += 1
        return "".join(out)

    def _match_brackets(self):
        pairs = {")": "(", "]": "[", "}": "{"}
        match = {}
        stack = []
        for i, ch in enumerate(self.masked):
            if ch in "([{":
                stack.append((ch, i))
            elif ch in ")]}":
                want = pairs[ch]
                k = len(stack) - 1
                while k >= 0 and stack[k][0] != want:
                    k -= 1
                if k < 0:
                    continue
                opener = stack[k][1]
                del stack[k:]
                match[opener] = i
                match[i] = opener
        return match


def split_top_level(masked, start, end, match):
    """Split masked[start:end] on commas that are not inside brackets. Yields (a, b) offsets."""
    parts = []
    a = start
    i = start
    while i < end:
        ch = masked[i]
        if ch in "([{":
            close = match.get(i)
            if close is None or close >= end:
                break
            i = close + 1
            continue
        if ch == ",":
            parts.append((a, i))
            a = i + 1
        i += 1
    parts.append((a, end))
    return parts


class Scope:
    __slots__ = ("id", "kind", "name", "head", "start", "end", "params", "locals", "param_span")

    def __init__(self, sid, kind, name, head, start, end, params, param_span):
        self.id = sid
        self.kind = kind
        self.name = name
        self.head = head
        self.start = start
        self.end = end
        self.params = set(params)
        self.locals = set()
        self.param_span = param_span


def close_names(name, candidates, cutoff, n=2):
    """Closest names from candidates.

    A candidate that equals ``name`` once case and underscores are ignored wins outright.
    Otherwise the result is difflib.get_close_matches with the given cutoff.
    """
    candidates = list(candidates)

    def norm(text):
        return text.replace("_", "").lower()

    same = [c for c in candidates if norm(c) == norm(name) and c != name]
    if same:
        return same[:n]
    near = [c for c in difflib.get_close_matches(name, candidates, n=n, cutoff=cutoff) if c != name]
    if len(near) > 1:
        best = difflib.SequenceMatcher(None, name, near[0]).ratio()
        near = [c for c in near if difflib.SequenceMatcher(None, name, c).ratio() >= best - 0.08]
    return near


def suggest_script_type(value, types, aliases):
    """One confident @NScriptType suggestion, or None.

    Order: alias table, then a unique containment match (the typed value contains a real type name
    or is contained in one, at least 5 characters), then a strict difflib match. No weak guess.
    """
    low = value.lower().replace("_", "")
    if low in aliases and aliases[low] in types:
        return aliases[low]
    if len(low) >= 5:
        hits = [t for t in types if low in t.lower() or (len(t) >= 5 and t.lower() in low)]
        if len(hits) > 1:
            longest = max(len(t) for t in hits)
            hits = [t for t in hits if len(t) == longest] if low != "script" else hits
        if len(hits) == 1:
            return hits[0]
        if len(hits) > 1:
            return None
    near = close_names(value, types, 0.8, n=1)
    return near[0] if near else None


# ---------------------------------------------------------------------------
# Per-file analysis
# ---------------------------------------------------------------------------

class FileAnalysis:
    def __init__(self, rel, abs_path, text, catalog, rules, fc_root=None):
        self.rel = rel
        self.abs_path = abs_path
        self.catalog = catalog
        self.rules = rules
        self.fc_root = fc_root
        self.cutoff = float(rules.get("limits", {}).get("suggestion_cutoff", 0.6))
        self.src = Source(text)
        self.findings = {}
        self.inventory = {}
        self.api_version = None
        self.script_type = None
        self.script_type_raw = None
        self.module_scope = None
        self.has_amd_config = False
        self.tags = {}
        self.aliases = {}
        self.deps = []
        self.callback = None
        self.object_module_pos = None
        self.scopes = []
        self.is_module = False
        self.skip_reason = None
        self.returned_keys = None
        self.misspelled = set()
        self.has_dep_array = False
        self.ctx_vars = {}
        self._scope_index = None

    # -- recording -------------------------------------------------------

    def add(self, rule, status, kind, name, line, message, suggestion=None, severity=None, advice=None):
        """Record a finding. ``suggestion`` is a real name to use, ``advice`` is free text."""
        if severity is None:
            severity = "error" if status == "invalid" else "lookup"
        key = (rule, status, kind, name, message)
        item = self.findings.get(key)
        if item is None:
            item = {"file": self.rel, "rule": rule, "status": status, "severity": severity,
                    "kind": kind, "name": name, "line": line, "lines": [],
                    "message": message, "suggestion": suggestion, "advice": advice}
            self.findings[key] = item
        if line not in item["lines"]:
            item["lines"].append(line)
            item["lines"].sort()
            item["line"] = item["lines"][0]
        self.inv(kind, name, line, status, rule=rule)

    def inv(self, kind, name, line, status, detail="", rule=None):
        key = (kind, name)
        item = self.inventory.get(key)
        if item is None:
            item = {"kind": kind, "name": name, "lines": [], "status": status, "detail": detail}
            self.inventory[key] = item
        if line and line not in item["lines"]:
            item["lines"].append(line)
            item["lines"].sort()
        if STATUS_RANK[status] > STATUS_RANK[item["status"]]:
            item["status"] = status
        if detail and not item["detail"]:
            item["detail"] = detail
        if rule and status != "valid":
            rules_seen = item.setdefault("rules", [])
            if rule not in rules_seen:
                rules_seen.append(rule)

    # -- driver ----------------------------------------------------------

    def detect(self):
        """Decide whether the file is a SuiteScript 2.x module. Sets ``is_module`` and ``skip_reason``."""
        self.read_annotations()
        self.find_scopes()
        self.find_define()
        self.is_module = bool(self.callback or self.deps or self.object_module_pos is not None
                              or self.tags or self.aliases)
        if not self.is_module:
            legacy = re.search(NOT_MEMBER + r"nl(?:api|obj)[A-Z]\w*", self.src.masked)
            self.skip_reason = ("no define() or require() call and no SuiteScript 2.x annotation"
                                + (": looks like SuiteScript 1.0" if legacy else ""))
        return self

    def run(self):
        self.detect()
        if not self.is_module:
            return self
        self.check_annotations()
        self.check_dependencies()
        self.check_members()
        self.check_objects()
        self.check_entry_points()
        self.check_legacy_names()
        self.check_syntax()
        return self

    # -- annotations (ST006) ---------------------------------------------

    def read_annotations(self):
        tag_re = re.compile(r"@(N[A-Za-z]+)[ \t]*([^\s*]*)")
        for start, end, kind in self.src.comments:
            body = self.src.text[start:end]
            for m in tag_re.finditer(body):
                line = self.src.line_of(start + m.start())
                self.tags.setdefault(m.group(1), []).append((m.group(2), line, kind))

    def tag_value(self, name):
        for value, line, kind in self.tags.get(name, []):
            if kind == "block":
                return value, line
        return None, None

    def check_annotations(self):
        known = self.rules["annotation_tags"]
        for tag, uses in sorted(self.tags.items()):
            if tag in known:
                for value, line, kind in uses:
                    if kind == "line":
                        self.add("ST006", "unverified", "annotation", "@" + tag, line,
                                 "The tag is inside a // comment. NetSuite reads these tags from a "
                                 "/** ... */ block, so move it there.", severity="warning")
                continue
            near = close_names(tag, known, 0.8, n=1)
            if near:
                self.misspelled.add(near[0])
                self.add("ST006", "invalid", "annotation", "@" + tag, uses[0][1],
                         "Unknown annotation tag. It looks like a misspelling of @%s, so that tag is "
                         "missing from this file." % near[0], "@" + near[0])

        api, api_line = self.tag_value("NApiVersion")
        stype, st_line = self.tag_value("NScriptType")
        scope, scope_line = self.tag_value("NModuleScope")
        amd, amd_line = self.tag_value("NAmdConfig")
        self.has_amd_config = amd_line is not None
        if self.has_amd_config:
            self.inv("annotation", "@NAmdConfig " + amd, amd_line, "valid",
                     detail="configuration file is not read by this tool")
        accepted = self.rules["api_versions"]

        if api_line is not None:
            if api in accepted:
                self.api_version = "2.x" if api == "2.X" else api
                self.inv("annotation", "@NApiVersion " + api, api_line, "valid")
            else:
                near = close_names(api, accepted, self.cutoff) or ["2.1"]
                self.add("ST006", "invalid", "annotation", "@NApiVersion " + (api or "(empty)"), api_line,
                         "Not an accepted API version. Accepted values: %s." % ", ".join(accepted),
                         "@NApiVersion " + near[0])

        types = self.rules["script_types"]
        if st_line is not None:
            self.script_type_raw = stype
            lower = {k.lower(): k for k in types}
            if stype in types:
                self.script_type = stype
                self.inv("annotation", "@NScriptType " + stype, st_line, "valid")
            elif stype.lower() in lower:
                self.script_type = lower[stype.lower()]
                self.inv("annotation", "@NScriptType " + stype, st_line, "valid",
                         detail="catalog spelling: " + self.script_type)
            else:
                guess = None if (not stype or stype.lower().endswith("plugin")) else suggest_script_type(
                    stype, types, self.rules.get("script_type_aliases", {}))
                if guess:
                    self.add("ST006", "invalid", "annotation", "@NScriptType " + stype, st_line,
                             "Not a valid @NScriptType value. Valid: %s." % ", ".join(types),
                             "@NScriptType " + guess)
                    # Check entry points against the closest type so other mistakes still show.
                    self.script_type = guess
                else:
                    self.add("ST006", "unverified", "annotation", "@NScriptType " + (stype or "(empty)"),
                             st_line, "This script type is not one the tool knows, so entry points and "
                             "module side were not checked. Look it up in the script type documentation.")
            if api_line is None and "NApiVersion" not in self.misspelled:
                self.add("ST006", "invalid", "annotation", "@NApiVersion", st_line,
                         "Missing @NApiVersion. An entry point script needs both @NApiVersion and "
                         "@NScriptType.", "@NApiVersion 2.1")

        if scope_line is not None:
            scopes = self.rules["module_scopes"]
            if scope in scopes:
                self.module_scope = scope
                self.inv("annotation", "@NModuleScope " + scope, scope_line, "valid")
            elif scope.lower() in [s.lower() for s in scopes]:
                self.module_scope = [s for s in scopes if s.lower() == scope.lower()][0]
                self.inv("annotation", "@NModuleScope " + scope, scope_line, "valid",
                         detail="catalog spelling: " + self.module_scope)
            else:
                near = close_names(scope, scopes, self.cutoff) or [scopes[0]]
                self.add("ST006", "invalid", "annotation", "@NModuleScope " + (scope or "(empty)"),
                         scope_line, "Not an accepted module scope. Accepted values: %s."
                         % ", ".join(scopes), "@NModuleScope " + near[0])

    def check_missing_script_type(self, referenced_by=None):
        """ST006 for a file with no @NScriptType that still behaves like an entry point script."""
        if self.tag_value("NScriptType")[1] is not None or not self.is_module:
            return
        if any(k[0] == "ST006" and k[3] == "@NScriptType" for k in self.findings):
            return
        if "NScriptType" in self.misspelled:
            return
        line = self.callback["line"] if self.callback else 1
        if referenced_by:
            self.add("ST006", "invalid", "annotation", "@NScriptType", line,
                     "Missing @NScriptType. The SDF object %s points at this file, so it must be an "
                     "entry point script." % referenced_by)
            return
        generic = set(self.rules.get("generic_entry_point_names", []))
        owners = {}
        for tname, tdef in self.rules["script_types"].items():
            for ep in tdef.get("entry_points") or []:
                if ep not in generic:
                    owners.setdefault(ep, tname)
        hits = [k for k, _ in (self.returned_keys or []) if k in owners]
        if hits:
            guess = owners[hits[0]]
            self.add("ST006", "invalid", "annotation", "@NScriptType", line,
                     "Missing @NScriptType. The returned object has entry point names (%s), so this "
                     "is an entry point script." % ", ".join(sorted(set(hits))), "@NScriptType " + guess)

    # -- scopes ----------------------------------------------------------

    def find_scopes(self):
        src = self.src
        m = src.masked
        n = len(m)
        scopes = []

        def new_scope(kind, name, head, start, end, params, span):
            sc = Scope(len(scopes) + 1, kind, name, head, start, end, params, span)
            scopes.append(sc)
            return sc

        fn_re = re.compile(NOT_MEMBER + r"function\b\s*\*?\s*(" + IDENT + r")?\s*\(")
        fn_names = []
        for mm in fn_re.finditer(m):
            open_p = mm.end() - 1
            close_p = src.match.get(open_p)
            if close_p is None:
                continue
            brace = src.skip_ws(close_p + 1)
            if brace >= n or m[brace] != "{" or brace not in src.match:
                continue
            new_scope("function", mm.group(1), open_p, brace, src.match[brace] + 1,
                      self.param_names(open_p + 1, close_p), (open_p + 1, close_p))
            if mm.group(1):
                fn_names.append((mm.group(1), mm.start()))

        pos = m.find("=>")
        while pos >= 0:
            k = pos - 1
            while k >= 0 and m[k] in " \t\n":
                k -= 1
            head = None
            span = None
            params = []
            if k >= 0 and m[k] == ")" and k in src.match:
                head = src.match[k]
                span = (head + 1, k)
                params = self.param_names(head + 1, k)
            elif k >= 0 and (m[k].isalnum() or m[k] in "_$"):
                e = k + 1
                while k >= 0 and (m[k].isalnum() or m[k] in "_$"):
                    k -= 1
                head = k + 1
                span = (head, e)
                params = [m[head:e]]
            if head is not None:
                j = src.skip_ws(pos + 2)
                if j < n and m[j] == "{" and j in src.match:
                    new_scope("arrow", None, head, j, src.match[j] + 1, params, span)
                else:
                    e = j
                    while e < n:
                        ch = m[e]
                        if ch in "([{":
                            close_p = src.match.get(e)
                            if close_p is None:
                                e = n
                                break
                            e = close_p + 1
                            continue
                        if ch in ")]},;":
                            break
                        e += 1
                    new_scope("arrow-expr", None, head, j, e, params, span)
            pos = m.find("=>", pos + 2)

        call_re = re.compile(NOT_MEMBER + r"(" + IDENT + r")\s*\(")
        for mm in call_re.finditer(m):
            name = mm.group(1)
            if name in CONTROL_WORDS:
                continue
            open_p = mm.end() - 1
            close_p = src.match.get(open_p)
            if close_p is None:
                continue
            brace = src.skip_ws(close_p + 1)
            if brace >= n or m[brace] != "{" or brace not in src.match:
                continue
            before = m[max(0, mm.start() - 12):mm.start()].rstrip(" \t\n*")
            if before.endswith("function"):
                continue
            kind = "catch" if name == "catch" else "method"
            new_scope(kind, name, open_p, brace, src.match[brace] + 1,
                      self.param_names(open_p + 1, close_p), (open_p + 1, close_p))

        self.scopes = scopes
        decl_re = re.compile(NOT_MEMBER + r"(?:var|let|const)\s+")
        for mm in decl_re.finditer(m):
            names = self.declarators(mm.end())
            chain = self.scopes_at(mm.start())
            if chain:
                chain[0].locals.update(names)
        for name, at in fn_names:
            chain = self.scopes_at(at)
            if chain:
                chain[0].locals.add(name)

    def param_names(self, a, b):
        text = self.src.masked[a:b]
        return [x for x in re.findall(IDENT + r"(?!\s*[.(])", text)]

    def ordered_params(self, span):
        if span is None:
            return []
        a, b = span
        m = self.src.masked
        out = []
        if not m[a:b].strip():
            return out
        for pa, pb in split_top_level(m, a, b, self.src.match):
            piece = m[pa:pb].split("=")[0].strip()
            out.append(piece if re.fullmatch(IDENT, piece) else None)
        return out

    def declarators(self, pos):
        src = self.src
        m = src.masked
        n = len(m)
        names = []
        i = pos
        while i < n:
            i = src.skip_ws(i)
            if i >= n:
                break
            if m[i] in "{[":
                close_p = src.match.get(i)
                if close_p is None:
                    break
                names.extend(re.findall(NOT_MEMBER + IDENT + r"(?!\s*[.(])", m[i:close_p + 1]))
                i = close_p + 1
            else:
                mm = IDENT_RE.match(m, i)
                if not mm:
                    break
                names.append(mm.group(0))
                i = mm.end()
            i = src.skip_ws(i)
            if i < n and m[i] == "=" and m[i + 1:i + 2] not in ("=", ">"):
                i += 1
                done = False
                while i < n:
                    ch = m[i]
                    if ch in "([{":
                        close_p = src.match.get(i)
                        if close_p is None:
                            return names
                        i = close_p + 1
                        continue
                    if ch in ")]};":
                        return names
                    if ch == ",":
                        break
                    if ch == "\n":
                        k = i - 1
                        while k >= 0 and m[k] in " \t":
                            k -= 1
                        prev = m[k] if k >= 0 else ""
                        j = src.skip_ws(i + 1)
                        nxt = m[j] if j < n else ""
                        if prev not in ",+-*/%=&|?:<>!([{." and nxt not in ".,+-*/%=&|?:<>)]}":
                            done = True
                            break
                    i += 1
                if done:
                    return names
            if i < n and m[i] == ",":
                i += 1
                continue
            break
        return names

    def scopes_at(self, pos):
        """Scopes that contain ``pos``, innermost first. The returned list is shared: do not change it."""
        if self._scope_index is None or self._scope_index[0] != len(self.scopes):
            events = []
            for sc in self.scopes:
                if sc.end > sc.head:
                    events.append((sc.head, 1, sc.id, sc))
                    events.append((sc.end, 0, sc.id, sc))
            events.sort(key=lambda e: e[:3])
            points, chains, active = [], [], {}
            i = 0
            while i < len(events):
                at = events[i][0]
                while i < len(events) and events[i][0] == at:
                    _, opens, sid, sc = events[i]
                    if opens:
                        active[sid] = sc
                    else:
                        active.pop(sid, None)
                    i += 1
                points.append(at)
                chains.append(sorted(active.values(), key=lambda sc: (sc.end - sc.head, sc.id)))
            self._scope_index = (len(self.scopes), points, chains)
        _, points, chains = self._scope_index
        idx = bisect.bisect_right(points, pos) - 1
        return chains[idx] if idx >= 0 else []

    # -- define / require ------------------------------------------------

    def find_define(self):
        src = self.src
        m = src.masked
        n = len(m)
        heads = {sc.head: sc for sc in self.scopes if sc.kind in ("function", "arrow", "arrow-expr")}
        calls = list(re.finditer(NOT_MEMBER + r"(define|require)\s*\(", m))
        chosen = None
        for mm in calls:
            if mm.group(1) == "define":
                chosen = mm
                break
        if chosen is None:
            for mm in calls:
                j = src.skip_ws(mm.end())
                if j < n and m[j] == "[":
                    chosen = mm
                    break
        if chosen is not None:
            open_p = chosen.end() - 1
            i = src.skip_ws(open_p + 1)
            if i < n and m[i] in "\"'":
                i = m.find(m[i], i + 1) + 1
                i = src.skip_ws(i)
                if i < n and m[i] == ",":
                    i = src.skip_ws(i + 1)
            if i < n and m[i] == "[" and i in src.match:
                self.has_dep_array = True
                close_a = src.match[i]
                for a, b in split_top_level(m, i + 1, close_a, src.match):
                    piece = m[a:b].strip()
                    if not piece:
                        continue
                    q = a + (len(m[a:b]) - len(m[a:b].lstrip()))
                    path = src.strings.get(q) if m[q] in "\"'" else None
                    self.deps.append({"path": path, "line": src.line_of(q), "pos": q, "param": None})
                i = src.skip_ws(close_a + 1)
                if i < n and m[i] == ",":
                    i = src.skip_ws(i + 1)
            scope = None
            am = re.compile(r"async\s+").match(m, i)
            if am:
                i = am.end()
            fm = re.compile(r"function\b\s*\*?\s*(?:" + IDENT + r")?\s*\(").match(m, i)
            if fm:
                scope = heads.get(fm.end() - 1)
            elif i < n and m[i] == "(":
                scope = heads.get(i)
            elif i < n and m[i] == "{":
                self.object_module_pos = i
            else:
                im = IDENT_RE.match(m, i)
                if im:
                    scope = heads.get(i)
                    if scope is None:
                        for sc in self.scopes:
                            if sc.kind == "function" and sc.name == im.group(0):
                                scope = sc
                                break
            if scope is not None:
                params = self.ordered_params(scope.param_span)
                self.callback = {"scope": scope, "params": params, "line": src.line_of(chosen.start()),
                                 "kind": chosen.group(1)}
                for idx, dep in enumerate(self.deps):
                    if idx < len(params):
                        dep["param"] = params[idx]
                for idx, dep in enumerate(self.deps):
                    if dep["param"] and dep["path"]:
                        self.aliases[dep["param"]] = {"name": dep["param"], "path": dep["path"],
                                                      "scope_id": scope.id, "misbound": False,
                                                      "line": dep["line"]}

        req_re = re.compile(NOT_MEMBER + r"(" + IDENT + r")\s*=\s*require\s*\(\s*(?=[\"'])")
        for mm in req_re.finditer(m):
            path = src.strings.get(mm.end())
            if path is None:
                continue
            chain = self.scopes_at(mm.start())
            scope_id = None
            for sc in chain:
                if mm.group(1) in sc.locals or mm.group(1) in sc.params:
                    scope_id = sc.id
                    break
            self.deps.append({"path": path, "line": src.line_of(mm.start()), "pos": mm.end(),
                              "param": mm.group(1), "inline": True})
            self.aliases.setdefault(mm.group(1), {"name": mm.group(1), "path": path,
                                                  "scope_id": scope_id, "misbound": False,
                                                  "line": src.line_of(mm.start())})

    def bound_alias(self, name, pos):
        alias = self.aliases.get(name)
        if alias is None or alias["misbound"]:
            return None
        if alias["scope_id"] is None:
            return alias
        for sc in self.scopes_at(pos):
            if sc.id == alias["scope_id"]:
                return alias
            if name in sc.params or name in sc.locals:
                return None
        return None

    # -- dependencies (ST001, ST004, ST009, ST013) -----------------------

    @staticmethod
    def tail(path):
        t = path.replace("\\", "/").rstrip("/").split("/")[-1]
        return t[:-3] if t.lower().endswith(".js") else t

    def check_dependencies(self):
        modules = self.catalog["modules"]
        types = self.rules["script_types"]
        script_side = types[self.script_type]["side"] if self.script_type else None
        listed = [d for d in self.deps if not d.get("inline")]

        if self.callback:
            params = self.callback["params"]
            line = self.callback["line"]
            n_dep, n_par = len(listed), len(params)
            label = "%d dependencies, %d parameters" % (n_dep, n_par)
            wrapper = ["require", "exports", "module"]
            if not self.has_dep_array and n_par and params == wrapper[:n_par]:
                # define(function (require, exports, module) { ... }): the AMD simplified wrapper.
                self.inv("define", "no dependency array, callback takes %s" % ", ".join(params), line,
                         "valid", detail="AMD simplified wrapper. The NetSuite define Object page does "
                                         "not describe this form, so it is not judged")
            elif n_par > n_dep:
                extra = [p or "(pattern)" for p in params[n_dep:]]
                self.add("ST009", "invalid", "define", label, line,
                         "More callback parameters than dependencies. %s will be undefined at run time."
                         % ", ".join(extra))
            elif n_par < n_dep:
                unbound = listed[n_par:]
                used = []
                used_globals = []
                global_modules = self.rules.get("global_modules", {})
                declared = set(self.aliases)
                for sc in self.scopes:
                    declared |= sc.params | sc.locals
                for dep in unbound:
                    if not dep["path"]:
                        continue
                    conv = self.tail(dep["path"])
                    if re.fullmatch(IDENT, conv) and conv not in declared and re.search(
                            NOT_MEMBER + re.escape(conv) + r"\s*\??\.", self.src.masked):
                        if global_modules.get(dep["path"]) == conv:
                            # log and util are global objects, so the code runs without a parameter.
                            used_globals.append(conv)
                        else:
                            used.append((conv, dep["path"]))
                names = ", ".join(d["path"] or "(expression)" for d in unbound)
                if used:
                    self.add("ST009", "invalid", "define", label, line,
                             "Fewer callback parameters than dependencies, and the code uses %s, which "
                             "is never bound to %s."
                             % (", ".join("'%s'" % u[0] for u in used),
                                ", ".join(u[1] for u in used)),
                             advice="add the missing parameter in the same position as its "
                                    "dependency, or remove the dependency and the code that uses it")
                elif used_globals:
                    self.add("ST009", "unverified", "define", label, line,
                             "Fewer callback parameters than dependencies. Loaded but never bound: %s. "
                             "The code uses %s, which NetSuite also provides as a global object, so the "
                             "call does not depend on the missing parameter."
                             % (names, " and ".join("'%s'" % g for g in used_globals)),
                             severity="warning",
                             advice="add the missing parameter in the same position as its dependency, "
                                    "so the module is bound explicitly")
                else:
                    self.add("ST009", "unverified", "define", label, line,
                             "Fewer callback parameters than dependencies. Loaded but never bound: %s."
                             % names, severity="warning",
                             advice="remove the unused dependencies or add parameters in the same order")
            else:
                self.inv("define", label, line, "valid")

            tails = {}
            for idx, dep in enumerate(listed):
                if dep["path"]:
                    tails.setdefault(self.tail(dep["path"]).lower(), idx)
            for idx, dep in enumerate(listed):
                par = dep["param"]
                if not par or not dep["path"]:
                    continue
                own = self.tail(dep["path"]).lower()
                other = tails.get(par.lower())
                if par.lower() != own and other is not None and other != idx:
                    self.aliases[par]["misbound"] = True
                    self.add("ST009", "invalid", "define", "parameter " + par, dep["line"],
                             "Order mismatch. Parameter '%s' is in position %d, where the dependency is "
                             "'%s', but '%s' is in position %d. Members of '%s' were not checked."
                             % (par, idx + 1, dep["path"], listed[other]["path"], other + 1, par),
                             advice="reorder the parameters to match the dependency array")

        for dep in self.deps:
            path, line = dep["path"], dep["line"]
            if path is None:
                self.inv("module", "(non-literal dependency)", line, "valid", detail="not checked")
                continue
            if path in AMD_SPECIAL:
                continue
            alias = dep["param"] or "(no parameter)"
            if path == "N" or path.startswith("N/"):
                mod = modules.get(path)
                if mod is not None:
                    detail = "alias %s, side %s, %s" % (
                        alias, mod["side"], "complete" if mod["complete"] else "partial")
                    self.inv("module", path, line, "valid", detail=detail)
                    if mod.get("deprecated"):
                        self.add("ST001", "unverified", "module", path, line, mod["deprecated"],
                                 severity="warning")
                    if script_side in ("client", "server") and mod["side"] in ("client", "server") \
                            and mod["side"] != script_side:
                        self.add("ST004", "invalid", "module", path, line,
                                 "%s is a %s-only module, and a %s runs on the %s. The module is not "
                                 "available there." % (path, mod["side"], self.script_type, script_side),
                                 advice=self.side_advice(path, script_side))
                    continue
                if any(path.startswith(p) for p in self.catalog.get("unlisted_prefixes", [])):
                    self.add("ST001", "unverified", "module", path, line,
                             "This module family is not in the catalog. Look the module up in the "
                             "official module list.")
                    continue
                tail_map = {k[2:]: k for k in modules}
                near = [tail_map[t] for t in close_names(path[2:], tail_map, self.cutoff)]
                if near:
                    self.add("ST001", "invalid", "module", path, line,
                             "No module with this name in the catalog (%s)."
                             % self.catalog["release"], " or ".join(near))
                else:
                    self.add("ST001", "unverified", "module", path, line,
                             "Not in the catalog and nothing close to it. Look it up in the official "
                             "module list before using it.")
                continue
            self.check_custom_module(path, line, alias)

    @staticmethod
    def side_advice(path, script_side):
        if path == "N/currentRecord":
            return "use the record from the entry point context, or N/record"
        if path in ("N/ui/dialog", "N/ui/message"):
            return "show messages from a client script, or use Form.addPageInitMessage in beforeLoad"
        if script_side == "client":
            return "move this work to a Suitelet or RESTlet and call it from the client script"
        return "remove the dependency, or move the code to a client script"

    def check_custom_module(self, path, line, alias):
        base = None
        if path.startswith("./") or path.startswith("../"):
            base = self.abs_path.parent
            rel = path
        elif path.startswith("/"):
            base = self.fc_root
            rel = path.lstrip("/")
        if base is None:
            if path.startswith("/"):
                why = "File Cabinet root not known"
            elif self.has_amd_config:
                why = "may be mapped by @NAmdConfig, which this tool does not read"
            else:
                why = "not a relative path, so NetSuite resolves it, not this tool"
            self.inv("custom module", path, line, "valid", detail="not resolved: " + why)
            return
        absolute = path.startswith("/")
        parts = [p for p in rel.replace("\\", "/").split("/") if p not in ("", ".")]
        candidates = [parts] if parts and parts[-1].lower().endswith(".js") else [
            parts[:-1] + [parts[-1] + ".js"], parts] if parts else []
        best = None
        for cand in candidates:
            state, actual = resolve_exact(base, cand)
            if state == "exact":
                self.inv("custom module", path, line, "valid", detail="alias " + alias)
                return
            if state == "case" and best is None:
                best = actual
        if not absolute:
            if best is not None:
                self.add("ST013", "invalid", "custom module", path, line,
                         "The file exists only with different letter case. A path that matches on a "
                         "case-insensitive disk can still fail after upload.", best)
            else:
                self.add("ST013", "invalid", "custom module", path, line,
                         "No file found for this dependency path, relative to the script's folder.")
            return
        # An absolute path names a File Cabinet location. The file can be in the account and not
        # in this project, so a missing file is never reported as invalid.
        account_folders = [f.lower() for f in self.rules.get("sdf", {}).get(
            "account_folders", ["SuiteBundles", "SuiteApps", ".bundle"])]
        top = parts[0] if parts else ""
        hosted = top.lower() in account_folders
        if best is not None and not hosted:
            self.add("ST013", "invalid", "custom module", path, line,
                     "The file exists under FileCabinet only with different letter case. A path that "
                     "matches on a case-insensitive disk can still fail after upload.", "/" + best)
            return
        if best is not None:
            self.add("ST013", "unverified", "custom module", path, line,
                     "A file with this path exists under FileCabinet in this project only with "
                     "different letter case. Bundle and SuiteApp files are installed in the account, "
                     "so confirm the spelling there.", "/" + best)
            return
        try:
            top_names = os.listdir(str(base))
        except OSError:
            top_names = []
        if hosted or not parts or top.lower() not in [x.lower() for x in top_names]:
            why = ("bundle and SuiteApp files are installed in the account, not in this project"
                   if hosted else "the top folder is not under FileCabinet in this project")
            self.inv("custom module", path, line, "valid", detail="not resolved: " + why)
            return
        self.add("ST013", "unverified", "custom module", path, line,
                 "Not found under FileCabinet in this project. The file may exist only in the "
                 "account, so confirm the path there.")

    # -- module members and enums (ST002, ST003) -------------------------

    def check_members(self):
        m = self.src.masked
        modules = self.catalog["modules"]
        hints_all = self.rules.get("member_hints", {})
        enum_hints_all = self.rules.get("enum_hints", {})
        for name, alias in sorted(self.aliases.items()):
            mod = modules.get(alias["path"])
            if mod is None or alias["misbound"]:
                continue
            path = alias["path"]
            members = mod["methods"] + mod["properties"] + mod["objects"] + list(mod["enums"])
            bare = not members
            # "alias.default.member" is how compiled TypeScript and Babel output reach a module
            # that was imported as a default import. The "default" step is skipped, never judged.
            pat = re.compile(NOT_MEMBER + re.escape(name) + r"\s*\??\.\s*(default\s*\??\.\s*)?("
                             + IDENT + r")(?:\s*\??\.\s*(" + IDENT + r"))?")
            for mm in pat.finditer(m):
                if self.bound_alias(name, mm.start()) is None:
                    continue
                m1, m2 = mm.group(2), mm.group(3)
                if m1 == "default" and not mm.group(1):
                    continue
                line = self.src.line_of(mm.start())
                name_shown = name + ".default" if mm.group(1) else name
                shown = "%s.%s" % (name_shown, m1)
                if bare:
                    self.add("ST002", "unverified", "member", path + " members", line,
                             "The catalog has this module by name only, so its members were not "
                             "checked. Look them up in the module's help page.")
                    self.inv("member", shown, line, "unverified", detail=path)
                    continue
                if m1 in mod["enums"]:
                    self.check_enum(path, name_shown, m1, m2, mod["enums"][m1], line,
                                    enum_hints_all.get("%s.%s" % (path, m1), {}))
                    continue
                if m1 in mod["methods"]:
                    self.inv("member", shown, line, "valid", detail=path)
                    if m2 == "promise" and m1 not in mod["promise"]:
                        self.add("ST002", "unverified", "member", shown + ".promise", line,
                                 "The catalog lists no promise variant for this method. Check the "
                                 "method's help page.")
                    elif m2 == "promise":
                        self.inv("member", shown + ".promise", line, "valid", detail=path)
                    continue
                if m1 in mod["properties"] or m1 in mod["objects"]:
                    self.inv("member", shown, line, "valid", detail=path)
                    continue
                hint = hints_all.get(path, {}).get(m1)
                near = close_names(m1, members, self.cutoff)
                looks_enum = m1[:1].isupper() and m2 is not None and m2.upper() == m2
                rule = "ST003" if looks_enum else "ST002"
                kind = "enum" if looks_enum else "member"
                what = "enum" if looks_enum else "member"
                suggestion = advice = None
                if hint and (" " in hint or "." in hint):
                    advice = "use " + hint
                elif hint:
                    suggestion = "%s.%s" % (name_shown, hint)
                elif near:
                    suggestion = " or ".join("%s.%s" % (name_shown, c) for c in near)
                if mod["complete"]:
                    self.add(rule, "invalid", kind, shown, line,
                             "%s has no %s named '%s' in the catalog (%s)."
                             % (path, what, m1, self.catalog["release"]), suggestion, advice=advice)
                else:
                    self.add(rule, "unverified", kind, shown, line,
                             "The catalog entry for %s is partial and has no %s named '%s'. Look it up."
                             % (path, what, m1), suggestion, advice=advice)

    def check_enum(self, path, alias, enum_name, value, edef, line, hints):
        base = "%s.%s" % (alias, enum_name)
        if value is None:
            self.inv("enum", base, line, "valid", detail=path)
            return
        shown = "%s.%s" % (base, value)
        if value in edef["values"]:
            self.inv("enum", shown, line, "valid", detail=path)
            return
        if not edef["values"]:
            self.add("ST003", "unverified", "enum", base + " values", line,
                     "The catalog knows this enum by name only, so its values were not checked. "
                     "Look them up on the enum's help page.")
            self.inv("enum", shown, line, "unverified", detail=path)
            return
        hint = hints.get(value)
        if isinstance(hint, str):
            hint = [hint]
        hint = [h for h in (hint or []) if h in edef["values"]]
        near = close_names(value, edef["values"], self.cutoff)
        if hint:
            suggestion = " or ".join("%s.%s" % (base, h) for h in hint)
        elif near:
            suggestion = " or ".join("%s.%s" % (base, c) for c in near)
        else:
            suggestion = None
        squashed = value.replace("_", "").lower()
        same = [c for c in edef["values"] if c.replace("_", "").lower() == squashed]
        if same and not edef["complete"]:
            # The listed value differs only by underscores or letter case, so this is not a guess
            # about a value the partial list might be missing.
            self.add("ST003", "invalid", "enum", shown, line,
                     "%s.%s has no value '%s'. The catalog (%s) lists %s, which differs only by "
                     "underscores or letter case."
                     % (path, enum_name, value, self.catalog["release"], " and ".join(same)),
                     " or ".join("%s.%s" % (base, c) for c in same))
            return
        if edef["complete"]:
            self.add("ST003", "invalid", "enum", shown, line,
                     "%s.%s has no value '%s' in the catalog (%s)."
                     % (path, enum_name, value, self.catalog["release"]), suggestion)
        else:
            self.add("ST003", "unverified", "enum", shown, line,
                     "The catalog list for %s.%s is partial and has no value '%s'. Look it up."
                     % (path, enum_name, value), suggestion)

    # -- object methods (ST010, ST011) -----------------------------------

    def walk_chain(self, pos):
        src = self.src
        m = src.masked
        n = len(m)
        mm = IDENT_RE.match(m, pos)
        head = mm.group(0)
        i = mm.end()
        segs = []
        while True:
            j = src.skip_ws(i)
            if j < n and m[j] == "(":
                close_p = src.match.get(j)
                if close_p is None or not segs or segs[-1]["called"]:
                    break
                segs[-1].update(called=True, open=j, close=close_p)
                i = close_p + 1
                continue
            if m.startswith("?.", j):
                k = j + 2
            elif j < n and m[j] == "." and not m.startswith("..", j):
                k = j + 1
            else:
                break
            k = src.skip_ws(k)
            nm = IDENT_RE.match(m, k)
            if not nm:
                break
            segs.append({"name": nm.group(0), "pos": k, "called": False, "open": None, "close": None})
            i = nm.end()
        return head, segs, i

    def owner_scope(self, name, pos, table):
        """(key, scope) of the scope that declares or assigns ``name`` as seen from ``pos``."""
        for sc in self.scopes_at(pos):
            k = (sc.id, name)
            if k in table or name in sc.params or name in sc.locals:
                return k, sc
        return (0, name), None

    def lookup_var(self, name, pos, table):
        key, owner = self.owner_scope(name, pos, table)
        if key in table:
            # The variable is assigned somewhere, so only the assignments decide its type.
            return key, table[key]
        vtype = self.ctx_vars.get(key)
        if vtype is None and owner is not None and name in owner.params and name not in self.aliases \
                and name in self.rules.get("context_record_parameter_names", []):
            vtype = self.rules.get("context_record_properties", {}).get(name)
        return key, vtype

    def is_plain_param(self, name, pos, table):
        """True when ``name`` is a function parameter in scope that is never reassigned."""
        key, owner = self.owner_scope(name, pos, table)
        return owner is not None and name in owner.params and key not in table

    def find_context_vars(self):
        """Names destructured from a function parameter under a context record property name.

        Covers ``const { newRecord, oldRecord: before } = context;`` when ``context`` is a
        parameter, and destructured parameters such as ``function beforeSubmit({ newRecord })``.
        """
        src = self.src
        m = src.masked
        ctx = self.rules.get("context_record_properties", {})
        found = {}
        piece_re = re.compile(r"(" + IDENT + r")(?:\s*:\s*(" + IDENT + r"))?\s*(?:=.*)?", re.S)

        def read(brace, scope_id):
            close_p = src.match.get(brace)
            if close_p is None:
                return
            for a, b in split_top_level(m, brace + 1, close_p, src.match):
                km = piece_re.fullmatch(m[a:b].strip())
                if km and km.group(1) in ctx:
                    found[(scope_id, km.group(2) or km.group(1))] = ctx[km.group(1)]

        source_re = re.compile(r"\s*=\s*(" + IDENT + r")[ \t]*(?=[;,\n)]|$)")
        for mm in re.finditer(NOT_MEMBER + r"(?:var|let|const)\s*(?=\{)", m):
            brace = mm.end()
            close_p = src.match.get(brace)
            if close_p is None:
                continue
            sm = source_re.match(m, close_p + 1)
            if not sm or not self.is_plain_param(sm.group(1), mm.start(), {}):
                continue
            chain = self.scopes_at(mm.start())
            read(brace, chain[0].id if chain else 0)
        for sc in self.scopes:
            if sc.kind == "catch" or not sc.param_span:
                continue
            a, b = sc.param_span
            for pa, pb in split_top_level(m, a, b, src.match):
                j = src.skip_ws(pa)
                if j < pb and m[j] == "{":
                    read(j, sc.id)
        self.ctx_vars = found

    def resolve_chain(self, pos, table):
        head, segs, _ = self.walk_chain(pos)
        res = {"head": head, "segs": segs, "checks": [], "final": None, "factory": None,
               "var_key": None, "promise": None, "base_idx": 0}
        objects = self.catalog["objects"]
        ctx = self.rules.get("context_record_properties", {})
        cur = None
        idx = 0
        alias = self.bound_alias(head, pos)
        if alias is not None:
            mod = self.catalog["modules"].get(alias["path"])
            if segs and segs[0]["name"] == "default" and not segs[0]["called"]:
                # compiled default import: alias.default.load(...) is alias.load(...)
                head = head + ".default"
                segs = segs[1:]
                res["head"], res["segs"] = head, segs
            if not mod or not segs:
                return res
            s0 = segs[0]
            rtype = mod["returns"].get(s0["name"])
            if rtype is None:
                return res
            if s0["called"]:
                cur = rtype
                idx = 1
                res["factory"] = {"key": "%s.%s" % (alias["path"], s0["name"]),
                                  "open": s0["open"], "close": s0["close"]}
            elif len(segs) == 2 and segs[1]["name"] == "promise" and segs[1]["called"] \
                    and s0["name"] in mod["promise"]:
                res["promise"] = rtype
                return res
            else:
                return res
        elif head in self.aliases and self.aliases[head]["misbound"]:
            return res
        else:
            key, vtype = self.lookup_var(head, pos, table)
            if vtype:
                cur = vtype
                res["var_key"] = key
            elif self.is_plain_param(head, pos, table):
                # context.newRecord: a context record property read from a function parameter.
                for k, s in enumerate(segs):
                    if s["called"]:
                        break
                    if s["name"] in ctx:
                        cur = ctx[s["name"]]
                        idx = k + 1
                        break
                if cur is None:
                    return res
            else:
                return res
        res["base_idx"] = idx
        while idx < len(segs) and cur:
            s = segs[idx]
            res["checks"].append((cur, idx))
            obj = objects.get(cur) or {}
            cur = obj.get("returns", {}).get(s["name"]) if s["called"] else None
            idx += 1
        if idx == len(segs):
            res["final"] = cur
        return res

    def factory_mode(self, factory):
        """'standard', 'dynamic' or 'unknown' for a record factory call."""
        if factory["key"] not in self.rules.get("standard_mode_factories", []):
            return "unknown"
        args = self.src.masked[factory["open"] + 1:factory["close"]].strip()
        if not args.startswith("{") or "..." in args:
            return "unknown"
        mm = re.search(r"(?<![\w$.])isDynamic\s*:\s*([^\s,}]+)", args)
        if mm:
            value = mm.group(1)
            if value in ("true", "!0"):
                return "dynamic"
            if value in ("false", "!1"):
                return "standard"
            return "unknown"
        if re.search(r"(?<![\w$.])isDynamic\s*[,}]", args):
            return "unknown"
        return "standard"

    def chain_text(self, head, segs, upto):
        out = head
        for s in segs[:upto + 1]:
            out += "." + s["name"]
            if s["called"] and s is not segs[upto]:
                out += "()"
        return out

    def check_objects(self):
        src = self.src
        m = src.masked
        objects = self.catalog["objects"]
        legacy = self.rules.get("legacy_object_methods", {})
        ignored = set(self.rules.get("ignored_object_members", []))
        dyn_methods = set(self.rules.get("dynamic_mode_methods", []))
        self.find_context_vars()

        assign_re = re.compile(NOT_MEMBER + r"(" + IDENT + r")\s*=(?![=>])\s*")
        assigns = []
        for mm in assign_re.finditer(m):
            name = mm.group(1)
            if name in ("var", "let", "const", "return"):
                continue
            chain = self.scopes_at(mm.start())
            key = None
            for sc in chain:
                if name in sc.params or name in sc.locals:
                    key = (sc.id, name)
                    break
            if key is None:
                key = (chain[0].id if chain else 0, name)
            assigns.append((key, mm.end()))

        def rhs(pos, table):
            i = pos
            am = re.compile(r"await\s+").match(m, i)
            awaited = bool(am)
            if am:
                i = am.end()
            if not IDENT_RE.match(m, i):
                return None, None
            res = self.resolve_chain(i, table)
            if res["promise"]:
                return (res["promise"] if awaited else None), None
            mode = None
            if res["factory"] and len(res["segs"]) == 1:
                mode = self.factory_mode(res["factory"])
            return res["final"], mode

        table = {}
        modes = {}
        for _ in range(4):
            seen = {}
            seen_modes = {}
            for key, pos in assigns:
                vtype, mode = rhs(pos, table)
                seen.setdefault(key, []).append(vtype)
                seen_modes.setdefault(key, []).append(mode)
            new_table = {}
            for key, types in seen.items():
                first = types[0]
                new_table[key] = first if first and all(t == first for t in types) else None
            modes = {k: v for k, v in seen_modes.items()
                     if new_table.get(k) and all(x == "standard" for x in v)}
            if new_table == table:
                break
            table = new_table

        start_re = re.compile(NOT_MEMBER + r"(" + IDENT + r")(?=\s*\??\.(?!\.))")
        for mm in start_re.finditer(m):
            res = self.resolve_chain(mm.start(), table)
            if not res["checks"]:
                continue
            head, segs = res["head"], res["segs"]
            inline_mode = self.factory_mode(res["factory"]) if res["factory"] else None
            for otype, idx in res["checks"]:
                seg = segs[idx]
                member = seg["name"]
                line = src.line_of(seg["pos"])
                shown = self.chain_text(head, segs, idx)
                obj = objects.get(otype)
                if obj is None or member in ignored:
                    continue
                short = otype.split(".")[-1]
                known = obj["methods"] + obj["properties"]
                if member in known:
                    self.inv("object member", shown, line, "valid", detail=otype)
                    if member in dyn_methods and seg["called"] and idx == res["base_idx"]:
                        standard = (res["var_key"] in modes) if res["var_key"] else (
                            inline_mode == "standard")
                        if standard:
                            owner = shown[:len(shown) - len(member) - 1]
                            self.add("ST011", "unverified", "record mode", owner + " (standard mode)",
                                     line,
                                     "Dynamic mode methods (selectLine, selectNewLine, commitLine and "
                                     "the current-sublist setters) are called on a record that is "
                                     "loaded or created in the same function without isDynamic: true.",
                                     severity="warning",
                                     advice="add isDynamic: true to the load or create call, or use "
                                            "the standard mode methods such as setSublistValue and "
                                            "insertLine")
                    continue
                old = legacy.get(otype, {}).get(member)
                if old:
                    target = shown[:len(shown) - len(member)] + old
                    if "(property)" in old or "(options)" in old:
                        tail = ("The 2.x form is not a method call with the same shape, so rewrite "
                                "the expression.")
                    else:
                        tail = ("Check the argument shape after renaming, because 2.x methods take an "
                                "options object.")
                    self.add("ST010", "invalid", "object member", shown, line,
                             "'%s' is a SuiteScript 1.0 style name. A 2.x %s has no such member. %s"
                             % (member, short, tail), target)
                    continue
                near = close_names(member, known, self.cutoff)
                self.add("ST010", "unverified", "object member", shown, line,
                         "'%s' is not in the catalog member list for %s. Look it up before keeping it."
                         % (member, otype),
                         " or ".join("%s.%s" % (short, c) for c in near) if near else None)

    # -- entry points (ST005) --------------------------------------------

    def object_keys(self, brace):
        """Keys of the object literal that opens at ``brace``. Returns (keys, opaque)."""
        src = self.src
        m = src.masked
        close_p = src.match.get(brace)
        if close_p is None:
            return [], True
        keys = []
        opaque = False
        for a, b in split_top_level(m, brace + 1, close_p, src.match):
            piece = m[a:b]
            stripped = piece.strip()
            if not stripped:
                continue
            q = a + (len(piece) - len(piece.lstrip()))
            line = src.line_of(q)
            if stripped.startswith("...") or stripped.startswith("["):
                opaque = True
                continue
            if m[q] in "\"'":
                value = src.strings.get(q)
                if value is not None:
                    keys.append((value, line))
                continue
            km = re.match(r"(?:(?:async|get|set|static)\s+)?\*?\s*(" + IDENT + r")", stripped)
            if km:
                keys.append((km.group(1), line))
            else:
                opaque = True
        return keys, opaque

    def find_returned(self):
        """Returns (keys, opaque, line, found) for the object the module returns."""
        src = self.src
        m = src.masked
        if self.object_module_pos is not None:
            keys, opaque = self.object_keys(self.object_module_pos)
            return keys, opaque, src.line_of(self.object_module_pos), True
        if not self.callback:
            return [], True, 1, False
        scope = self.callback["scope"]
        if scope.kind == "arrow-expr":
            j = src.skip_ws(scope.start)
            if j < len(m) and m[j] == "(":
                j = src.skip_ws(j + 1)
            if j < len(m) and m[j] == "{":
                keys, opaque = self.object_keys(j)
                return keys, opaque, src.line_of(j), True
            return [], True, src.line_of(scope.start), False
        last = None
        for mm in re.finditer(NOT_MEMBER + r"return\b", m[scope.start:scope.end]):
            pos = scope.start + mm.start()
            chain = self.scopes_at(pos)
            if chain and chain[0].id == scope.id:
                last = scope.start + mm.end()
        if last is None:
            exported = self.exports_keys(scope)
            if exported:
                return exported, False, exported[0][1], True
            return [], False, src.line_of(scope.start), False
        j = src.skip_ws(last)
        line = src.line_of(j)
        if j < len(m) and m[j] == "{":
            keys, opaque = self.object_keys(j)
            return keys, opaque, line, True
        im = IDENT_RE.match(m, j)
        if im:
            k = src.skip_ws(im.end())
            if k >= len(m) or m[k] in ";}":
                var = re.escape(im.group(0))
                keys = []
                opaque = False
                found = False
                body = m[scope.start:scope.end]
                for dm in re.finditer(NOT_MEMBER + var + r"\s*=\s*\{", body):
                    brace = scope.start + dm.end() - 1
                    got, op = self.object_keys(brace)
                    keys.extend(got)
                    opaque = opaque or op
                    found = True
                for dm in re.finditer(NOT_MEMBER + var + r"\s*\.\s*(" + IDENT + r")\s*=(?!=)", body):
                    keys.append((dm.group(1), src.line_of(scope.start + dm.start())))
                    found = True
                for dm in re.finditer(NOT_MEMBER + var + r"\s*\[\s*(?=[\"'])", body):
                    q = scope.start + dm.end()
                    if src.strings.get(q) is not None:
                        keys.append((src.strings[q], src.line_of(q)))
                        found = True
                if found:
                    return keys, opaque, line, True
        return [], True, line, True

    def exports_keys(self, scope):
        """Keys assigned on the AMD ``exports`` object, the form compiled TypeScript uses."""
        name = None
        for dep in self.deps:
            if dep["path"] == "exports" and dep.get("param"):
                name = dep["param"]
        listed = [d for d in self.deps if not d.get("inline")]
        if name is None and not listed and "exports" in self.callback["params"]:
            name = "exports"
        if name is None:
            return []
        seen = {}
        body = self.src.masked[scope.start:scope.end]
        for dm in re.finditer(NOT_MEMBER + re.escape(name) + r"\s*\.\s*(" + IDENT + r")\s*=(?!=)", body):
            seen[dm.group(1)] = self.src.line_of(scope.start + dm.start())
        return sorted(seen.items(), key=lambda kv: kv[1])

    def check_entry_points(self):
        keys, opaque, line, found = self.find_returned()
        self.returned_keys = keys
        if not self.script_type:
            for key, kline in keys:
                self.inv("returned key", key, kline, "valid", detail="custom module export, not checked")
            return
        tdef = self.rules["script_types"][self.script_type]
        allowed = tdef.get("entry_points")
        stype = self.script_type
        if allowed is None:
            for key, kline in keys:
                self.inv("entry point", key, kline, "valid",
                         detail="entry points for %s are not in rules.json" % stype)
            return
        if not found and not keys:
            if self.callback and not opaque:
                self.add("ST005", "invalid", "entry point", "(no return)", line,
                         "The define callback returns nothing, so the script exposes no entry point. "
                         "Allowed for %s: %s." % (stype, ", ".join(allowed)))
            else:
                self.add("ST005", "unverified", "entry point", "(returned object not readable)", line,
                         "Could not read what the module returns, so entry points were not checked. "
                         "Allowed for %s: %s." % (stype, ", ".join(allowed)))
            return
        if opaque and not keys:
            self.add("ST005", "unverified", "entry point", "(returned object not readable)", line,
                     "The module returns something other than a plain object literal, so entry "
                     "points were not checked. Allowed for %s: %s." % (stype, ", ".join(allowed)))
            return

        generic = set(self.rules.get("generic_entry_point_names", []))
        hints = self.rules.get("entry_point_hints", {})
        owners = {}
        for tname, other in self.rules["script_types"].items():
            for ep in other.get("entry_points") or []:
                owners.setdefault(ep, []).append(tname)
        client_cut = float(self.rules.get("limits", {}).get("client_extra_key_cutoff", 0.85))
        extra_ok = bool(tdef.get("extra_keys_common"))
        present = [k for k, _ in keys if k in allowed]
        extra_keys = tdef.get("extra_keys", [])
        for key, kline in keys:
            if key in allowed:
                self.inv("entry point", key, kline, "valid", detail=stype)
                continue
            if key in extra_keys:
                self.inv("returned key", key, kline, "valid", detail="documented extra key for " + stype)
                continue
            hint = hints.get(key)
            if hint not in allowed:
                hint = None
            near = close_names(key, allowed, client_cut if extra_ok else self.cutoff, n=2)
            # A hint is a known wrong name with one right answer, so it is the only suggestion.
            names = [hint] if hint else near[:2]
            if key in owners and key not in generic and not names:
                self.add("ST005", "invalid", "entry point", key, kline,
                         "'%s' is an entry point of %s, not of %s. A script file can implement one "
                         "script type only." % (key, ", ".join(owners[key]), stype))
            elif extra_ok and hint and not near and present:
                # The script already has real entry points, so a name such as onSave is more likely
                # a function the page calls (a button handler) than a mistyped entry point.
                self.add("ST005", "unverified", "entry point", key, kline,
                         "'%s' is not an entry point of %s. The script returns other entry points, "
                         "and a client script can export extra functions such as button handlers, "
                         "so this may be intentional. If it was meant to be the entry point, the "
                         "name is '%s'. Renaming it changes when the function runs."
                         % (key, stype, hint), hint)
            elif names:
                self.add("ST005", "invalid", "entry point", key, kline,
                         "'%s' is not an entry point of %s. Allowed: %s."
                         % (key, stype, ", ".join(allowed)), " or ".join(names))
            elif extra_ok:
                self.add("ST005", "unverified", "entry point", key, kline,
                         "'%s' is not an entry point of %s. An extra exported function (for example "
                         "a button handler) can be intentional, so confirm it is not a mistyped "
                         "entry point. Allowed: %s." % (key, stype, ", ".join(allowed)))
            else:
                self.add("ST005", "unverified", "entry point", key, kline,
                         "'%s' is not an entry point of %s and is not close to one. NetSuite does "
                         "not call it. Confirm it is not a mistyped entry point, or remove it from "
                         "the returned object. Allowed: %s." % (key, stype, ", ".join(allowed)))
        if not present and not opaque:
            self.add("ST005", "invalid", "entry point", "(none for %s)" % stype, line,
                     "The returned object has no entry point that %s allows. Allowed: %s."
                     % (stype, ", ".join(allowed)))
        elif present and not opaque:
            for req in tdef.get("required", []):
                if req not in present:
                    self.add("ST005", "invalid", "entry point", req, line,
                             "%s needs the '%s' entry point and the returned object does not have it."
                             % (stype, req))
            one_of = tdef.get("one_of")
            if one_of and not any(k in present for k in one_of):
                self.add("ST005", "invalid", "entry point", " or ".join(one_of), line,
                         "%s needs at least one of: %s." % (stype, ", ".join(one_of)))

    # -- 1.0 names (ST007) and syntax (ST008) ----------------------------

    def check_legacy_names(self):
        table = self.rules.get("nlapi_map", {})
        for mm in re.finditer(NOT_MEMBER + r"(nl(?:api|obj)[A-Z]\w*)(?!\s*:)", self.src.masked):
            name = mm.group(1)
            mapped = table.get(name)
            suggestion = advice = None
            if mapped and all(re.fullmatch(r"[\w.$()]+", part) for part in re.split(r", | or ", mapped)):
                suggestion = mapped
            elif mapped:
                advice = "2.x equivalent: " + mapped
            self.add("ST007", "invalid", "1.0 name", name, self.src.line_of(mm.start()),
                     "SuiteScript 1.0 name in a 2.x module. 1.0 APIs cannot be called from 2.x "
                     "scripts.", suggestion, advice=advice)

    def check_syntax(self):
        api = self.api_version
        if api not in ("2.0", "2.x"):
            return
        m = self.src.masked
        features = [
            ("arrow function", r"=>"),
            ("let declaration", NOT_MEMBER + r"let\s+[A-Za-z_$\[{]"),
            ("const declaration", NOT_MEMBER + r"const\s+[A-Za-z_$\[{]"),
            ("class declaration", NOT_MEMBER + r"class\s+" + IDENT + r"\s*(?:extends\b[^{]*)?\{"),
            ("async or await", NOT_MEMBER + r"(?:async\s+(?:function\b|\(|" + IDENT + r"\s*(?:=>|\())"
                               r"|await\s+[A-Za-z_$(\[])"),
            ("spread or rest syntax", r"\.\.\."),
            ("optional chaining", r"\?\.(?!\d)"),
            ("nullish coalescing", r"\?\?"),
            ("for...of loop", NOT_MEMBER + r"for\s*(?:await\s*)?\(\s*(?:(?:var|let|const)\s+)?"
                              r"[\w$\[\]{},:\s]+?\sof\s+(?!in\b)"),
            ("destructuring declaration", NOT_MEMBER + r"var\s*[\[{]"),
            ("exponent operator", r"\*\*"),
        ]
        hits = []
        for label, pattern in features:
            lines = sorted({self.src.line_of(mm.start()) for mm in re.finditer(pattern, m)})
            if lines:
                hits.append((label, lines))
        if self.src.templates:
            hits.append(("template literal", sorted({self.src.line_of(p) for p in self.src.templates})))
        defaults = set()
        for sc in self.scopes:
            if sc.kind not in ("function", "arrow", "arrow-expr") or not sc.param_span:
                continue
            a, b = sc.param_span
            for pa, pb in split_top_level(m, a, b, self.src.match):
                eq = re.search(r"=(?![=>])", m[pa:pb])
                if eq:
                    defaults.add(self.src.line_of(pa + eq.start()))
        if defaults:
            hits.append(("default parameter value", sorted(defaults)))
        client = self.script_type == "ClientScript"
        for label, lines in hits:
            for line in lines:
                if api == "2.0" and not client:
                    self.add("ST008", "invalid", "syntax", label, line,
                             "SuiteScript 2.1 syntax in a file annotated @NApiVersion 2.0. Server "
                             "scripts on 2.0 are documented as ECMAScript 5.1.",
                             advice="change the annotation to @NApiVersion 2.1. Rewriting in ES5.1 "
                                    "keeps the file on 2.0, which NetSuite plans to retire (verify "
                                    "the date in the current help)")
                elif api == "2.0":
                    self.add("ST008", "unverified", "syntax", label, line,
                             "SuiteScript 2.1 syntax in a client script annotated @NApiVersion 2.0. "
                             "The browser may accept it, but it is outside what 2.0 documents.",
                             advice="change the annotation to @NApiVersion 2.1", severity="warning")
                else:
                    self.add("ST008", "unverified", "syntax", label, line,
                             "SuiteScript 2.1 syntax under @NApiVersion 2.x. Whether 2.x runs as 2.0 "
                             "or 2.1 depends on the account setting, so verify it or pin 2.1.",
                             advice="pin @NApiVersion 2.1", severity="warning")

    # -- result ----------------------------------------------------------

    def to_dict(self):
        order = {"annotation": 0, "define": 1, "module": 2, "custom module": 3, "member": 4, "enum": 5,
                 "object member": 6, "record mode": 7, "entry point": 8, "returned key": 9, "1.0 name": 10,
                 "syntax": 11}
        inv = sorted(self.inventory.values(),
                     key=lambda x: (order.get(x["kind"], 99), x["lines"][0] if x["lines"] else 0, x["name"]))
        findings = sorted(self.findings.values(),
                          key=lambda f: (-STATUS_RANK[f["status"]], f["line"], f["rule"], f["name"]))
        return {
            "path": self.rel,
            "file_type": "script",
            "api_version": self.api_version,
            "script_type": self.script_type,
            "module_scope": self.module_scope,
            "role": "entry point script" if self.script_type or self.script_type_raw else "custom module",
            "inventory": inv,
            "findings": findings,
        }


# ---------------------------------------------------------------------------
# File system helpers and SDF checks (ST012)
# ---------------------------------------------------------------------------

def resolve_exact(base, parts):
    """Walk ``parts`` under ``base`` comparing names with exact case.

    Returns ('exact', path), ('case', actual_relative_path) or ('missing', None).
    """
    cur = Path(base)
    actual = []
    exact = True
    for part in parts:
        if part == "..":
            cur = cur.parent
            actual.append("..")
            continue
        try:
            names = os.listdir(str(cur))
        except OSError:
            return "missing", None
        if part in names:
            chosen = part
        else:
            lowered = [x for x in names if x.lower() == part.lower()]
            if not lowered:
                return "missing", None
            chosen = lowered[0]
            exact = False
        actual.append(chosen)
        cur = cur / chosen
    if not cur.is_file():
        return "missing", None
    return ("exact", str(cur)) if exact else ("case", "/".join(actual))


class NotUtf8(ValueError):
    """The file is not UTF-8 text, so its content cannot be checked."""


def read_text(path, max_bytes):
    size = path.stat().st_size
    if size > max_bytes:
        raise ValueError("larger than %d bytes" % max_bytes)
    data = path.read_bytes()
    head = data[:4096]
    if data[:2] in (b"\xff\xfe", b"\xfe\xff") or (head and head.count(b"\x00") * 5 > len(head)):
        raise NotUtf8("not UTF-8 text (looks like UTF-16). Save the file as UTF-8 and rerun")
    return data.decode("utf-8", errors="replace")


def skip_entry(rel, reason, unchecked=False):
    """One row of the skipped list. ``unchecked`` marks a file that should have been checked."""
    return {"path": rel, "reason": reason, "unchecked": bool(unchecked)}


def find_sdf_root(target):
    """Directory that holds both Objects and FileCabinet, at or below ``target`` (depth 3)."""
    if not target.is_dir():
        return None
    queue = [(target, 0)]
    while queue:
        cur, depth = queue.pop(0)
        try:
            names = sorted(os.listdir(str(cur)))
        except OSError:
            continue
        if "Objects" in names and "FileCabinet" in names \
                and (cur / "Objects").is_dir() and (cur / "FileCabinet").is_dir():
            return cur
        if depth < 3:
            for name in names:
                child = cur / name
                if name not in SKIP_DIRS and not name.startswith(".") and child.is_dir() \
                        and not child.is_symlink():
                    queue.append((child, depth + 1))
    return None


class XmlReport:
    def __init__(self, rel):
        self.rel = rel
        self.findings = []
        self.inventory = []
        self.object_type = None

    def add(self, status, name, line, message, suggestion=None, severity=None, advice=None):
        if severity is None:
            severity = "error" if status == "invalid" else "lookup"
        self.findings.append({"file": self.rel, "rule": "ST012", "status": status, "severity": severity,
                              "kind": "sdf", "name": name, "line": line, "lines": [line],
                              "message": message, "suggestion": suggestion, "advice": advice})
        self.inv(name, line, status)

    def inv(self, name, line, status, detail=""):
        for item in self.inventory:
            if item["name"] == name:
                if STATUS_RANK[status] > STATUS_RANK[item["status"]]:
                    item["status"] = status
                    item["rules"] = ["ST012"]
                return
        item = {"kind": "sdf", "name": name, "lines": [line], "status": status, "detail": detail}
        if status != "valid":
            item["rules"] = ["ST012"]
        self.inventory.append(item)

    def to_dict(self):
        self.findings.sort(key=lambda f: (-STATUS_RANK[f["status"]], f["line"], f["name"]))
        return {"path": self.rel, "file_type": "sdf object", "api_version": None,
                "script_type": self.object_type, "module_scope": None,
                "role": "SDF script object" if self.object_type else "SDF object file, not parsed",
                "inventory": self.inventory, "findings": self.findings}


def check_script_id(report, value, line, prefix, sdf_rules, what):
    max_len = int(sdf_rules.get("script_id_max_length", 40))
    charset = sdf_rules.get("script_id_charset", "^[a-z0-9_]+$")
    ok = True
    if not value.startswith(prefix):
        report.add("invalid", "scriptid " + value, line,
                   "A %s id must start with '%s'." % (what, prefix), prefix + "_" + value.lstrip("_"))
        ok = False
    if len(value) > max_len:
        report.add("invalid", "scriptid " + value, line,
                   "The id is %d characters long. The limit in rules.json is %d (verify against the "
                   "current SDF XML reference)." % (len(value), max_len))
        ok = False
    if not re.match(charset, value):
        report.add("unverified", "scriptid " + value, line,
                   "The id has characters outside lowercase letters, digits and underscores. The "
                   "character rule is not confirmed from documentation, so check it.",
                   re.sub(r"[^a-z0-9_]", "_", value.lower()), severity="warning")
        ok = False
    if ok:
        report.inv("scriptid " + value, line, "valid")


def check_sdf(sdf_root, scan_root, analyses, rules, max_bytes):
    """ST012: script object XML files against the File Cabinet. Returns (reports, skipped)."""
    types = rules["script_types"]
    by_object = {t["sdf_object"]: name for name, t in types.items() if t.get("sdf_object")}
    sdf_rules = rules.get("sdf", {})
    objects_dir = sdf_root / "Objects"
    fc_root = sdf_root / "FileCabinet"
    reports = []
    skipped = []
    xml_files = []
    for dirpath, dirnames, filenames in os.walk(str(objects_dir)):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for fn in sorted(filenames):
            if fn.lower().endswith(".xml"):
                xml_files.append(Path(dirpath) / fn)
    for xml_path in xml_files:
        rel = rel_posix(xml_path, scan_root)
        try:
            text = read_text(xml_path, max_bytes).replace("\r\n", "\n").replace("\r", "\n")
        except (OSError, ValueError) as exc:
            skipped.append(skip_entry(rel, "could not read: %s" % exc, unchecked=True))
            continue
        if "<!DOCTYPE" in text or "<!ENTITY" in text:
            report = XmlReport(rel)
            reports.append(report)
            first = min(pos for pos in (text.find("<!DOCTYPE"), text.find("<!ENTITY")) if pos >= 0)
            report.add("unverified", "XML document type declaration", text.count("\n", 0, first) + 1,
                       "The file has a DOCTYPE or ENTITY declaration, which SDF object files normally "
                       "do not have. The tool does not parse such files, so this object was not "
                       "checked.",
                       severity="warning", advice="remove the declaration and rerun")
            continue
        try:
            root = ET.fromstring(text.lstrip("\ufeff"))
        except ET.ParseError as exc:
            # A file under Objects that is not well-formed XML cannot be read by SDF either.
            report = XmlReport(rel)
            reports.append(report)
            line = exc.position[0] if getattr(exc, "position", None) else 1
            report.add("invalid", "XML parse error", line,
                       "The file is not well-formed XML (%s), so the object cannot be read. Nothing "
                       "else in this file was checked." % exc,
                       advice="fix the XML near the reported line, for example a closing tag that "
                              "does not match its opening tag")
            continue
        if root.tag not in by_object:
            continue
        expected = by_object[root.tag]
        report = XmlReport(rel)
        report.object_type = root.tag
        reports.append(report)

        def line_of(pattern, default=1):
            mm = re.search(pattern, text)
            return text.count("\n", 0, mm.start()) + 1 if mm else default

        scriptid = root.get("scriptid")
        id_line = line_of(r"<" + re.escape(root.tag) + r"\b")
        if not scriptid:
            report.add("invalid", "scriptid", id_line,
                       "The <%s> element has no scriptid attribute." % root.tag)
        else:
            check_script_id(report, scriptid, id_line, sdf_rules.get("script_id_prefix", "customscript"),
                            sdf_rules, "script")
            if xml_path.stem != scriptid:
                report.add("invalid", "file name " + xml_path.name, id_line,
                           "The object file name must match its scriptid.", scriptid + ".xml")
        for dep in root.iter("scriptdeployment"):
            dep_id = dep.get("scriptid")
            if dep_id:
                check_script_id(report, dep_id, line_of(r'scriptid="' + re.escape(dep_id) + r'"'),
                                sdf_rules.get("deployment_id_prefix", "customdeploy"), sdf_rules,
                                "deployment")

        node = root.find("scriptfile")
        sf_line = line_of(r"<scriptfile\b")
        if node is None or not (node.text or "").strip():
            report.add("invalid", "scriptfile", id_line, "The object has no <scriptfile> value.")
            continue
        raw = node.text.strip()
        name = "scriptfile " + raw
        ref = raw
        if ref.startswith("[") and ref.endswith("]"):
            ref = ref[1:-1].strip()
        else:
            report.add("unverified", name, sf_line,
                       "The path is not wrapped in square brackets. SDF file references are written "
                       "as [/SuiteScripts/file.js].", "[%s]" % ref, severity="warning")
        if not ref.lower().endswith(".js"):
            report.add("invalid", name, sf_line, "The scriptfile must reference a .js file.")
            continue
        parts = [p for p in ref.replace("\\", "/").split("/") if p not in ("", ".")]
        state, actual = resolve_exact(fc_root, parts)
        js_path = None
        if state == "exact":
            js_path = Path(actual)
            report.inv(name, sf_line, "valid")
        elif state == "case":
            js_path = fc_root.joinpath(*actual.split("/"))
            report.add("invalid", name, sf_line,
                       "The path matches a file only when letter case is ignored. Write the path "
                       "with the exact case of the file under FileCabinet.", "[/%s]" % actual)
        else:
            report.add("invalid", name, sf_line, "No such file under FileCabinet.")
        if js_path is None:
            continue
        # SuiteScript 1.0 objects name their entry functions in elements such as
        # <beforeloadfunction> or <defaultfunction>. A 2.x object has none of them.
        legacy_tags = sorted(child.tag for child in root
                             if isinstance(child.tag, str) and child.tag.endswith("function")
                             and (child.text or "").strip())
        analysis = analyses.get(os.path.normcase(str(js_path.resolve())))
        checked = analysis is not None
        if analysis is None:
            try:
                analysis = FileAnalysis(rel_posix(js_path, scan_root), js_path,
                                        read_text(js_path, max_bytes), {"modules": {}, "objects": {}},
                                        rules)
                analysis.detect()
            except (OSError, ValueError):
                continue
            except Exception:  # an odd file must not stop the SDF checks
                continue
            declared = analysis.tag_value("NScriptType")[0]
            lower = {k.lower(): k for k in types}
            declared = lower.get((declared or "").lower(), declared)
        else:
            declared = analysis.script_type or analysis.script_type_raw
        if not declared and not analysis.is_module:
            # No define() or require() call and no 2.x annotation: a SuiteScript 1.0 file. Such
            # files carry no JSDoc tags and are legitimate script objects.
            report.inv("object type " + root.tag, id_line, "valid",
                       detail="SuiteScript 1.0 file, type not checked")
        elif not declared and legacy_tags:
            report.add("unverified", "object type " + root.tag, id_line,
                       "The object names SuiteScript 1.0 entry functions (%s), but the referenced "
                       "file has a define() or require() call and no @NScriptType. Check which "
                       "SuiteScript version this script uses."
                       % ", ".join("<%s>" % t for t in legacy_tags), severity="warning",
                       advice="for a 2.x script add @NScriptType %s and remove the function "
                              "elements. For a 1.0 script leave the file without JSDoc tags"
                              % expected)
        elif not declared:
            if checked:
                analysis.check_missing_script_type(referenced_by=rel)
            report.add("invalid", "object type " + root.tag, id_line,
                       "The referenced file has no @NScriptType, so it cannot back a <%s> object."
                       % root.tag, "@NScriptType " + expected)
        elif declared != expected:
            report.add("invalid", "object type " + root.tag, id_line,
                       "The object is <%s> but the referenced file declares @NScriptType %s. A <%s> "
                       "object needs @NScriptType %s." % (root.tag, declared, root.tag, expected),
                       advice="change the annotation to @NScriptType %s, or use the object type that "
                              "matches %s" % (expected, declared))
        else:
            report.inv("object type " + root.tag, id_line, "valid", detail="@NScriptType " + declared)
    return reports, skipped


# ---------------------------------------------------------------------------
# Loading, scanning, reporting
# ---------------------------------------------------------------------------

def rel_posix(path, root):
    try:
        rel = Path(path).resolve().relative_to(Path(root).resolve())
        text = rel.as_posix()
        return text if text != "." else Path(path).name
    except ValueError:
        return Path(path).as_posix()


def load_json(path, label):
    p = Path(path)
    if not p.is_file():
        raise InputError("%s file not found: %s" % (label, path))
    try:
        data = json.loads(p.read_bytes().decode("utf-8", errors="replace").lstrip("\ufeff"))
    except ValueError as exc:
        raise InputError("%s file is not valid JSON: %s (%s)" % (label, path, exc))
    if not isinstance(data, dict):
        raise InputError("%s file must contain a JSON object: %s" % (label, path))
    return data


def need_strings(value, where):
    """``value`` must be a list of strings. Raises InputError that names the key."""
    if not isinstance(value, list) or not all(isinstance(x, str) for x in value):
        raise InputError("%s must be a list of strings" % where)


def need_string_map(value, where):
    """``value`` must be an object whose values are strings."""
    if not isinstance(value, dict) or not all(isinstance(x, str) for x in value.values()):
        raise InputError("%s must be an object with string values" % where)


def validate_catalog(catalog):
    for key in ("release", "checked_date", "modules", "objects"):
        if key not in catalog:
            raise InputError("catalog is missing the '%s' key" % key)
    for key in ("release", "checked_date"):
        if not isinstance(catalog[key], str):
            raise InputError("catalog '%s' must be a string" % key)
    if not isinstance(catalog["modules"], dict) or not catalog["modules"]:
        raise InputError("catalog 'modules' must be a non-empty object")
    if not isinstance(catalog["objects"], dict):
        raise InputError("catalog 'objects' must be an object")
    need_strings(catalog.setdefault("unlisted_prefixes", []), "catalog 'unlisted_prefixes'")
    for name, mod in catalog["modules"].items():
        if not isinstance(mod, dict) or mod.get("side") not in SIDES:
            raise InputError("catalog module %s needs a side of %s" % (name, ", ".join(SIDES)))
        if not isinstance(mod.get("complete"), bool):
            raise InputError("catalog module %s needs a boolean 'complete' flag" % name)
        for key in ("methods", "properties", "objects", "promise"):
            need_strings(mod.setdefault(key, []), "catalog module %s: '%s'" % (name, key))
        need_string_map(mod.setdefault("returns", {}), "catalog module %s: 'returns'" % name)
        if "deprecated" in mod and not isinstance(mod["deprecated"], str):
            raise InputError("catalog module %s: 'deprecated' must be a string" % name)
        if not isinstance(mod.setdefault("enums", {}), dict):
            raise InputError("catalog module %s: 'enums' must be an object" % name)
        for ename, edef in mod["enums"].items():
            if not isinstance(edef, dict):
                raise InputError("catalog enum %s.%s must be an object with a 'values' list" % (name, ename))
            need_strings(edef.setdefault("values", []), "catalog enum %s.%s: 'values'" % (name, ename))
            if not isinstance(edef.setdefault("complete", False), bool):
                raise InputError("catalog enum %s.%s: 'complete' must be true or false" % (name, ename))
    for name, obj in catalog["objects"].items():
        if not isinstance(obj, dict):
            raise InputError("catalog object %s must be an object" % name)
        for key in ("methods", "properties", "promise"):
            need_strings(obj.setdefault(key, []), "catalog object %s: '%s'" % (name, key))
        need_string_map(obj.setdefault("returns", {}), "catalog object %s: 'returns'" % name)
        if not isinstance(obj.setdefault("complete", False), bool):
            raise InputError("catalog object %s: 'complete' must be true or false" % name)
    return catalog


def validate_rules(rules):
    for key in ("api_versions", "module_scopes", "annotation_tags", "script_types"):
        if key not in rules:
            raise InputError("rules file is missing the '%s' key" % key)
    for key in ("api_versions", "module_scopes", "annotation_tags"):
        need_strings(rules[key], "rules '%s'" % key)
        if not rules[key]:
            raise InputError("rules '%s' must not be empty" % key)
    for key in ("generic_entry_point_names", "standard_mode_factories", "dynamic_mode_methods",
                "ignored_object_members", "context_record_parameter_names"):
        need_strings(rules.setdefault(key, []), "rules '%s'" % key)
    for key in ("entry_point_hints", "nlapi_map", "context_record_properties", "global_modules"):
        need_string_map(rules.setdefault(key, {}), "rules '%s'" % key)
    for key in ("member_hints", "legacy_object_methods"):
        if not isinstance(rules.setdefault(key, {}), dict):
            raise InputError("rules '%s' must be an object" % key)
        for owner, table in rules[key].items():
            need_string_map(table, "rules '%s': %s" % (key, owner))
    if not isinstance(rules.setdefault("enum_hints", {}), dict):
        raise InputError("rules 'enum_hints' must be an object")
    for owner, table in rules["enum_hints"].items():
        if not isinstance(table, dict):
            raise InputError("rules 'enum_hints': %s must be an object" % owner)
        for wrong, right in table.items():
            if not isinstance(right, str):
                need_strings(right, "rules 'enum_hints': %s.%s" % (owner, wrong))
    for key in ("sdf", "limits"):
        if not isinstance(rules.setdefault(key, {}), dict):
            raise InputError("rules '%s' must be an object" % key)
    if "account_folders" in rules["sdf"]:
        need_strings(rules["sdf"]["account_folders"], "rules 'sdf': 'account_folders'")
    for key in ("script_id_prefix", "deployment_id_prefix", "script_id_charset"):
        if key in rules["sdf"] and not isinstance(rules["sdf"][key], str):
            raise InputError("rules 'sdf': '%s' must be a string" % key)
    try:
        re.compile(rules["sdf"].get("script_id_charset", ""))
    except re.error as exc:
        raise InputError("rules 'sdf': 'script_id_charset' is not a valid pattern (%s)" % exc)
    for key in ("script_id_max_length", "max_file_bytes", "max_line_length", "suggestion_cutoff",
                "client_extra_key_cutoff"):
        holder = rules["sdf"] if key == "script_id_max_length" else rules["limits"]
        if key in holder and (isinstance(holder[key], bool) or not isinstance(holder[key], (int, float))):
            raise InputError("rules '%s' must be a number" % key)
    if not isinstance(rules["script_types"], dict) or not rules["script_types"]:
        raise InputError("rules 'script_types' must be a non-empty object")
    for name, tdef in rules["script_types"].items():
        if not isinstance(tdef, dict) or "entry_points" not in tdef:
            raise InputError("rules script type %s needs an 'entry_points' key" % name)
        if tdef["entry_points"] is not None:
            need_strings(tdef["entry_points"], "rules script type %s: 'entry_points'" % name)
        for key in ("required", "one_of", "extra_keys"):
            if key in tdef:
                need_strings(tdef[key], "rules script type %s: '%s'" % (name, key))
        if tdef.setdefault("side", "verify") not in SIDES:
            raise InputError("rules script type %s needs a side of %s" % (name, ", ".join(SIDES)))
        if tdef.setdefault("sdf_object", None) is not None and not isinstance(tdef["sdf_object"], str):
            raise InputError("rules script type %s: 'sdf_object' must be a string or null" % name)
    return rules


def collect_js(target, out_dir):
    if target.is_file():
        return [target]
    out_resolved = out_dir.resolve() if out_dir else None
    files = []
    for dirpath, dirnames, filenames in os.walk(str(target)):
        here = Path(dirpath)
        keep = []
        for d in sorted(dirnames):
            if d in SKIP_DIRS or d.startswith("."):
                continue
            if out_resolved is not None and (here / d).resolve() == out_resolved:
                continue
            keep.append(d)
        dirnames[:] = keep
        for fn in sorted(filenames):
            if fn.lower().endswith(".js"):
                files.append(here / fn)
    return files


def run_check(target, catalog, rules, out_dir=None):
    """Analyse ``target`` and return the result dictionary (see references/rule-catalog.md)."""
    target = Path(target)
    if not target.exists():
        raise InputError("path not found: %s" % target)
    max_bytes = int(rules.get("limits", {}).get("max_file_bytes", 2000000))
    max_line = int(rules.get("limits", {}).get("max_line_length", 5000))
    scan_root = target if target.is_dir() else target.parent
    js_files = collect_js(target, out_dir)
    sdf_root = find_sdf_root(target)
    fc_root = (sdf_root / "FileCabinet") if sdf_root else None
    if not js_files and sdf_root is None:
        raise InputError("no .js files found under: %s" % target)

    analyses = {}
    ordered = []
    skipped = []
    for path in js_files:
        rel = rel_posix(path, scan_root)
        try:
            text = read_text(path, max_bytes)
        except NotUtf8 as exc:
            skipped.append(skip_entry(rel, str(exc), unchecked=True))
            continue
        except ValueError as exc:
            skipped.append(skip_entry(rel, "could not read: %s" % exc))
            continue
        except OSError as exc:
            skipped.append(skip_entry(rel, "could not read: %s" % exc, unchecked=True))
            continue
        file_fc = fc_root
        if file_fc is None:
            for parent in path.resolve().parents:
                if parent.name == "FileCabinet":
                    file_fc = parent
                    break
        if any(len(row) > max_line for row in text.split("\n")):
            skipped.append(skip_entry(rel, "a line is longer than %d characters, so the file "
                                           "looks minified or generated" % max_line))
            continue
        try:
            analysis = FileAnalysis(rel, path, text, catalog, rules, file_fc).run()
            if not analysis.skip_reason:
                analysis.check_missing_script_type()
        except Exception as exc:  # one unreadable file must not stop the run
            skipped.append(skip_entry(rel, "could not analyse: %s: %s" % (type(exc).__name__, exc),
                                      unchecked=True))
            continue
        if analysis.skip_reason:
            skipped.append(skip_entry(rel, analysis.skip_reason))
            continue
        analyses[os.path.normcase(str(path.resolve()))] = analysis
        ordered.append(analysis)

    xml_reports = []
    if sdf_root is not None:
        xml_reports, xml_skipped = check_sdf(sdf_root, scan_root, analyses, rules, max_bytes)
        skipped.extend(xml_skipped)
    if not ordered and not xml_reports:
        first = ([x for x in skipped if x["unchecked"]] + skipped
                 + [{"path": str(target), "reason": "no files"}])[0]
        raise InputError("nothing to check: no SuiteScript 2.x module or SDF script object found "
                         "(%d file(s) skipped, for example %s: %s)"
                         % (len(skipped), first["path"], first["reason"]))

    files = [a.to_dict() for a in ordered] + [x.to_dict() for x in xml_reports]
    invalid = unverified = warnings = valid = 0
    for f in files:
        for item in f["findings"]:
            if item["status"] == "invalid":
                invalid += 1
            else:
                unverified += 1
                if item["severity"] == "warning":
                    warnings += 1
        valid += sum(1 for item in f["inventory"] if item["status"] == "valid")
    unchecked = sum(1 for x in skipped if x["unchecked"])
    exit_code = EXIT_INVALID if invalid else (EXIT_UNVERIFIED if unverified or unchecked else EXIT_OK)
    return {
        "tool": "ss_check",
        "tool_version": TOOL_VERSION,
        "catalog": {
            "release": catalog["release"],
            "checked_date": catalog["checked_date"],
            "catalog_version": catalog.get("catalog_version", ""),
            "rules_version": rules.get("rules_version", ""),
            "modules": len(catalog["modules"]),
            "complete_modules": sum(1 for m in catalog["modules"].values() if m["complete"]),
        },
        "scanned_path": Path(str(target)).as_posix(),
        "sdf_project": rel_posix(sdf_root, scan_root) if sdf_root else None,
        "summary": {
            "script_files": len(ordered),
            "sdf_object_files": len(xml_reports),
            "skipped_files": len(skipped),
            "unchecked_files": unchecked,
            "invalid": invalid,
            "unverified": unverified,
            "warnings": warnings,
            "valid_items": valid,
            "exit_code": exit_code,
        },
        "files": files,
        "skipped": skipped,
        "limits": LIMITS,
    }


def md_cell(value):
    return str(value if value is not None else "").replace("|", "\\|").replace("\n", " ")


def lines_text(lines, cap=8):
    shown = ", ".join(str(x) for x in lines[:cap])
    return shown + (" (+%d more)" % (len(lines) - cap) if len(lines) > cap else "")


def render_markdown(result):
    cat = result["catalog"]
    s = result["summary"]
    out = []
    out.append("# SuiteScript Truth Check")
    out.append("")
    out.append("- Catalog: %s, checked %s (catalog %s, rules %s, %d modules, %d with full member lists)"
               % (cat["release"], cat["checked_date"], cat["catalog_version"], cat["rules_version"],
                  cat["modules"], cat["complete_modules"]))
    scanned = "- Scanned: `%s` (%d script file%s" % (
        result["scanned_path"], s["script_files"], "" if s["script_files"] == 1 else "s")
    if result["sdf_project"] is not None:
        scanned += ", %d SDF script object file%s" % (
            s["sdf_object_files"], "" if s["sdf_object_files"] == 1 else "s")
    scanned += ", %d skipped" % s["skipped_files"]
    if s["unchecked_files"]:
        scanned += ", of which %d could not be checked" % s["unchecked_files"]
    out.append(scanned + ")")
    lookups = s["unverified"] - s["warnings"]
    out.append("- Result: **%d invalid**, %d unverified (%d to look up, %d warning%s), %d valid item%s. "
               "Exit code %d."
               % (s["invalid"], s["unverified"], lookups, s["warnings"],
                  "" if s["warnings"] == 1 else "s", s["valid_items"],
                  "" if s["valid_items"] == 1 else "s", s["exit_code"]))
    out.append("")
    out.append("How to read the statuses: **invalid** means the catalog or a structural rule says the "
               "name is wrong here, so fix it. **unverified** means the catalog does not cover the name "
               "or a heuristic fired, so look it up and do not treat it as wrong. **valid** means the "
               "name matched the catalog. This is a static check and does not prove the script works "
               "in an account.")
    out.append("")
    if result["files"]:
        out.append("## Summary by file")
        out.append("")
        out.append("| File | Type | API | Invalid | Unverified | Valid |")
        out.append("|---|---|---|---|---|---|")
        for f in result["files"]:
            inv = sum(1 for x in f["findings"] if x["status"] == "invalid")
            unv = sum(1 for x in f["findings"] if x["status"] == "unverified")
            val = sum(1 for x in f["inventory"] if x["status"] == "valid")
            if f["file_type"] == "script":
                ftype = f["script_type"] or "custom module"
            elif f["script_type"]:
                ftype = "SDF object `<%s>`" % f["script_type"]
            else:
                ftype = "SDF object, not parsed"
            out.append("| `%s` | %s | %s | %d | %d | %d |"
                       % (md_cell(f["path"]), md_cell(ftype), md_cell(f["api_version"] or "-"),
                          inv, unv, val))
        out.append("")
    for f in result["files"]:
        out.append("## %s" % f["path"])
        out.append("")
        if f["file_type"] == "script":
            out.append("%s. Script type: %s. API version: %s. Module scope: %s."
                       % (f["role"].capitalize(), f["script_type"] or "none",
                          f["api_version"] or "none", f["module_scope"] or "not set"))
        elif f["script_type"]:
            out.append("SDF script object, root element `<%s>`." % f["script_type"])
        else:
            out.append("File under Objects that could not be parsed.")
        out.append("")
        groups = [
            ("Invalid: fix these", [x for x in f["findings"] if x["status"] == "invalid"],
             "Real name or fix"),
            ("Unverified: look these up", [x for x in f["findings"]
                                           if x["status"] == "unverified" and x["severity"] != "warning"],
             "Closest catalog name"),
            ("Warnings: check by hand", [x for x in f["findings"]
                                         if x["status"] == "unverified" and x["severity"] == "warning"],
             "Suggested change"),
        ]
        any_finding = False
        for title, items, last_col in groups:
            if not items:
                continue
            any_finding = True
            out.append("### %s" % title)
            out.append("")
            out.append("| Line | Rule | Name | Problem | %s |" % last_col)
            out.append("|---|---|---|---|---|")
            for x in items:
                fix = []
                if x.get("suggestion"):
                    fix.append(" or ".join("`%s`" % md_cell(part)
                                           for part in x["suggestion"].split(" or ")))
                if x.get("advice"):
                    fix.append(md_cell(x["advice"][:1].upper() + x["advice"][1:]))
                out.append("| %s | %s | `%s` | %s | %s |"
                           % (lines_text(x["lines"]), x["rule"], md_cell(x["name"]),
                              md_cell(x["message"]), ". ".join(fix) if fix else "-"))
            out.append("")
        if not any_finding:
            out.append("No invalid or unverified items.")
            out.append("")
        if f["inventory"]:
            out.append("### Inventory")
            out.append("")
            out.append("| Kind | Name | Lines | Status | Note |")
            out.append("|---|---|---|---|---|")
            for x in f["inventory"]:
                note = x.get("detail") or ""
                if x.get("rules"):
                    note = (", ".join(x["rules"]) + (". " + note if note else ""))
                out.append("| %s | `%s` | %s | %s | %s |"
                           % (x["kind"], md_cell(x["name"]), lines_text(x["lines"]), x["status"],
                              md_cell(note) or "-"))
            out.append("")
    if result["skipped"]:
        out.append("## Skipped files")
        out.append("")
        if s["unchecked_files"]:
            out.append("Files marked **not checked** should have been checked and were not, so the "
                       "exit code is at least 1. The other files are outside what this tool checks.")
            out.append("")
        for x in result["skipped"]:
            out.append("- `%s`: %s%s" % (x["path"], "**not checked**, " if x["unchecked"] else "",
                                         x["reason"]))
        out.append("")
    out.append("## Limits")
    out.append("")
    for line in result["limits"]:
        out.append("- " + line)
    out.append("")
    return "\n".join(out)


class Parser(argparse.ArgumentParser):
    def error(self, message):
        sys.stderr.write("error: %s\n" % message)
        sys.exit(EXIT_INPUT)


def build_parser():
    here = Path(__file__).resolve().parent
    p = Parser(
        prog="ss_check.py",
        description="Check SuiteScript 2.x files against a catalog of real N/ modules, members, enums "
                    "and entry points. Static check: it never runs code or contacts NetSuite.",
        epilog="Exit codes: 0 nothing invalid or unverified, 1 unverified only or a file that could "
               "not be checked, 2 any invalid, 3 input error. Without --out the Markdown report is "
               "printed, or the JSON report with --format json.")
    p.add_argument("path", metavar="PATH", help="a .js file, a folder of scripts, or an SDF project root")
    p.add_argument("--catalog", metavar="FILE", default=str(here / "catalog.json"),
                   help="API catalog JSON (default: catalog.json next to this script)")
    p.add_argument("--rules", metavar="FILE", default=str(here / "rules.json"),
                   help="rules JSON (default: rules.json next to this script)")
    p.add_argument("--out", metavar="DIR",
                   help="directory for findings.json and TRUTH-CHECK.md. Without it the report is "
                        "printed and nothing is written")
    p.add_argument("--format", choices=("md", "json", "both"), default="both",
                   help="which report to produce (default: both)")
    p.add_argument("--version", action="version", version="ss_check " + TOOL_VERSION)
    return p


def emit(text):
    try:
        sys.stdout.write(text)
    except UnicodeEncodeError:
        enc = sys.stdout.encoding or "ascii"
        sys.stdout.write(text.encode(enc, errors="replace").decode(enc))


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        catalog = validate_catalog(load_json(args.catalog, "catalog"))
        rules = validate_rules(load_json(args.rules, "rules"))
        out_dir = None
        if args.out:
            out_dir = Path(args.out)
            if out_dir.exists() and not out_dir.is_dir():
                raise InputError("--out is not a directory: %s" % args.out)
        result = run_check(Path(args.path), catalog, rules, out_dir)
        md = render_markdown(result)
        js = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
        s = result["summary"]
        if out_dir is not None:
            out_dir.mkdir(parents=True, exist_ok=True)
            written = []
            if args.format in ("json", "both"):
                (out_dir / "findings.json").write_bytes(js.encode("utf-8"))
                written.append("findings.json")
            if args.format in ("md", "both"):
                (out_dir / "TRUTH-CHECK.md").write_bytes(md.encode("utf-8"))
                written.append("TRUTH-CHECK.md")
            emit("ss_check: %d invalid, %d unverified (%d warnings), %d valid items in %d script file(s) "
                 "and %d SDF object file(s). %d file(s) skipped, %d of them not checked. Catalog %s, "
                 "checked %s.\n"
                 % (s["invalid"], s["unverified"], s["warnings"], s["valid_items"], s["script_files"],
                    s["sdf_object_files"], s["skipped_files"], s["unchecked_files"],
                    result["catalog"]["release"], result["catalog"]["checked_date"]))
            emit("Wrote %s to %s\n" % (" and ".join(written), out_dir.as_posix()))
        else:
            emit(js if args.format == "json" else md)
        return s["exit_code"]
    except InputError as exc:
        sys.stderr.write("error: %s\n" % exc)
        return EXIT_INPUT
    except Exception as exc:  # never show a traceback to the user
        sys.stderr.write("error: unexpected failure: %s: %s\n" % (type(exc).__name__, exc))
        return EXIT_INPUT


if __name__ == "__main__":
    sys.exit(main())
