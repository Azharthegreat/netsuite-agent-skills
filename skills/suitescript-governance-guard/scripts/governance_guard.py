#!/usr/bin/env python3
"""governance_guard.py: static estimate of NetSuite governance units for SuiteScript 2.x.

Reads one .js file or a folder of them and, for every entry point it can find
(afterSubmit, onRequest, execute, map, ...), reports:

  * fixed units (calls outside any loop)
  * units per loop iteration (calls inside one loop level)
  * units per page (calls inside a loop over the pages of one search)
  * the usage limit for that script type or Map/Reduce stage
  * how many iterations fit under the limit
  * a verdict: PASS, WARN or FAIL at the row count given with --assume-rows
  * the line-numbered calls behind those numbers
  * governed calls found in the file that no entry point leads to
  * pattern findings GOV001 to GOV006

This is a static estimate. It reads source text only. It does not connect to
NetSuite, does not read execution logs and cannot see what a script does at run
time. Unit costs and limits come from costs.json and limits.json beside this
file. Both are editable and every entry carries the date it was checked.

Python 3.8+ standard library only. No network, no subprocess. The only files it
writes are governance.json and GOVERNANCE.md inside the folder given with --out.

Exit codes: 0 every entry point PASS, 1 at least one WARN or a file that could
not be analysed, 2 at least one FAIL, 3 input error.
"""

import argparse
import bisect
import json
import re
import sys
from pathlib import Path

VERSION = "1.0.0"
NOTICE = "static estimate, verify in your account"

EXIT_PASS = 0
EXIT_WARN = 1
EXIT_FAIL = 2
EXIT_INPUT = 3

DEFAULT_ROWS = 200
DEFAULT_PAGE_SIZE = 50          # used when limits.json has no PagedData.defaultPageSize entry
MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_CALL_DEPTH = 150            # helper chains longer than this are cut and flagged
SKIP_DIRS = {"node_modules", ".git", ".svn", ".hg"}

IDENT = r"[A-Za-z_$][\w$]*"
IDENT_RE = re.compile(IDENT)

KEYWORDS = {
    "if", "for", "while", "switch", "catch", "function", "return", "typeof", "with", "do", "else",
    "new", "delete", "void", "throw", "in", "of", "instanceof", "case", "try", "finally", "await",
    "yield", "super", "class", "var", "let", "const", "this", "async", "default", "break",
    "continue", "export", "import",
}

# Callbacks passed to these methods are treated as loop bodies.
LOOP_METHODS = (
    "forEach", "map", "filter", "every", "some", "reduce", "reduceRight", "find", "findIndex",
    "flatMap", "each",
)

# Method names priced by what the receiver is, not by a module alias.
PRICED_METHODS = ("save", "each", "getRange", "fetch", "submit", "run", "runPaged")

REQUIRED_METHOD_KEYS = (
    "Record.save", "File.save", "Search.save", "ResultSet.each", "ResultSet.getRange",
    "Search.runPaged", "PagedData.fetch", "Query.run", "Query.runPaged", "Task.submit",
)

HTTP_MODULES = ("N/http", "N/https", "N/https/clientCertificate")
RECOGNITION_MODULE = "N/task/accounting/recognition"
BUNDLE_PREFIXES = ("/suitebundles/", "/suiteapps/", "/.bundle/")
ONCE_NOTE = "runs once: inside a remaining-usage guard that leaves the loop"

REGEX_PREV_CHARS = set("(,=:[!&|?{};+-*%<>~^")
REGEX_PREV_WORDS = {
    "return", "typeof", "case", "in", "of", "delete", "void", "throw", "new", "else", "do",
    "instanceof", "yield", "await",
}

FINDING_TITLES = {
    "GOV001": "record.load in a loop, used only to read fields",
    "GOV002": "load, set a few fields, save",
    "GOV003": "search created or run inside a loop",
    "GOV004": "HTTP request inside a loop",
    "GOV005": "Scheduled script loop without a remaining-usage check",
    "GOV006": "result count may exceed a documented cap",
}

FINDING_FIX = {
    "GOV001": "lookupFields, or hoist the search and build a lookup map",
    "GOV002": "submitFields",
    "GOV003": "hoist the search and build a lookup map",
    "GOV004": "batch the requests, or hand the work to Map/Reduce",
    "GOV005": "check remaining usage and reschedule, or hand the work to Map/Reduce",
    "GOV006": "paged search",
}


class InputError(Exception):
    """A problem with the arguments or input files. Reported on one line, exit code 3."""


# ---------------------------------------------------------------------------
# Source preprocessing
# ---------------------------------------------------------------------------

def is_ident_char(ch):
    return ch.isalnum() or ch in "_$"


def _template_end(text, i):
    """Index just past the closing backtick of the template literal that opens at i.

    Iterative on purpose: a placeholder can hold a template that holds a placeholder, to any
    depth. `stack` has one entry for every open ${ ... } placeholder, holding its brace depth.
    """
    n = len(text)
    stack = []
    in_template = True
    j = i + 1
    while j < n:
        ch = text[j]
        if ch == "\\":
            j += 2
            continue
        if in_template:
            if ch == "`":
                j += 1
                if not stack:
                    return j
                in_template = False         # back inside the placeholder that held this template
                continue
            if ch == "$" and j + 1 < n and text[j + 1] == "{":
                stack.append(1)
                in_template = False
                j += 2
                continue
            j += 1
            continue
        if ch in "'\"":
            k = j + 1
            while k < n and text[k] != ch and text[k] != "\n":
                k += 2 if text[k] == "\\" else 1
            j = min(k + 1, n)
            continue
        if ch == "`":
            in_template = True
            j += 1
            continue
        if ch == "{":
            stack[-1] += 1
        elif ch == "}":
            stack[-1] -= 1
            if stack[-1] == 0:
                stack.pop()
                in_template = True
        j += 1
    return n


def mask_source(text):
    """Blank out comments and the contents of string, template and regex literals.

    The result has the same length and the same line breaks as the input, so a
    position in the masked text is the same position in the original. Quote
    characters are kept, which lets callers find a string in the masked text
    and read its contents from the original.
    """
    out = list(text)
    n = len(text)

    def blank(a, b):
        for k in range(a, min(b, n)):
            if out[k] != "\n":
                out[k] = " "

    i = 0
    last_sig = ""
    last_word = ""
    while i < n:
        c = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if c == "/" and nxt == "/":
            j = text.find("\n", i)
            j = n if j == -1 else j
            blank(i, j)
            i = j
            continue
        if c == "/" and nxt == "*":
            j = text.find("*/", i + 2)
            j = n if j == -1 else j + 2
            blank(i, j)
            i = j
            continue
        if c in "'\"":
            j = i + 1
            while j < n and text[j] != c and text[j] != "\n":
                j += 2 if text[j] == "\\" else 1
            j = min(j, n)
            blank(i + 1, j)
            i = j + 1 if j < n and text[j] == c else j
            last_sig, last_word = c, ""
            continue
        if c == "`":
            j = _template_end(text, i)
            closed = j <= n and j - 1 > i and text[j - 1] == "`"
            blank(i + 1, j - 1 if closed else j)
            i = j
            last_sig, last_word = "`", ""
            continue
        if c == "/":
            allowed = last_sig == "" or last_word in REGEX_PREV_WORDS or (
                last_word == "" and last_sig in REGEX_PREV_CHARS)
            if allowed:
                j = i + 1
                in_class = False
                found = False
                while j < n and text[j] != "\n":
                    ch = text[j]
                    if ch == "\\":
                        j += 2
                        continue
                    if ch == "[":
                        in_class = True
                    elif ch == "]":
                        in_class = False
                    elif ch == "/" and not in_class:
                        found = True
                        break
                    j += 1
                if found:
                    k = j + 1
                    while k < n and text[k].isalpha():
                        k += 1
                    blank(i, k)
                    i = k
                    last_sig, last_word = "a", ""
                    continue
            last_sig, last_word = "/", ""
            i += 1
            continue
        if is_ident_char(c):
            j = i
            while j < n and is_ident_char(text[j]):
                j += 1
            last_word = text[i:j]
            last_sig = text[j - 1]
            i = j
            continue
        if not c.isspace():
            last_sig, last_word = c, ""
        i += 1
    return "".join(out)


def _blank(text):
    """Spaces in place of every character except line breaks."""
    return re.sub(r"[^\n]", " ", text)


_INDIRECT_CALL = re.compile(r"\(\s*0\s*,\s*(" + IDENT + r"(?:\s*\.\s*" + IDENT + r")+)\s*\)(?=\s*\()")


def normalise_calls(code):
    """Rewrite the compiler form (0, a.b)(...) as a.b(...) without moving any character.

    TypeScript and Babel emit that form for imported functions. Positions and line breaks stay
    where they were, so the result can stand in for the masked text.
    """
    def repl(m):
        whole = m.group(0)
        before = prev_sig(code, m.start())
        if before >= 0 and (is_ident_char(code[before]) or code[before] in ")]"):
            return whole            # the arguments of a call such as pick(0, a.b)(x), not the idiom
        a = m.start(1) - m.start()
        b = m.end(1) - m.start()
        return _blank(whole[:a]) + whole[a:b] + _blank(whole[b:])
    return _INDIRECT_CALL.sub(repl, code)


def build_matches(code):
    """Map every opening bracket to its closing partner and back."""
    stack = []
    fwd = {}
    back = {}
    for i, ch in enumerate(code):
        if ch in "([{":
            stack.append(i)
        elif ch in ")]}":
            if stack:
                o = stack.pop()
                fwd[o] = i
                back[i] = o
    return fwd, back


def skip_ws(code, i):
    n = len(code)
    while i < n and code[i].isspace():
        i += 1
    return i


def prev_sig(code, i):
    """Index of the last non-space character before i, or -1."""
    i -= 1
    while i >= 0 and code[i].isspace():
        i -= 1
    return i


def decode_source(data):
    """Bytes of a source file as text, plus a note when the file was not UTF-8.

    UTF-8 with replacement is the rule. A UTF-16 file (byte order mark, or NUL in a large share
    of the bytes) is decoded as UTF-16 so it is analysed instead of being mistaken for a file
    with no SuiteScript in it. The BOM is dropped and CRLF is normalised.
    """
    note = None
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        text = data.decode("utf-16", errors="replace")
        note = "file is UTF-16 encoded, not UTF-8: it was decoded for this estimate"
    else:
        sample = data[:4096]
        if sample and sample.count(b"\x00") * 5 > len(sample):
            big_endian = sample[0::2].count(b"\x00") > sample[1::2].count(b"\x00")
            text = data.decode("utf-16-be" if big_endian else "utf-16-le", errors="replace")
            note = ("file looks like UTF-16 without a byte order mark: it was decoded as UTF-16 "
                    "for this estimate")
        else:
            text = data.decode("utf-8", errors="replace")
    if text.startswith("\ufeff"):
        text = text[1:]
    return text.replace("\r\n", "\n").replace("\r", "\n"), note


def read_text(path):
    """Read a source file as text: UTF-8 with replacement, BOM dropped, CRLF normalised."""
    return decode_source(path.read_bytes())[0]


# ---------------------------------------------------------------------------
# Tables
# ---------------------------------------------------------------------------

def _is_units(value):
    if isinstance(value, bool):
        return False
    if isinstance(value, int):
        return value >= 0
    if isinstance(value, dict) and value:
        return all(isinstance(v, int) and not isinstance(v, bool) and v >= 0 for v in value.values())
    return False


def _check_entry(where, entry, units_field="units"):
    if not isinstance(entry, dict):
        raise InputError("%s is not an object" % where)
    if units_field not in entry or not _is_units(entry[units_field]):
        raise InputError("%s has no valid '%s' field" % (where, units_field))
    src = entry.get("source")
    if not isinstance(src, str) or not src.strip():
        raise InputError("%s has no 'source' note" % where)
    checked = entry.get("checked")
    if not isinstance(checked, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", checked):
        raise InputError("%s has no 'checked' date in YYYY-MM-DD form" % where)


def validate_costs(costs):
    """Raise InputError when the cost table is unusable. Returns the table."""
    if not isinstance(costs, dict):
        raise InputError("costs file: top level is not an object")
    for section in ("calls", "methods", "record_classes"):
        if not isinstance(costs.get(section), dict):
            raise InputError("costs file: missing '%s' section" % section)
    for name, entry in costs["calls"].items():
        _check_entry("costs file: calls[%s]" % name, entry)
    for name, entry in costs["methods"].items():
        _check_entry("costs file: methods[%s]" % name, entry)
    for key in REQUIRED_METHOD_KEYS:
        if key not in costs["methods"]:
            raise InputError("costs file: methods[%s] is required" % key)
    for name, entry in list(costs["calls"].items()) + list(costs["methods"].items()):
        if entry.get("priced_by") == "record_class":
            units = entry["units"]
            if not isinstance(units, dict) or not all(k in units for k in ("transaction", "custom", "other")):
                raise InputError("costs file: %s needs transaction, custom and other units" % name)
        elif entry.get("priced_by") == "task_type":
            if not isinstance(entry["units"], dict):
                raise InputError("costs file: %s needs units per task type" % name)
        elif not isinstance(entry["units"], int):
            raise InputError("costs file: %s units must be a number" % name)
    classes = costs["record_classes"]
    for key in ("custom_prefixes", "transaction_prefixes", "transaction", "other"):
        if not isinstance(classes.get(key), list):
            raise InputError("costs file: record_classes.%s must be a list" % key)
    free = costs.get("free_modules")
    if not isinstance(free, dict) or not isinstance(free.get("modules"), list) or not all(
            isinstance(name, str) for name in free["modules"]):
        raise InputError("costs file: missing 'free_modules' section with a 'modules' list")
    for field, pattern in (("source", None), ("checked", r"\d{4}-\d{2}-\d{2}")):
        value = free.get(field)
        if not isinstance(value, str) or not value.strip() or (pattern and not re.fullmatch(pattern, value)):
            raise InputError("costs file: free_modules has no valid '%s' field" % field)
    return costs


def validate_limits(limits):
    """Raise InputError when the limits table is unusable. Returns the table."""
    if not isinstance(limits, dict):
        raise InputError("limits file: top level is not an object")
    rows = limits.get("limits")
    if not isinstance(rows, list) or not rows:
        raise InputError("limits file: missing 'limits' list")
    for idx, entry in enumerate(rows):
        where = "limits file: limits[%d]" % idx
        _check_entry(where, entry)
        if not isinstance(entry["units"], int):
            raise InputError("%s units must be a number" % where)
        if not isinstance(entry.get("script_type"), str) or not entry["script_type"]:
            raise InputError("%s has no 'script_type'" % where)
        if not isinstance(entry.get("entry_points"), list) or not entry["entry_points"]:
            raise InputError("%s has no 'entry_points' list" % where)
    caps = limits.get("result_caps")
    if not isinstance(caps, dict):
        raise InputError("limits file: missing 'result_caps' section")
    for name in ("ResultSet.each", "ResultSet.getRange"):
        if name not in caps:
            raise InputError("limits file: result_caps[%s] is required" % name)
    for name, entry in caps.items():
        _check_entry("limits file: result_caps[%s]" % name, entry, units_field="rows")
        if not isinstance(entry["rows"], int):
            raise InputError("limits file: result_caps[%s] rows must be a number" % name)
    return limits


def load_table(path, kind):
    try:
        text = Path(path).read_bytes().decode("utf-8", errors="replace")
    except OSError:
        raise InputError("cannot read %s file: %s" % (kind, path))
    if text.startswith("\ufeff"):
        text = text[1:]
    try:
        data = json.loads(text)
    except ValueError as exc:
        raise InputError("%s file is not valid JSON (%s)" % (kind, exc))
    return validate_costs(data) if kind == "costs" else validate_limits(data)


def classify_record_type(type_id, classes):
    """Return 'transaction', 'custom', 'other', or None when the id is not in any list."""
    t = type_id.strip().lower()
    if not t:
        return None
    for prefix in classes["custom_prefixes"]:
        if t.startswith(prefix):
            return "custom"
    for prefix in classes["transaction_prefixes"]:
        if t.startswith(prefix):
            return "transaction"
    if t in classes["transaction"]:
        return "transaction"
    if t in classes["other"]:
        return "other"
    return None


# ---------------------------------------------------------------------------
# One parsed file
# ---------------------------------------------------------------------------

def _split_params(params):
    """Split a parameter list on commas that are not inside brackets."""
    parts = []
    depth = 0
    cur = ""
    for ch in params:
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    if cur.strip():
        parts.append(cur)
    return parts


class FuncDef(object):
    """A function found in a file. Positions index into the masked text."""

    __slots__ = ("name", "kind", "holder", "def_start", "name_pos", "params", "body_start",
                 "body_end", "line", "parent", "pnames")

    def __init__(self, name, kind, holder, def_start, name_pos, params, body_start, body_end, line):
        self.name = name
        self.kind = kind          # decl, assigned, member, prop, method, anon
        self.holder = holder      # object that owns a prop/member/method function, when known
        self.def_start = def_start
        self.name_pos = name_pos
        self.params = params
        self.body_start = body_start
        self.body_end = body_end
        self.line = line
        self.parent = None        # enclosing function, None at module level
        self.pnames = None        # names declared by the parameter list, filled on first use

    @property
    def named(self):
        return self.kind != "anon"


class Loop(object):
    __slots__ = ("start", "end", "line", "kind", "page_dot", "page_size", "page_assumed")

    def __init__(self, start, end, line, kind, page_dot=None):
        self.start = start
        self.end = end
        self.line = line
        self.kind = kind
        self.page_dot = page_dot      # index of the dot in "x.pageRanges" when the loop walks pages
        self.page_size = None         # rows per pass when this is a loop over pages, else None
        self.page_assumed = False     # the page size could not be read from the code


class Event(object):
    """Something inside a function that matters to the estimate."""

    __slots__ = ("pos", "line", "kind", "key", "label", "units", "flags", "detail", "target",
                 "extra_depth", "page_dot", "module", "export", "tags")

    def __init__(self, pos, line, kind, **kw):
        self.pos = pos
        self.line = line
        self.kind = kind          # cost, marker, call, xcall
        self.key = kw.get("key")
        self.label = kw.get("label", "")
        self.units = kw.get("units", 0)
        self.flags = kw.get("flags") or []
        self.detail = kw.get("detail", "")
        self.target = kw.get("target")
        self.extra_depth = kw.get("extra_depth", 0)
        self.page_dot = kw.get("page_dot")      # the callee is the body of a loop over pages
        self.module = kw.get("module")
        self.export = kw.get("export")
        self.tags = kw.get("tags") or {}


class FileCtx(object):
    """Everything the analyzer knows about one source file."""

    def __init__(self, path, rel, text, costs, page_default=DEFAULT_PAGE_SIZE, range_cap=1000, notes=()):
        self.path = path
        self.rel = rel
        self.raw = text
        self.code = normalise_calls(mask_source(text))
        self.read_notes = list(notes)
        self.page_default = page_default
        self.range_cap = range_cap
        self.fwd, self.back = build_matches(self.code)
        self.line_starts = [0] + [i + 1 for i, ch in enumerate(text) if ch == "\n"]
        self.costs = costs
        self.classes = costs["record_classes"]
        self.api_version = None
        self.script_type = None
        self.aliases = {}
        self.member_aliases = {}      # name -> (module, method) for const { load } = record
        self.alias_shadow = {}
        self.amd_pos = None
        self.module_body = None
        self.module_func = None
        self.exports_param = None
        self.funcs = []
        self.func_at = {}
        self.named = {}
        self.props = []
        self.loops = []
        self.events = {}
        self.exports = {}
        self.export_notes = []
        self.str_consts = {}
        self.obj_consts = {}
        self.num_consts = {}
        self.var_kinds = {}
        self.load_vars = []
        self.guards = []
        self._body_starts = []
        self._cost_modules = set(key.rsplit(".", 1)[0] for key in costs["calls"])
        self._free_modules = set(costs["free_modules"]["modules"])
        self._scan_functions()
        self._scan_modules()
        self._scan_alias_shadows()
        self._read_header()
        self._scan_loops()
        self._scan_guards()
        self._scan_constants()
        self._scan_vars()
        self._mark_page_loops()
        self._scan_events()
        self._parse_exports()

    # -- small helpers -----------------------------------------------------

    @property
    def is_suitescript2(self):
        return self.amd_pos is not None

    def line_of(self, pos):
        return bisect.bisect_right(self.line_starts, pos)

    def enclosing_open(self, pos):
        """Index of the innermost unclosed bracket before pos, or -1."""
        code = self.code
        j = pos - 1
        while j >= 0:
            ch = code[j]
            if ch in ")]}":
                o = self.back.get(j)
                if o is None:
                    j -= 1
                    continue
                j = o - 1
                continue
            if ch in "([{":
                return j
            j -= 1
        return -1

    def split_top(self, a, b):
        """Split code[a:b] on commas that are not inside brackets. Returns (start, end) pairs."""
        code = self.code
        parts = []
        s = a
        j = a
        while j < b:
            ch = code[j]
            if ch in "([{":
                c2 = self.fwd.get(j)
                if c2 is None or c2 >= b:
                    break
                j = c2 + 1
                continue
            if ch == ",":
                parts.append((s, j))
                s = j + 1
            j += 1
        if code[s:b].strip():
            parts.append((s, b))
        return parts

    def string_at(self, pos):
        """Contents and end index of the string literal whose opening quote is at pos."""
        quote = self.code[pos]
        close = self.code.find(quote, pos + 1)
        if close == -1:
            return "", pos + 1
        return self.raw[pos + 1:close], close + 1

    def strings_in(self, a, b):
        code = self.code
        out = []
        i = a
        while i < b:
            if code[i] in "'\"":
                value, end = self.string_at(i)
                out.append(value)
                i = end
            else:
                i += 1
        return out

    def func_containing(self, pos):
        """Innermost function of any kind whose body contains pos, or None."""
        i = bisect.bisect_right(self._body_starts, pos) - 1
        if i < 0:
            return None
        f = self.funcs[i]
        while f is not None and not (f.body_start <= pos < f.body_end):
            f = f.parent
        return f

    def owner_of(self, pos):
        """Innermost named function whose body contains pos, or None for module level."""
        f = self.func_containing(pos)
        while f is not None and not f.named:
            f = f.parent
        return f

    def loop_info(self, func, pos):
        """Where pos sits in the loops of func.

        Returns (depth, outer_line, page, once):
          depth       loop levels that run once for each assumed row
          outer_line  line of the outermost enclosing loop, or None
          page        (page_size, assumed) when the outermost loop walks the pages of one
                      search. That loop adds no depth: its passes are pages, not rows.
          once        True when a remaining-usage guard that leaves the loop took a level off
        """
        loops = [lp for lp in self.loops
                 if lp.start <= pos < lp.end and lp.start >= func.body_start and lp.end <= func.body_end]
        once = False
        for (a, b, exits) in self.guards:
            if a <= pos < b:
                kept = [lp for lp in loops if lp not in exits]
                if len(kept) != len(loops):
                    loops = kept
                    once = True
        depth = 0
        page = None
        for idx, lp in enumerate(loops):
            if idx == 0 and lp.page_size is not None:
                page = (lp.page_size, lp.page_assumed)
            else:
                depth += 1
        return depth, (loops[0].line if loops else None), page, once

    def events_for(self, func):
        return self.events.get(id(func), [])

    # -- functions ---------------------------------------------------------

    def _expr_end(self, b):
        """End of an arrow function body that is an expression, not a block."""
        code = self.code
        n = len(code)
        j = b
        while j < n:
            ch = code[j]
            if ch in "([{":
                c2 = self.fwd.get(j)
                if c2 is None:
                    return n
                j = c2 + 1
                continue
            if ch in ")]},;":
                return j
            if ch == "\n":
                k = skip_ws(code, j)
                if k >= n:
                    return j
                if code[k] in ".?:+-*/%&|=<>":
                    j = k + 1
                    continue
                p = prev_sig(code, j)
                if p >= b and code[p] in "+-*/%&|=<>?:(":
                    j = k
                    continue
                return j
            j += 1
        return n

    def _name_before(self, start, explicit, explicit_pos):
        """Work out how the function literal starting at `start` gets its name."""
        code = self.code
        p = prev_sig(code, start)
        if p < 0:
            return (explicit, "decl", None, explicit_pos) if explicit else (None, "anon", None, None)
        ch = code[p]
        if ch == "=" and (p == 0 or code[p - 1] not in "=!<>+-*/%&|^"):
            m = re.search(r"(?:(" + IDENT + r")\s*\.\s*)?(" + IDENT + r")\s*$", code[max(0, p - 200):p])
            if m and m.group(2) not in KEYWORDS:
                kind = "member" if m.group(1) else "assigned"
                return m.group(2), kind, m.group(1), None
            return None, "anon", None, None
        if ch == ":":
            q = prev_sig(code, p)
            name = None
            key_start = -1
            if q >= 0 and code[q] in "'\"":
                key_start = code.rfind(code[q], 0, q)
                if key_start >= 0:
                    name = self.raw[key_start + 1:q]
            elif q >= 0 and is_ident_char(code[q]):
                k = q
                while k >= 0 and is_ident_char(code[k]):
                    k -= 1
                key_start = k + 1
                name = code[key_start:q + 1]
            if name and key_start >= 0:
                before = prev_sig(code, key_start)
                enc = self.enclosing_open(key_start)
                if before >= 0 and code[before] in "{," and enc >= 0 and code[enc] == "{":
                    hm = re.search(r"(" + IDENT + r")\s*=\s*$", code[max(0, enc - 120):enc])
                    return name, "prop", (hm.group(1) if hm else None), None
            return None, "anon", None, None
        if not explicit or ch in "(,[!&|?+-*/%<>~^":
            return None, "anon", None, None     # expression position: an inline callback
        if is_ident_char(ch):
            k = p
            while k >= 0 and is_ident_char(code[k]):
                k -= 1
            if code[k + 1:p + 1] in ("return", "new", "typeof", "void", "yield", "await", "in", "of",
                                     "delete", "throw", "case"):
                return None, "anon", None, None
        return explicit, "decl", None, explicit_pos

    def _add_func(self, name, kind, holder, def_start, name_pos, params, body_start, body_end, seen):
        if body_start in seen:
            return
        seen.add(body_start)
        f = FuncDef(name, kind, holder, def_start, name_pos, params, body_start, body_end,
                    self.line_of(def_start))
        self.funcs.append(f)
        self.func_at[def_start] = f

    def _async_start(self, start):
        code = self.code
        p = prev_sig(code, start)
        if p >= 4 and code[p - 4:p + 1] == "async" and (p - 5 < 0 or not is_ident_char(code[p - 5])):
            return p - 4
        return start

    def _scan_functions(self):
        code = self.code
        n = len(code)
        seen = set()
        # function keyword forms
        for m in re.finditer(r"(?<![\w$.])function\b\s*\*?\s*(" + IDENT + r")?\s*\(", code):
            popen = m.end() - 1
            pclose = self.fwd.get(popen)
            if pclose is None:
                continue
            b = skip_ws(code, pclose + 1)
            if b >= n or code[b] != "{":
                continue
            bend = self.fwd.get(b)
            if bend is None:
                continue
            start = self._async_start(m.start())
            name, kind, holder, name_pos = self._name_before(start, m.group(1), m.start(1))
            self._add_func(name, kind, holder, start, name_pos, code[popen + 1:pclose], b + 1, bend, seen)
        # arrow functions
        for m in re.finditer(r"=>", code):
            p = prev_sig(code, m.start())
            if p < 0:
                continue
            if code[p] == ")":
                popen = self.back.get(p)
                if popen is None:
                    continue
                params_start = popen
                params = code[popen + 1:p]
            elif is_ident_char(code[p]):
                q = p
                while q >= 0 and is_ident_char(code[q]):
                    q -= 1
                params_start = q + 1
                params = code[params_start:p + 1]
            else:
                continue
            start = self._async_start(params_start)
            b = skip_ws(code, m.end())
            if b >= n:
                continue
            if code[b] == "{":
                bend = self.fwd.get(b)
                if bend is None:
                    continue
                body_start, body_end = b + 1, bend
            else:
                body_start, body_end = b, self._expr_end(b)
            name, kind, holder, name_pos = self._name_before(start, None, None)
            self._add_func(name, kind, holder, start, name_pos, params, body_start, body_end, seen)
        # method shorthand in an object literal: name(args) { ... }
        for m in re.finditer(r"(?<![\w$.])(" + IDENT + r")\s*\(", code):
            name = m.group(1)
            if name in KEYWORDS:
                continue
            popen = m.end() - 1
            pclose = self.fwd.get(popen)
            if pclose is None:
                continue
            b = skip_ws(code, pclose + 1)
            if b >= n or code[b] != "{":
                continue
            bend = self.fwd.get(b)
            if bend is None:
                continue
            def_start = self._async_start(m.start())
            p = prev_sig(code, def_start)
            if p < 0 or code[p] not in "{,":
                continue
            enc = self.enclosing_open(def_start)
            if enc < 0 or code[enc] != "{":
                continue
            hm = re.search(r"(" + IDENT + r")\s*=\s*$", code[max(0, enc - 120):enc])
            self._add_func(name, "method", hm.group(1) if hm else None, def_start, m.start(),
                           code[popen + 1:pclose], b + 1, bend, seen)
        self.funcs.sort(key=lambda f: f.body_start)
        for f in self.funcs:
            if f.kind in ("decl", "assigned"):
                self.named.setdefault(f.name, []).append(f)
            elif f.kind in ("member", "prop", "method"):
                self.props.append(f)
        self._body_starts = [f.body_start for f in self.funcs]
        self._link_scopes()

    def _link_scopes(self):
        """Give every function its enclosing function (None at module level)."""
        stack = []
        for f in sorted(self.funcs, key=lambda fn: (fn.def_start, -fn.body_end)):
            while stack and stack[-1].body_end <= f.def_start:
                stack.pop()
            for g in reversed(stack):
                if g.body_start <= f.def_start < g.body_end:
                    f.parent = g
                    break
            stack.append(f)

    def _pick_visible(self, cands, pos):
        """The function a name used at pos refers to: the innermost enclosing scope wins.

        A function declared inside another function is visible only inside that function, so
        two helpers with the same name in different entry points never get mixed up.
        """
        best = None
        best_depth = -2
        for f in cands:
            scope = f.parent
            if scope is not None and not (scope.body_start <= pos < scope.body_end):
                continue
            depth = -1 if scope is None else scope.body_start
            if depth > best_depth:
                best, best_depth = f, depth
        return best

    def resolve_named(self, name, pos):
        """Local function that a bare name at pos refers to, or None."""
        cands = self.named.get(name)
        if not cands:
            return None
        best = self._pick_visible(cands, pos)
        if best is None:
            return None
        f = self.func_containing(pos)
        while f is not None and f is not best.parent:
            if name in self._declared_params(f):
                return None         # a parameter of that name hides the function
            f = f.parent
        return best

    # -- module header and aliases -------------------------------------------

    def _param_names(self, params):
        out = []
        for raw_name in _split_params(params):
            nm = raw_name.strip()
            out.append(nm if re.fullmatch(IDENT, nm) else None)
        return out

    def _declared_params(self, func):
        """Every name a parameter list declares, default values and destructuring included."""
        if func.pnames is None:
            names = set()
            for raw_name in _split_params(func.params):
                text = raw_name.strip()
                if text.startswith("..."):
                    text = text[3:].strip()
                if not text:
                    continue
                m = re.match(r"(" + IDENT + r")\s*(?:=(?!=)|$)", text)
                if m:
                    names.add(m.group(1))
                    continue
                for mm in re.finditer(r"(?<![\w$.])(" + IDENT + r")(?![\w$])", text):
                    names.add(mm.group(1))      # destructuring: every identifier, to be safe
            func.pnames = names
        return func.pnames

    def _scan_modules(self):
        code = self.code
        for m in re.finditer(r"(?<![\w$.])(define|require)\s*\(", code):
            popen = m.end() - 1
            pclose = self.fwd.get(popen)
            if pclose is None:
                continue
            i = skip_ws(code, popen + 1)
            if i < pclose and code[i] in "'\"":
                _, i = self.string_at(i)
                i = skip_ws(code, i)
                if i < pclose and code[i] == ",":
                    i = skip_ws(code, i + 1)
            deps = []
            if i < pclose and code[i] == "[":
                aclose = self.fwd.get(i)
                if aclose is None:
                    continue
                deps = self.strings_in(i + 1, aclose)
                i = skip_ws(code, aclose + 1)
                if i < pclose and code[i] == ",":
                    i = skip_ws(code, i + 1)
            func = self.func_at.get(i)
            if func is None:
                mm = IDENT_RE.match(code, i)
                if mm and skip_ws(code, mm.end()) == pclose:
                    func = self.resolve_named(mm.group(0), i)
            if func is None:
                continue
            self.amd_pos = m.start()
            self.module_func = func
            for raw_name, dep in zip(_split_params(func.params), deps):
                if raw_name.strip().startswith("{"):
                    self._destructured(raw_name, dep)       # define([...], ({ load }) => ...)
            for name, dep in zip(self._param_names(func.params), deps):
                if not name:
                    continue
                if dep == "exports":
                    self.exports_param = name       # AMD "exports" dependency (TypeScript output)
                elif dep not in ("require", "module"):
                    self.aliases[name] = dep
            self.module_body = (func.body_start, func.body_end)
            break
        for m in re.finditer(r"(?<![\w$.])(" + IDENT + r")\s*=\s*require\s*\(\s*(?=['\"])", code):
            value, _ = self.string_at(m.end())
            if value:
                self.aliases.setdefault(m.group(1), value)
        # Compiled TypeScript can reach a module through ".default": alias.default.load(...).
        for name in self.aliases:
            pat = r"(?<![\w$.])(" + re.escape(name) + r")(\s*\.\s*default)(?=\s*\.)"
            self.code = re.sub(pat, lambda mm: mm.group(1) + _blank(mm.group(2)), self.code)

    def _destructured(self, pattern, module):
        """Record the names an object pattern takes out of an N/ module."""
        if not module.startswith("N/"):
            return
        for part in pattern.strip().strip("{}").split(","):
            m = re.match(r"\s*(" + IDENT + r")\s*(?::\s*(" + IDENT + r"))?\s*(?:=.*)?$", part, flags=re.S)
            if m:
                self.member_aliases.setdefault(m.group(2) or m.group(1), (module, m.group(1)))

    def _scan_alias_shadows(self):
        """Spans where a module alias name means something else, then aliases made by copying.

        A parameter or a local declaration with the same name as a module alias hides the
        module inside its scope: (record) => record.save() is a save on a record object.
        """
        if not self.aliases:
            return
        code = self.code
        self._shadow_pass(())
        # A module copied to another name, and members taken out of a module:
        #   var r = record;    const { load, submitFields: submit } = record;
        copies = {}
        copied_at = set()
        for m in re.finditer(r"(?<![\w$.])(?:var|let|const)\s+(" + IDENT + r")\s*=\s*(" + IDENT
                             + r")\s*(?=[;,\n])", code):
            lhs, rhs = m.group(1), m.group(2)
            if rhs in self.aliases and lhs not in self.aliases and not self.alias_shadowed(rhs, m.start()):
                copies.setdefault(lhs, self.aliases[rhs])
                copied_at.add(m.start())
        for m in re.finditer(r"(?<![\w$.])(?:var|let|const)\s*(\{[^{}]*\})\s*=\s*(" + IDENT
                             + r")\s*(?=[;,\n])", code):
            if m.group(2) in self.aliases and not self.alias_shadowed(m.group(2), m.start()):
                self._destructured(m.group(1), self.aliases[m.group(2)])
        if copies:
            self.aliases.update(copies)
            self.alias_shadow = {}
            self._shadow_pass(copied_at)

    def _shadow_pass(self, skip):
        code = self.code
        top = self.module_func
        for f in self.funcs:
            if f is top:
                continue
            for name in self._declared_params(f):
                if name in self.aliases:
                    self.alias_shadow.setdefault(name, []).append((f.body_start, f.body_end))
        for name in self.aliases:
            pat = (r"(?<![\w$.])(var|let|const)\s+(?:[^;=()]*?[\s,{\[])?" + re.escape(name)
                   + r"(?![\w$])(?!\s*=\s*require\s*\()")
            for m in re.finditer(pat, code):
                if m.start() in skip:
                    continue        # the declaration that copies a module to this name
                span = self._decl_scope(m.start(), m.group(1))
                if span is not None:
                    self.alias_shadow.setdefault(name, []).append(span)

    def _decl_scope(self, pos, keyword):
        """Span in which a var, let or const declared at pos is the meaning of its name.

        var belongs to the function, let and const to the block, and a declaration in a for
        header to that loop. None for a declaration in the module body itself: that one either
        creates the alias or sits at module level.
        """
        code = self.code
        func = self.func_containing(pos)
        top = self.module_func
        if keyword != "var":
            o = self.enclosing_open(pos)
            if o >= 0 and code[o] == "(":
                close = self.fwd.get(o)
                if close is not None:
                    return o, self._statement_span(close + 1)[1]
            if o >= 0 and code[o] == "{" and self.fwd.get(o) is not None:
                if func is None or o >= func.body_start:
                    if func is top and (top is None or o < top.body_start):
                        return None
                    return o, self.fwd[o]
        if func is None or func is top:
            return None
        return func.body_start, func.body_end

    def alias_shadowed(self, name, pos):
        for (a, b) in self.alias_shadow.get(name, ()):
            if a <= pos < b:
                return True
        return False

    def _read_header(self):
        head = self.raw if self.amd_pos is None else self.raw[:self.amd_pos]
        m = re.search(r"@NApiVersion\s+([0-9][0-9xX.]*)", head)
        if m:
            self.api_version = m.group(1)
        m = re.search(r"@NScriptType\s+([A-Za-z]+)", head)
        if m:
            self.script_type = m.group(1)

    # -- loops ---------------------------------------------------------------

    def _statement_span(self, i):
        """Span of the statement or block that starts at or after i."""
        code = self.code
        n = len(code)
        b = skip_ws(code, i)
        if b >= n:
            return n, n
        if code[b] == "{":
            end = self.fwd.get(b)
            return (b + 1, end) if end is not None else (b + 1, n)
        j = b
        while j < n:
            ch = code[j]
            if ch in "([{":
                c2 = self.fwd.get(j)
                if c2 is None:
                    return b, n
                j = c2 + 1
                if ch == "{":
                    k = skip_ws(code, j)
                    mm = IDENT_RE.match(code, k)
                    if mm and mm.group(0) in ("else", "catch", "finally", "while"):
                        continue
                    return b, j
                continue
            if ch == ";":
                return b, j + 1
            if ch in ")]}":
                return b, j
            j += 1
        return b, n

    def _scan_loops(self):
        code = self.code
        n = len(code)
        do_whiles = set()
        for m in re.finditer(r"(?<![\w$.])do\b", code):
            b = skip_ws(code, m.end())
            if b >= n or code[b] != "{":
                continue
            bend = self.fwd.get(b)
            if bend is None:
                continue
            w = skip_ws(code, bend + 1)
            mw = re.compile(r"while\s*\(").match(code, w)
            if not mw:
                continue
            pclose = self.fwd.get(mw.end() - 1)
            if pclose is None:
                continue
            do_whiles.add(w)
            self.loops.append(Loop(b + 1, pclose, self.line_of(m.start()), "do-while"))
        for m in re.finditer(r"(?<![\w$.])(for|while)\b\s*(?:await\s*)?\(", code):
            kind = m.group(1)
            if kind == "while" and m.start() in do_whiles:
                continue
            popen = m.end() - 1
            pclose = self.fwd.get(popen)
            if pclose is None:
                continue
            body_start, body_end = self._statement_span(pclose + 1)
            if kind == "for":
                semi = -1
                j = popen + 1
                while j < pclose:
                    ch = code[j]
                    if ch in "([{":
                        c2 = self.fwd.get(j)
                        if c2 is None:
                            break
                        j = c2 + 1
                        continue
                    if ch == ";":
                        semi = j
                        break
                    j += 1
                # The init clause runs once. A for-in or for-of header is evaluated once.
                start = semi + 1 if semi >= 0 else body_start
            else:
                start = popen + 1
            hm = re.search(r"\.\s*pageRanges(?![\w$])", code[popen + 1:pclose])
            self.loops.append(Loop(start, body_end, self.line_of(m.start()), kind,
                                   popen + 1 + hm.start() if hm else None))
        pattern = re.compile(r"\.\s*(" + "|".join(LOOP_METHODS) + r")\s*(?:\.\s*promise\s*)?$")
        paged = re.compile(r"\.\s*pageRanges\s*\.\s*(?:" + "|".join(LOOP_METHODS) + r")\s*(?:\.\s*promise\s*)?$")
        for f in self.funcs:
            if f.named:
                continue
            p = prev_sig(code, f.def_start)
            if p < 0 or code[p] not in "(,":
                continue
            enc = self.enclosing_open(f.def_start)
            if enc < 0 or code[enc] != "(":
                continue
            base = max(0, enc - 60)
            mm = pattern.search(code[base:enc])
            if mm:
                pm = paged.search(code[base:enc])
                self.loops.append(Loop(f.body_start, f.body_end, self.line_of(enc), "callback " + mm.group(1),
                                       base + pm.start() if pm else None))
        self.loops.sort(key=lambda lp: lp.start)

    def _mark_page_loops(self):
        """Give loops over x.pageRanges the page size of the paged search they walk."""
        for lp in self.loops:
            if lp.page_dot is not None:
                lp.page_size, lp.page_assumed = self._page_of(lp.page_dot)

    def _page_of(self, dot):
        """(page size, assumed) for the paged data whose expression ends just before `dot`."""
        info = self.origin(self.chain_start(dot), dot, dot)
        if info.get("kind") in ("paged", "querypaged"):
            return info.get("page_size", self.page_default), bool(info.get("page_assumed"))
        return self.page_default, True

    def _page_loop(self, pos, made, size, assumed):
        """Mark the innermost loop around pos as a loop over pages.

        Only when the search or paged data was made outside that loop: one search read page by
        page. A search made inside the loop is a search for every row and stays a row loop.
        """
        if made is None:
            return
        inner = None
        for lp in self.loops:
            if lp.start <= pos < lp.end:
                inner = lp          # sorted by start, so the last hit is the innermost
        if inner is None or inner.start <= made < inner.end:
            return
        owner = self.owner_of(pos)
        if owner is not None and inner.start < owner.body_start:
            return
        if inner.page_size is None or size < inner.page_size:
            inner.page_size = size
            inner.page_assumed = assumed

    def _block_exit(self, a, b):
        """'break' or 'return' when the block code[a:b] ends with that statement, else None."""
        code = self.code
        while b > a and code[b - 1].isspace():
            b -= 1
        if b > a and code[b - 1] == ";":
            b -= 1              # the semicolon that ends the last statement
        stmt = a
        j = a
        while j < b:
            ch = code[j]
            if ch in "([{":
                c2 = self.fwd.get(j)
                if c2 is None or c2 >= b:
                    return None
                j = c2 + 1
                if ch == "{":
                    k = skip_ws(code, j)
                    if k >= b:
                        stmt = k
                        break
                    mm = IDENT_RE.match(code, k)
                    if mm and mm.group(0) in ("else", "catch", "finally", "while"):
                        continue
                    if code[k] in ".(,)[;?:+-*/%&|=<>":
                        continue        # the braces were part of an expression
                    stmt = k
                continue
            if ch == ";":
                stmt = j + 1
            j += 1
        last = code[stmt:b].strip()
        if last == "break":
            return "break"
        if re.match(r"return(?![\w$])", last):
            return "return"
        return None

    def _exited_loops(self, pos, kind):
        """Loops that a break or return at pos leaves for good."""
        code = self.code
        func = self.func_containing(pos)
        floor = func.body_start if func else -1
        encl = [lp for lp in self.loops
                if lp.start <= pos < lp.end and lp.start > floor and not lp.kind.startswith("callback")]
        if not encl:
            return []
        if kind == "return":
            return encl
        inner = encl[-1]
        j = self.enclosing_open(pos)
        while j >= inner.start:
            if code[j] == "{":
                q = prev_sig(code, j)
                if q >= 0 and code[q] == ")":
                    o = self.back.get(q)
                    if o is not None and re.search(r"(?<![\w$.])switch\s*$", code[max(0, o - 12):o]):
                        return []       # the break leaves a switch, not the loop
            j = self.enclosing_open(j)
        return [inner]

    def _scan_guards(self):
        """Blocks of the form: if (remaining usage is low) { ...; break; }

        Calls inside such a block run once, when the loop gives up, not on every pass. The
        condition has to read getRemainingUsage, directly or through a variable set from it.
        """
        code = self.code
        n = len(code)
        names = set(m.group(1) for m in re.finditer(
            r"(?<![\w$.])(" + IDENT + r")\s*=(?!=)[^;\n]*?getRemainingUsage(?![\w$])", code))
        names -= KEYWORDS
        for m in re.finditer(r"(?<![\w$.])if\s*\(", code):
            popen = m.end() - 1
            pclose = self.fwd.get(popen)
            if pclose is None:
                continue
            cond = code[popen + 1:pclose]
            if "getRemainingUsage" not in cond and not any(
                    re.search(r"(?<![\w$.])" + re.escape(nm) + r"(?![\w$])", cond) for nm in names):
                continue
            b = skip_ws(code, pclose + 1)
            if b >= n:
                continue
            if code[b] == "{":
                bend = self.fwd.get(b)
                if bend is None:
                    continue
                a, kind = b + 1, self._block_exit(b + 1, bend)
            else:
                a, bend = self._statement_span(pclose + 1)
                mm = re.match(r"(break|return)(?![\w$])", code[a:bend])
                kind = mm.group(1) if mm else None
            if kind is None:
                continue
            exits = self._exited_loops(a, kind)
            if exits:
                self.guards.append((a, bend, exits))

    # -- constants and variable kinds ----------------------------------------

    def _scan_constants(self):
        """String constants a record type can be read through: NAME = 'x' and NAME = { KEY: 'x' }."""
        code = self.code
        found = {}
        for m in re.finditer(r"(?<![\w$.])(?:const|var|let)\s+(" + IDENT + r")\s*=\s*(?=['\"])", code):
            value, end = self.string_at(m.end())
            eol = code.find("\n", end)
            rest = code[end:eol if eol != -1 else len(code)].strip()
            if rest and rest[0] not in ";,":
                continue        # part of a longer expression, not a plain constant
            found.setdefault(m.group(1), []).append((value, m.start()))
        # Only names declared exactly once are trusted.
        self.str_consts = {k: v[0] for k, v in found.items() if len(v) == 1}
        objects = {}
        for m in re.finditer(r"(?<![\w$.])(?:const|var|let)\s+(" + IDENT + r")\s*=\s*(?=\{)", code):
            close = self.fwd.get(m.end())
            if close is None:
                continue
            props = {}
            for (s, e) in self.split_top(m.end() + 1, close):
                t = skip_ws(code, s)
                km = IDENT_RE.match(code, t)
                if not km:
                    continue
                c = skip_ws(code, km.end())
                if c >= e or code[c] != ":":
                    continue
                v = skip_ws(code, c + 1)
                if v < e and code[v] in "'\"":
                    value, end = self.string_at(v)
                    if not code[end:e].strip():
                        props[km.group(0)] = value
            objects.setdefault(m.group(1), []).append((props, m.start()))
        self.obj_consts = {k: v[0] for k, v in objects.items() if len(v) == 1}
        # Whole-number constants, for page sizes: NAME = 1000, declared once and never changed.
        numbers = {}
        for m in re.finditer(r"(?<![\w$.])(?:const|var|let)\s+(" + IDENT + r")\s*=\s*(\d+)\s*(?=[;,\n])", code):
            numbers.setdefault(m.group(1), []).append((int(m.group(2)), m.start()))
        for name, found_nums in numbers.items():
            if len(found_nums) != 1:
                continue
            writes = re.findall(r"(?<![\w$.])" + re.escape(name) + r"\s*(?:[-+*/%]?=(?!=)|\+\+|--)", code)
            pre = re.findall(r"(?:\+\+|--)\s*" + re.escape(name) + r"(?![\w$])", code)
            if len(writes) == 1 and not pre:
                self.num_consts[name] = found_nums[0]

    def shadowed(self, name, use_pos, decl_pos):
        """True when a function parameter called `name` sits between the declaration and the use."""
        f = self.func_containing(use_pos)
        while f is not None and not (f.body_start <= decl_pos < f.body_end):
            if name in self._declared_params(f):
                return True
            f = f.parent
        return False

    def _visible(self, name, use_pos, decl_pos):
        owner = self.owner_of(decl_pos)
        if owner is not None and not (owner.body_start <= use_pos < owner.body_end):
            return False
        return not self.shadowed(name, use_pos, decl_pos)

    def _assumed(self, why):
        return {"class": "transaction", "rtype": None, "assumed": True,
                "detail": "ASSUMED transaction rate: " + why}

    def _classify_literal(self, literal, shown):
        cls = classify_record_type(literal, self.classes)
        if cls is None:
            return {"class": "transaction", "rtype": literal.lower(), "assumed": True,
                    "detail": "ASSUMED transaction rate: record type '%s' is not in the bundled lists"
                              % literal}
        return {"class": cls, "rtype": literal.lower(), "assumed": False,
                "detail": "%s, %s rate" % (shown, cls)}

    def _classify_value(self, v, e):
        code = self.code
        if v >= e:
            return self._assumed("type value is empty")
        if code[v] in "'\"":
            literal, end = self.string_at(v)
            if code[end:e].strip():
                return self._assumed("type is an expression")
            return self._classify_literal(literal, literal)
        expr = re.sub(r"\s+", "", code[v:e])
        m = re.fullmatch(IDENT + r"\.Type\.([A-Za-z0-9_]+)", expr)
        if m:
            literal = m.group(1).lower().replace("_", "")
            return self._classify_literal(literal, literal)
        if re.fullmatch(IDENT, expr):
            if expr in self.str_consts and self._visible(expr, v, self.str_consts[expr][1]):
                literal = self.str_consts[expr][0]
                return self._classify_literal(literal, "%s (constant %s)" % (literal, expr))
            return self._assumed("type comes from the variable %s" % expr)
        m = re.fullmatch(r"(" + IDENT + r")\.(" + IDENT + r")", expr)
        if m and m.group(1) in self.obj_consts:
            props, decl_pos = self.obj_consts[m.group(1)]
            if m.group(2) in props and self._visible(m.group(1), v, decl_pos):
                literal = props[m.group(2)]
                return self._classify_literal(literal, "%s (constant %s)" % (literal, expr))
        return self._assumed("type is the expression %s" % (expr if len(expr) <= 40 else expr[:37] + "..."))

    def _option_value(self, popen, names):
        """Find a top-level option in the object literal passed as the first argument."""
        code = self.code
        pclose = self.fwd.get(popen)
        if pclose is None:
            return None, "the call is not closed"
        a = skip_ws(code, popen + 1)
        if a >= pclose or code[a] != "{":
            return None, "options are not an object literal"
        oclose = self.fwd.get(a)
        if oclose is None:
            return None, "options are not an object literal"
        for (s, e) in self.split_top(a + 1, oclose):
            t = skip_ws(code, s)
            if t < e and code[t] in "'\"":
                key, kend = self.string_at(t)
            else:
                m = IDENT_RE.match(code, t)
                if not m:
                    continue
                key, kend = m.group(0), m.end()
            if key not in names:
                continue
            c = skip_ws(code, kend)
            if c >= e or code[c] != ":":
                return (t, kend), None        # shorthand property: the value is a variable
            return (skip_ws(code, c + 1), e), None
        return None, "no %s option found" % " or ".join(names)

    def _record_class(self, popen, names):
        span, why = self._option_value(popen, names)
        if span is None:
            return self._assumed(why)
        return self._classify_value(span[0], span[1])

    def _number_at(self, a, b):
        """Whole number written at code[a:b]: a literal or a constant declared once. Else None."""
        text = self.code[a:b].strip()
        if re.fullmatch(r"\d+", text):
            return int(text)
        if text in self.num_consts and self._visible(text, a, self.num_consts[text][1]):
            return self.num_consts[text][0]
        return None

    def _page_size(self, popen):
        """(page size, assumed) of a runPaged or runSuiteQLPaged call."""
        code = self.code
        pclose = self.fwd.get(popen)
        if pclose is None:
            return self.page_default, True
        a = skip_ws(code, popen + 1)
        if a >= pclose:
            return self.page_default, False         # no options: the documented default
        span, _ = self._option_value(popen, ("pageSize",))
        if span is None:
            return self.page_default, code[a] != "{"    # options held in a variable hide the size
        size = self._number_at(span[0], span[1])
        if size is None or size < 1:
            return self.page_default, True
        return size, False

    def _range_step(self, popen):
        """(rows per call, assumed) of a getRange call inside a paging loop."""
        span, _ = self._option_value(popen, ("end",))
        if span is not None:
            m = re.search(r"\+\s*(" + IDENT + r"|\d+)\s*$", self.code[span[0]:span[1]])
            if m:
                a = span[0] + m.start(1)
                step = self._number_at(a, a + len(m.group(1)))
                if step:
                    return step, False
        return self.range_cap, True

    def _task_type(self, popen):
        span, _ = self._option_value(popen, ("taskType",))
        if span is None:
            return None
        v, e = span
        if self.code[v] in "'\"":
            literal, _ = self.string_at(v)
            return literal.upper()
        expr = re.sub(r"\s+", "", self.code[v:e])
        m = re.fullmatch(IDENT + r"\.TaskType\.([A-Za-z0-9_]+)", expr)
        return m.group(1).upper() if m else None

    def chain_start(self, dot):
        """Start of the receiver expression that ends just before the dot at `dot`."""
        code = self.code
        j = dot - 1
        start = dot
        while True:
            while j >= 0 and code[j].isspace():
                j -= 1
            if j < 0:
                break
            ch = code[j]
            if ch in ")]":
                o = self.back.get(j)
                if o is None:
                    break
                start = o
                j = o - 1
                continue
            if is_ident_char(ch):
                k = j
                while k >= 0 and is_ident_char(code[k]):
                    k -= 1
                word = code[k + 1:j + 1]
                if word in KEYWORDS and word != "this":
                    break
                start = k + 1
                p = prev_sig(code, k + 1)
                if p >= 0 and code[p] == ".":
                    j = p - 1
                    continue
                break
            break
        return start

    def forward_chain(self, r):
        """End of the call chain that starts with the identifier at r."""
        code = self.code
        n = len(code)
        m = IDENT_RE.match(code, r)
        if not m:
            return r
        j = m.end()
        while True:
            k = skip_ws(code, j)
            if k < n and code[k] == ".":
                mm = IDENT_RE.match(code, skip_ws(code, k + 1))
                if not mm:
                    break
                j = mm.end()
                continue
            if k < n and code[k] in "([" and "\n" not in code[j:k]:
                c2 = self.fwd.get(k)
                if c2 is None:
                    break
                j = c2 + 1
                continue
            break
        return j

    def var_kind(self, name, use_pos):
        entries = self.var_kinds.get(name)
        if not entries:
            return None
        visible = [e for e in entries
                   if (e[1] is None or e[1].body_start <= use_pos < e[1].body_end)
                   and not self.shadowed(name, use_pos, e[0])]
        if not visible:
            return None
        before = [e for e in visible if e[0] < use_pos]
        return (before[-1] if before else visible[0])[2]

    def _apply_call(self, info, module, name, popen):
        """What a value becomes after `.name(...)` is called on it."""
        if module is not None:
            if module == "N/record" and name in ("load", "create", "copy", "transform"):
                rc = self._record_class(popen, ("toType",) if name == "transform" else ("type",))
                return {"kind": "record", "class": rc["class"], "assumed": rc["assumed"],
                        "detail": rc["detail"], "how": name}
            if module == "N/search" and name in ("create", "load"):
                return {"kind": "search"}
            if module == "N/query":
                if name in ("create", "load"):
                    return {"kind": "query"}
                if name == "runSuiteQL":
                    return {"kind": "queryresult"}
                if name == "runSuiteQLPaged":
                    size, assumed = self._page_size(popen)
                    return {"kind": "querypaged", "page_size": size, "page_assumed": assumed}
            if module == "N/file" and name in ("create", "load"):
                return {"kind": "file"}
            if module == "N/task" and name == "create":
                return {"kind": "task", "task_type": self._task_type(popen)}
            if module == RECOGNITION_MODULE and name == "create":
                return {"kind": "rectask"}
            return {"kind": None}
        kind = info.get("kind")
        if name == "run":
            return {"kind": "queryresult" if kind == "query" else "resultset"}
        if name == "runPaged":
            size, assumed = self._page_size(popen)
            return {"kind": "querypaged" if kind == "query" else "paged",
                    "page_size": size, "page_assumed": assumed}
        if kind == "query" and name == "toSuiteQL":
            return {"kind": "query"}        # SuiteQL.run and runPaged cost the same as Query's
        if name == "iterator":
            return {"kind": "iterator"}
        if kind == "record" and name.startswith("set"):
            return info
        return {"kind": None}

    def origin(self, cs, end, use_pos):
        """Describe the value produced by the chain code[cs:end].

        Besides the kind, the result carries 'src' (where the search or query behind the value
        was written, used to report one finding for one search) and 'made' (where the variable
        the chain starts from was assigned, None for a value built inline).
        """
        code = self.code
        m = IDENT_RE.match(code, cs)
        if not m:
            return {"kind": None, "src": cs, "made": None}
        root = m.group(0)
        j = m.end()
        module = self.aliases.get(root)
        if module is not None and self.alias_shadowed(root, use_pos):
            module = None
        info = {"kind": None}
        src = cs
        made = None
        if module is None:
            vk = self.var_kind(root, use_pos)
            if vk:
                info = dict(vk)
                src = vk.get("src", cs)
                made = vk.get("made")
        first = True
        member = self.member_aliases.get(root) if module is None and root not in self.named else None
        if member is not None:
            k = skip_ws(code, j)
            pclose = self.fwd.get(k) if k < end and code[k] == "(" else None
            if pclose is not None and pclose < end:
                info = self._apply_call(info, member[0], member[1], k)
                j = pclose + 1
                first = False
        while j < end:
            k = skip_ws(code, j)
            if k >= end:
                break
            if code[k] == ".":
                mm = IDENT_RE.match(code, skip_ws(code, k + 1))
                if not mm:
                    break
                name = mm.group(0)
                j = mm.end()
                pm = re.compile(r"\s*\.\s*promise\s*(?=\()").match(code, j)
                if pm:
                    j = pm.end()
                k3 = skip_ws(code, j)
                if k3 < end and code[k3] == "(":
                    pclose = self.fwd.get(k3)
                    if pclose is None or pclose >= end:
                        break
                    info = self._apply_call(info, module if first else None, name, k3)
                    j = pclose + 1
                else:
                    info = {"kind": None}
                first = False
                module = None
            elif code[k] in "([":
                pclose = self.fwd.get(k)
                if pclose is None or pclose >= end:
                    break
                j = pclose + 1
                info = {"kind": None}
                first = False
                module = None
            else:
                break
        info = dict(info)
        info["src"] = src
        info["made"] = made
        return info

    def _scan_vars(self):
        code = self.code
        for m in re.finditer(r"(?<![\w$.])(" + IDENT + r")\s*=(?![=>])\s*(?:await\s+)?", code):
            name = m.group(1)
            if name in KEYWORDS:
                continue
            r = m.end()
            end = self.forward_chain(r)
            if end <= r:
                continue
            info = self.origin(r, end, m.start())
            if info.get("kind") is None:
                continue
            if info["made"] is None:
                info["made"] = m.start()
            owner = self.owner_of(m.start())
            self.var_kinds.setdefault(name, []).append((m.start(), owner, info))
            if info["kind"] == "record" and info.get("how") == "load":
                self.load_vars.append((name, r, end, owner))

    def _var_uses(self, name, after, owner):
        """Methods called on a variable after `after`, and whether it is used any other way."""
        code = self.code
        limit = owner.body_end if owner else len(code)
        methods = []
        other = False
        for m in re.finditer(r"(?<![\w$.])" + re.escape(name) + r"(?![\w$])", code[after:limit]):
            q = after + m.end()
            k = skip_ws(code, q)
            if k < limit and code[k] == "=" and code[k + 1:k + 2] not in ("=", ">"):
                break
            if k < limit and code[k] == ".":
                mm = IDENT_RE.match(code, skip_ws(code, k + 1))
                if mm:
                    k3 = skip_ws(code, mm.end())
                    if k3 < limit and code[k3] == "(":
                        methods.append(mm.group(0))
                        continue
                    if mm.group(0) in ("id", "type"):
                        continue
            other = True
        return methods, other

    # -- events --------------------------------------------------------------

    def _add(self, ev):
        owner = self.owner_of(ev.pos)
        self.events.setdefault(id(owner) if owner else None, []).append(ev)

    def _module_known(self, module):
        """True when costs.json speaks for this N/ module: it prices a call or lists it as free."""
        return module in self._cost_modules or module in self._free_modules

    def _module_call(self, pos, popen, module, meth, recv, shadowed=False):
        short = module.split("/", 1)[1]
        key = module + "." + meth
        entry = self.costs["calls"].get(key)
        line = self.line_of(pos)
        label = "%s.%s" % (short, meth)
        if entry is None:
            if shadowed:
                return      # a method of the local object that hides the alias
            if not self._module_known(module):
                self._add(Event(pos, line, "cost", label=label, units=0, flags=["unpriced"],
                                detail="NOT IN THE COST TABLE, units not counted: costs.json has no "
                                       "entry for %s" % module))
            elif module == "N/search" and meth == "create":
                self._add(Event(pos, line, "marker", label=label, tags={"gov003": pos}))
            return
        tags = {}
        if (module == "N/search" and meth in ("create", "load")) or (
                module == "N/query" and meth in ("runSuiteQL", "runSuiteQLPaged")):
            tags["gov003"] = pos
        if module in HTTP_MODULES:
            tags["gov004"] = True
        flags = []
        detail = ""
        if entry.get("priced_by") == "record_class":
            rc = self._record_class(popen, ("fromType",) if meth == "transform" else ("type",))
            units = entry["units"][rc["class"]]
            detail = rc["detail"]
            if rc["assumed"]:
                flags.append("assumed")
        else:
            units = entry["units"]
        if shadowed:
            if "assumed" not in flags:
                flags.append("assumed")
            detail = (detail + "; " if detail else "") + (
                "ASSUMED module call: '%s' is also a parameter or local variable in this function" % recv)
        self._add(Event(pos, line, "cost", key=key, label=label, units=units, flags=flags,
                        detail=detail, tags=tags))

    def _literal_option(self, popen, name):
        """True when the call's only argument, or its `name` option, is a plain number."""
        code = self.code
        pclose = self.fwd.get(popen)
        if pclose is None:
            return False
        if re.fullmatch(r"\s*\d+\s*", code[popen + 1:pclose]):
            return True
        span, _ = self._option_value(popen, (name,))
        return span is not None and re.fullmatch(r"\s*\d+\s*", code[span[0]:span[1]]) is not None

    def _method_call(self, m):
        code = self.code
        costs = self.costs["methods"]
        dot = m.start()
        meth = m.group(1)
        popen = m.end() - 1
        cs = self.chain_start(dot)
        chain = code[cs:dot].strip()
        if not chain:
            return
        if chain in self.aliases and not self.alias_shadowed(chain, dot):
            return      # alias.method( is priced as a module call
        info = self.origin(cs, dot, dot)
        kind = info.get("kind")
        line = self.line_of(dot)
        tags = {}
        if meth == "save":
            if kind == "record":
                entry = costs["Record.save"]
                flags = ["assumed"] if info.get("assumed") else []
                self._add(Event(dot, line, "cost", key="Record.save", label="Record.save",
                                units=entry["units"][info["class"]], flags=flags,
                                detail=info.get("detail", "")))
            elif kind == "file":
                self._add(Event(dot, line, "cost", key="File.save", label="File.save",
                                units=costs["File.save"]["units"]))
            elif kind == "search":
                self._add(Event(dot, line, "cost", key="Search.save", label="Search.save",
                                units=costs["Search.save"]["units"]))
            elif kind is None:
                entry = costs["Record.save"]
                self._add(Event(dot, line, "cost", key="Record.save", label="Record.save",
                                units=entry["units"]["transaction"], flags=["assumed"],
                                detail="ASSUMED transaction rate: '%s' is not tied to a load, create, "
                                       "copy or transform in this function" % _short(chain)))
            return
        if meth in ("each", "getRange"):
            if kind != "resultset":
                return
            key = "ResultSet." + meth
            if meth == "each":
                tags["gov006"] = {"method": "each"}
            else:
                literal = self._literal_range(popen)
                tags["gov006"] = {"method": "getRange", "range": literal}
                if literal is None:
                    # start and end move from pass to pass: a loop here pages through one search
                    step, assumed = self._range_step(popen)
                    self._page_loop(dot, info.get("made"), step, assumed)
            self._add(Event(dot, line, "cost", key=key, label=key, units=costs[key]["units"], tags=tags))
            return
        if meth == "fetch":
            if kind == "paged":
                if not self._literal_option(popen, "index"):
                    self._page_loop(dot, info.get("made"), info.get("page_size", self.page_default),
                                    bool(info.get("page_assumed")))
                self._add(Event(dot, line, "cost", key="PagedData.fetch", label="PagedData.fetch",
                                units=costs["PagedData.fetch"]["units"], detail="one page"))
            return
        if meth == "submit":
            if kind == "rectask" and "RecognitionTask.submit" in costs:
                self._add(Event(dot, line, "cost", key="RecognitionTask.submit", label="RecognitionTask.submit",
                                units=costs["RecognitionTask.submit"]["units"]))
            if kind != "task":
                return
            entry = costs["Task.submit"]
            task_type = info.get("task_type")
            if task_type in entry["units"]:
                self._add(Event(dot, line, "cost", key="Task.submit", label="Task.submit",
                                units=entry["units"][task_type], detail="task type " + task_type))
            else:
                self._add(Event(dot, line, "cost", key="Task.submit", label="Task.submit",
                                units=max(entry["units"].values()), flags=["assumed"],
                                detail="ASSUMED highest task rate: task type not read from the code"))
            return
        # run and runPaged
        pclose = self.fwd.get(popen)
        follows = ""
        if pclose is not None:
            fm = re.compile(r"\s*\.\s*(each|getRange|fetch|asMappedResults|results|iterator)\b").match(
                code, pclose + 1)
            follows = fm.group(1) if fm else ""
        src = info.get("src", cs)       # where the search was written: one finding for one search
        if meth == "run":
            if kind in ("search", "query") or follows in ("each", "getRange"):
                tags["gov003"] = src
            if kind == "query":
                self._add(Event(dot, line, "cost", key="Query.run", label="Query.run",
                                units=costs["Query.run"]["units"], tags=tags))
            elif kind is None and follows in ("asMappedResults", "results", "iterator"):
                tags["gov003"] = src
                self._add(Event(dot, line, "cost", key="Query.run", label="Query.run",
                                units=costs["Query.run"]["units"], flags=["assumed"], tags=tags,
                                detail="ASSUMED query: '%s' is not tied to a query in this function, "
                                       "but its result is read like one" % _short(chain)))
            elif tags:
                self._add(Event(dot, line, "marker", label="Search.run", tags=tags))
            return
        tags["gov003"] = src
        if kind in ("query", "search"):
            key = "Query.runPaged" if kind == "query" else "Search.runPaged"
            self._add(Event(dot, line, "cost", key=key, label=key, units=costs[key]["units"], tags=tags))
        else:
            # Search.runPaged is cheaper than Query, SuiteQL and Dataset runPaged. Without knowing
            # which one this is, the higher rate is used and the row is flagged.
            self._add(Event(dot, line, "cost", key="Query.runPaged", label="runPaged",
                            units=costs["Query.runPaged"]["units"], flags=["assumed"], tags=tags,
                            detail="ASSUMED query rate: '%s' is not tied to a search or query in this "
                                   "function" % _short(chain)))

    def _literal_range(self, popen):
        """end - start of a getRange call when both are numeric literals, else None."""
        values = {}
        for name in ("start", "end"):
            span, _ = self._option_value(popen, (name,))
            if span is None:
                return None
            text = self.code[span[0]:span[1]].strip()
            if not re.fullmatch(r"\d+", text):
                return None
            values[name] = int(text)
        return values["end"] - values["start"]

    def _prop_target(self, recv, meth, pos):
        """Function stored on an object that `recv.meth(` at pos refers to, or None."""
        cands = [f for f in self.props
                 if f.name == meth and (recv == "this" or (f.holder and f.holder == recv))]
        if not cands:
            return None
        if recv != "this":
            return self._pick_visible(cands, pos)
        if len(cands) == 1:
            return cands[0]
        # Several objects have a method of this name: take the one on the caller's own object.
        caller = self.func_containing(pos)
        while caller is not None and caller.kind not in ("prop", "method"):
            caller = caller.parent
        if caller is None:
            return None
        home = self.enclosing_open(caller.def_start)
        same = [f for f in cands if f.kind in ("prop", "method") and self.enclosing_open(f.def_start) == home]
        return same[0] if len(same) == 1 else None

    def _scan_events(self):
        code = self.code
        def_positions = set()
        for f in self.funcs:
            if f.name_pos is not None:
                def_positions.add(f.name_pos)
        # module-level calls and cross-file calls: alias.method(
        pat = r"(?<![\w$.])(" + IDENT + r")\s*\.\s*(" + IDENT + r")\s*(?:\.\s*promise\s*)?\("
        for m in re.finditer(pat, code):
            recv, meth = m.group(1), m.group(2)
            pos = m.start()
            popen = m.end() - 1
            if recv in self.aliases:
                module = self.aliases[recv]
                if module.startswith("N/"):
                    self._module_call(pos, popen, module, meth, recv, self.alias_shadowed(recv, pos))
                else:
                    self._add(Event(pos, self.line_of(pos), "xcall", module=module, export=meth,
                                    label="%s.%s" % (recv, meth)))
                continue
            if meth in PRICED_METHODS:
                continue
            target = self._prop_target(recv, meth, pos)
            if target is not None and not (target.def_start <= pos < target.body_start):
                self._add(Event(pos, self.line_of(pos), "call", target=target, label="%s.%s" % (recv, meth)))
        # methods priced by their receiver
        for m in re.finditer(r"\.\s*(" + "|".join(PRICED_METHODS) + r")\s*(?:\.\s*promise\s*)?\(", code):
            self._method_call(m)
        # calls to local functions, and module aliases called as functions
        for m in re.finditer(r"(?<![\w$.])(" + IDENT + r")\s*\(", code):
            name = m.group(1)
            pos = m.start()
            if name in KEYWORDS or pos in def_positions:
                continue
            if name in self.aliases and not self.aliases[name].startswith("N/"):
                self._add(Event(pos, self.line_of(pos), "xcall", module=self.aliases[name], export=None,
                                label=name))
                continue
            if name not in self.named:
                member = self.member_aliases.get(name)
                if member is not None:
                    self._module_call(pos, m.end() - 1, member[0], member[1], name)
                continue
            q = prev_sig(code, pos)
            if q >= 7 and code[q - 7:q + 1] == "function":
                continue
            target = self.resolve_named(name, pos)
            if target is not None:
                self._add(Event(pos, self.line_of(pos), "call", target=target, label=name))
        # a named local function passed straight to forEach, map, each, ...
        for m in re.finditer(r"\.\s*(" + "|".join(LOOP_METHODS) + r")\s*\(", code):
            popen = m.end() - 1
            pclose = self.fwd.get(popen)
            if pclose is None:
                continue
            pm = re.search(r"\.\s*pageRanges\s*$", code[max(0, m.start() - 40):m.start()])
            page_dot = max(0, m.start() - 40) + pm.start() if pm else None
            for (s, e) in self.split_top(popen + 1, pclose):
                arg = code[s:e].strip()
                if not re.fullmatch(IDENT, arg):
                    continue
                target = self.resolve_named(arg, s)
                if target is not None:
                    self._add(Event(s, self.line_of(m.start()), "call", target=target, label=arg,
                                    extra_depth=0 if pm else 1, page_dot=page_dot))
        for m in re.finditer(r"(?<![\w$])getRemainingUsage(?![\w$])", code):
            self._add(Event(m.start(), self.line_of(m.start()), "marker", label="getRemainingUsage",
                            tags={"usage_check": True}))
        # GOV001 and GOV002 candidates: what happens to a loaded record
        for (name, lpos, stmt_end, owner) in self.load_vars:
            methods, other = self._var_uses(name, stmt_end, owner)
            if other or not methods:
                continue
            used = set(methods)
            sets = sum(1 for x in methods if x in ("setValue", "setText"))
            line = self.line_of(lpos)
            if used <= {"getValue", "getText"}:
                self._add(Event(lpos, line, "marker", label="record.load",
                                tags={"gov001": {"var": name, "reads": len(methods)}}))
            elif used <= {"setValue", "setText", "save"} and "save" in used and 1 <= sets <= 3:
                self._add(Event(lpos, line, "marker", label="record.load",
                                tags={"gov002": {"var": name, "sets": sets}}))
        for evs in self.events.values():
            evs.sort(key=lambda ev: ev.pos)

    # -- exports -------------------------------------------------------------

    def _parse_object(self, obrace):
        code = self.code
        close = self.fwd.get(obrace)
        if close is None:
            return
        for (s, e) in self.split_top(obrace + 1, close):
            t = skip_ws(code, s)
            if t >= e or code.startswith("...", t):
                continue
            if code[t] in "'\"":
                key, kend = self.string_at(t)
            else:
                m = IDENT_RE.match(code, t)
                if not m:
                    continue
                key, kend = m.group(0), m.end()
            if key in ("async", "get", "set") and IDENT_RE.match(code, skip_ws(code, kend)):
                t = skip_ws(code, kend)
                m = IDENT_RE.match(code, t)
                key, kend = m.group(0), m.end()
            nxt = skip_ws(code, kend)
            if nxt >= e:
                self._export_ref(key, key, t)
            elif code[nxt] == ":":
                v = skip_ws(code, nxt + 1)
                func = self.func_at.get(v)
                if func is not None:
                    self.exports[key] = func
                else:
                    self._export_ref(key, code[v:e].strip(), v)
            elif code[nxt] == "(":
                func = self.func_at.get(t)
                if func is not None:
                    self.exports[key] = func

    def _export_ref(self, key, expr, pos):
        target = self.resolve_named(expr, pos) if re.fullmatch(IDENT, expr) else None
        if target is not None:
            self.exports[key] = target
        elif expr:
            self.export_notes.append("export '%s' points at '%s', which is not a function in this file"
                                     % (key, _short(expr)))

    def _parse_exports(self):
        if self.module_body is None:
            return
        code = self.code
        s, e = self.module_body
        ret = None
        j = s
        while j < e:
            ch = code[j]
            if ch in "([{":
                c2 = self.fwd.get(j)
                if c2 is None:
                    break
                j = c2 + 1
                continue
            if code.startswith("return", j) and (j == 0 or not is_ident_char(code[j - 1])) and (
                    j + 6 >= len(code) or not is_ident_char(code[j + 6])):
                ret = j
            j += 1
        if self.exports_param:
            self._exports_from_holder(self.exports_param)
        if ret is None:
            return
        k = skip_ws(code, ret + 6)
        if k < e and code[k] == "{":
            self._parse_object(k)
            return
        m = IDENT_RE.match(code, k)
        if m:
            self._exports_from_holder(m.group(0))

    def _exports_from_holder(self, holder):
        """Entry points attached to an object: holder = {...} or holder.name = fn."""
        code = self.code
        s, e = self.module_body
        om = re.search(r"(?<![\w$.])" + re.escape(holder) + r"\s*=\s*\{", code[s:e])
        if om:
            self._parse_object(s + om.end() - 1)
        for f in self.props:
            if f.kind == "member" and f.holder == holder:
                self.exports[f.name] = f
        pat = r"(?<![\w$.])" + re.escape(holder) + r"\s*\.\s*(" + IDENT + r")\s*=\s*(" + IDENT + r")\s*(?=[;\n])"
        for am in re.finditer(pat, code[s:e]):
            target = self.resolve_named(am.group(2), s + am.start())
            if am.group(1) not in self.exports and target is not None:
                self.exports[am.group(1)] = target


def _short(text, limit=40):
    text = re.sub(r"\s+", " ", text.strip())
    return text if len(text) <= limit else text[:limit - 3] + "..."


# ---------------------------------------------------------------------------
# Analysis across files
# ---------------------------------------------------------------------------

_DEEP = object()        # returned by flatten when a helper chain is cut for being too long


def _enter_loop(depth, page, new_page):
    """Loop position inside one more loop, when that loop walks pages of size new_page[0]."""
    if depth == 0 and page is None:
        return 0, new_page
    return depth + 1, page


def _compose(site_depth, site_page, depth, page):
    """Loop position of a callee's call, as seen from the call site."""
    if site_depth == 0 and site_page is None:
        return depth, page
    return site_depth + depth + (1 if page is not None else 0), site_page


def _join(detail, note):
    return (detail + "; " if detail else "") + note


def _largest_n(cost_at, limit):
    """Largest row count whose cost stays within the limit. cost_at must not decrease."""
    if cost_at(1) > limit:
        return 0
    lo, hi = 1, 2
    while cost_at(hi) <= limit:
        lo, hi = hi, hi * 2
        if hi > 10 ** 12:
            return lo
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if cost_at(mid) <= limit:
            lo = mid
        else:
            hi = mid
    return lo


class Analyzer(object):
    def __init__(self, root, files, costs, limits, assume_rows, rows_is_default=False, ignore_modules=()):
        self.root = root
        self.root_resolved = root.resolve()
        self.files = files
        self.costs = costs
        self.limits = limits
        self.rows = assume_rows
        self.rows_is_default = rows_is_default
        self.ignore_modules = set(ignore_modules)
        caps = limits["result_caps"]
        self.page_default = caps.get("PagedData.defaultPageSize", {}).get("rows", DEFAULT_PAGE_SIZE)
        self.range_cap = caps["ResultSet.getRange"]["rows"]
        self._ctx = {}
        self._by_rel = {}
        self._memo = {}
        self._active = set()
        self._depth = 0
        self.reached_libs = set()

    # -- files ---------------------------------------------------------------

    def rel(self, path):
        try:
            return path.resolve().relative_to(self.root_resolved).as_posix()
        except ValueError:
            return path.name

    def ctx(self, path):
        key = str(path.resolve())
        if key not in self._ctx:
            text, note = decode_source(path.read_bytes())
            ctx = FileCtx(path, self.rel(path), text, self.costs, self.page_default, self.range_cap,
                          [note] if note else [])
            self._ctx[key] = ctx
            self._by_rel[ctx.rel] = ctx
        return self._ctx[key]

    def resolve_module(self, ctx, dep):
        """(file, None) for a custom module inside the scanned folder, or (None, reason).

        Two forms are followed: a relative path, and an absolute /SuiteScripts/ path whose whole
        remainder exists. A bundle or SuiteApp path, a bare name and a name mapped through
        @NAmdConfig are never matched to a local file that happens to share the file name.
        """
        d = dep.replace("\\", "/").strip()
        low = d.lower()
        missing = "module '%s' was not found in the scanned folder" % dep
        cands = []
        if d.startswith("./") or d.startswith("../"):
            cands.append(ctx.path.parent / d)
        elif low.startswith(BUNDLE_PREFIXES):
            return None, "module '%s' is a bundle or SuiteApp path, which is not followed" % dep
        elif low.startswith("/suitescripts/"):
            parts = [x for x in d.split("/")[2:] if x and x != "."]
            if not parts or ".." in parts:
                return None, missing
            try:
                for anc in ctx.path.resolve().parents:
                    if anc.name.lower() == "suitescripts":
                        cands.append(anc.joinpath(*parts))
                        break
            except OSError:
                pass
            cands.append(self.root.joinpath(*parts))
        else:
            return None, ("module '%s' is not a relative or /SuiteScripts/ path (a name mapped through "
                          "@NAmdConfig is not followed)" % dep)
        for cand in cands:
            for q in (cand, cand.with_name(cand.name + ".js")):
                try:
                    rp = q.resolve()
                    if rp.is_file() and self.root_resolved in rp.parents:
                        return rp, None
                except OSError:
                    continue
        return None, missing

    def limit_for(self, script_type, entry_name):
        """Limit entry for an entry point, plus whether the name is a standard one."""
        if not script_type:
            return None, False
        rows = [r for r in self.limits["limits"] if r["script_type"].lower() == script_type.lower()]
        for r in rows:
            if entry_name in r["entry_points"]:
                return r, True
        return None, False

    # -- flattening ----------------------------------------------------------

    def flatten(self, ctx, func):
        """Every cost and marker reachable from func, with loop position relative to func.

        Returns None for a call back into a function that is still being flattened, and _DEEP
        when the helper chain is longer than MAX_CALL_DEPTH.
        """
        key = (ctx.rel, func.body_start)
        if key in self._memo:
            return self._memo[key]
        if key in self._active:
            return None
        if self._depth >= MAX_CALL_DEPTH:
            return _DEEP
        self._active.add(key)
        self._depth += 1
        try:
            items = self._flatten_body(ctx, func)
        finally:
            self._depth -= 1
            self._active.discard(key)
        self._memo[key] = items
        return items

    def _flatten_body(self, ctx, func):
        items = []

        def note(kind, ev, depth, page, outer, once, flag, detail):
            items.append({
                "kind": kind, "file": ctx.rel, "line": ev.line, "pos": ev.pos, "depth": depth,
                "page": page, "outer": outer, "once": once, "via": (), "key": None,
                "label": ev.label + "()", "units": 0, "flags": [flag], "tags": {}, "detail": detail,
            })

        for ev in ctx.events_for(func):
            depth, outer_line, page, once = ctx.loop_info(func, ev.pos)
            outer = (ctx.rel, outer_line) if outer_line is not None else None
            if ev.kind in ("cost", "marker"):
                items.append({
                    "kind": ev.kind, "file": ctx.rel, "line": ev.line, "pos": ev.pos, "depth": depth,
                    "page": page, "outer": outer, "once": once, "via": (), "key": ev.key,
                    "label": ev.label, "units": ev.units, "flags": list(ev.flags),
                    "detail": ev.detail, "tags": ev.tags,
                })
                continue
            if ev.kind == "call":
                target_ctx, target = ctx, ev.target
            else:
                if ev.module in self.ignore_modules:
                    continue
                target_ctx, target, why = self._resolve_xcall(ctx, ev)
                if target is None:
                    note("unresolved", ev, depth, page, outer, once, "unresolved",
                         "unresolved cross-file call, units not counted: " + why)
                    continue
                items.append({
                    "kind": "marker", "file": ctx.rel, "line": ev.line, "pos": ev.pos, "depth": depth,
                    "page": page, "outer": outer, "once": once, "via": (), "key": None,
                    "label": ev.label, "units": 0, "flags": [], "detail": "",
                    "tags": {"lib": target_ctx.rel},
                })
            # the loop position the callee starts from
            site_depth, site_page, site_outer = depth, page, outer
            if ev.page_dot is not None:
                site_depth, site_page = _enter_loop(depth, page, ctx._page_of(ev.page_dot))
            elif ev.extra_depth:
                site_depth += ev.extra_depth
            if site_outer is None and (ev.extra_depth or ev.page_dot is not None):
                site_outer = (ctx.rel, ev.line)
            sub = self.flatten(target_ctx, target)
            if sub is None:
                note("recursive", ev, site_depth, site_page, site_outer, once, "recursive",
                     "recursive call, units counted for one pass only")
                continue
            if sub is _DEEP:
                note("truncated", ev, site_depth, site_page, site_outer, once, "truncated",
                     "helper chain longer than %d calls, units below this call not counted" % MAX_CALL_DEPTH)
                continue
            in_loop = site_depth > 0 or site_page is not None
            for it in sub:
                copy = dict(it)
                copy["depth"], copy["page"] = _compose(site_depth, site_page, it["depth"], it["page"])
                copy["outer"] = site_outer if in_loop else it["outer"]
                copy["once"] = it["once"] or once
                copy["via"] = (target.name or ev.label,) + it["via"]
                items.append(copy)
        return items

    def _resolve_xcall(self, ctx, ev):
        path, why = self.resolve_module(ctx, ev.module)
        if path is None:
            return None, None, why
        try:
            lib = self.ctx(path)
        except Exception as exc:        # unreadable or unparseable helper: keep the rest of the run
            return None, None, "module file %s could not be analysed (%s)" % (path.name, type(exc).__name__)
        if ev.export is None:
            return None, None, "module '%s' is called as a function" % ev.module
        func = lib.exports.get(ev.export)
        if func is None:
            return None, None, "'%s' is not a function returned by %s" % (ev.export, lib.rel)
        self.reached_libs.add(lib.rel)
        return lib, func, ""

    # -- one entry point -----------------------------------------------------

    def analyze_entry(self, ctx, name, func, limit_row, standard_name):
        items = self.flatten(ctx, func)
        if items is None or items is _DEEP:
            items = []
        rows = self.rows
        contributors = []
        fixed = per = nested = 0
        pages = {}
        counts = {}
        guarded = set()
        for it in items:
            if it["kind"] == "marker":
                if it["tags"].get("usage_check") and it["outer"] is not None:
                    guarded.add(it["outer"])
                continue
            flags = list(it["flags"])
            detail = it["detail"]
            page_size = None
            if it["depth"] == 0 and it["page"] is None:
                level = "fixed"
                fixed += it["units"]
                if it["once"]:
                    detail = _join(detail, ONCE_NOTE)
            elif it["depth"] == 0:
                level = "per_page"
                page_size, page_assumed = it["page"]
                pages[page_size] = pages.get(page_size, 0) + it["units"]
                if page_assumed:
                    if "assumed" not in flags:
                        flags.append("assumed")
                    detail = _join(detail, "ASSUMED page size %s: the page size was not read from the code"
                                   % fmt(page_size))
            elif it["depth"] == 1:
                level = "per_iteration"
                per += it["units"]
            else:
                level = "nested"
                nested += it["units"]
            for flag in flags:
                counts[flag] = counts.get(flag, 0) + 1
            contributors.append({
                "file": it["file"], "line": it["line"], "call": it["label"], "units": it["units"],
                "counted_as": level, "loop_depth": it["depth"], "page_size": page_size, "flags": flags,
                "detail": detail, "via": list(it["via"]),
            })
        contributors.sort(key=lambda c: (c["file"] != ctx.rel, c["file"], c["line"]))
        has_nested = any(c["counted_as"] == "nested" for c in contributors)
        loop_units = per + nested

        def cost_at(n):
            return fixed + loop_units * n + sum(u * (-(-n // size)) for size, u in pages.items())

        projected = cost_at(rows)
        page_costs = [{"page_size": size, "units": pages[size], "pages": -(-rows // size)}
                      for size in sorted(pages)]
        limit = limit_row["units"] if limit_row else None
        reasons = []
        failed = False
        if limit is None:
            reasons.append("no limit for script type %s in the limits table" % (ctx.script_type or "unknown"))
            max_safe = None
        else:
            if projected > limit:
                failed = True
                reasons.append("%s units at %s rows is over the limit of %s"
                               % (fmt(projected), fmt(rows), fmt(limit)))
            elif projected * 10 > limit * 7:
                reasons.append("%s units at %s rows is above 70 percent of the limit of %s"
                               % (fmt(projected), fmt(rows), fmt(limit)))
            if loop_units == 0 and not any(pages.values()):
                max_safe = None
            elif not pages:
                max_safe = max(0, (limit - fixed) // loop_units)
            else:
                max_safe = _largest_n(cost_at, limit)
        if counts.get("assumed"):
            reasons.append("%d call(s) priced on an assumption" % counts["assumed"])
        if counts.get("unresolved"):
            reasons.append("%d unresolved cross-file call(s), units not counted" % counts["unresolved"])
        if counts.get("unpriced"):
            reasons.append("%d call(s) into an N/ module that costs.json does not list, units not counted"
                           % counts["unpriced"])
        if counts.get("recursive"):
            reasons.append("%d recursive call(s), depth unknown" % counts["recursive"])
        if counts.get("truncated"):
            reasons.append("%d helper chain(s) longer than %d calls, units not counted past that point"
                           % (counts["truncated"], MAX_CALL_DEPTH))
        if has_nested:
            reasons.append("governed calls inside nested loops, cost grows with the product of both counts")
        verdict = "FAIL" if failed else ("WARN" if reasons else "PASS")
        return {
            "name": name,
            "line": func.line,
            "limit": limit,
            "limit_label": limit_row["label"] if limit_row else None,
            "limit_per": limit_row.get("per", "execution") if limit_row else None,
            "fixed_units": fixed,
            "per_iteration_units": per,
            "nested_units": nested,
            "per_page_units": sum(pages.values()),
            "page_costs": page_costs,
            "max_safe_iterations": max_safe,
            "assumed_rows": rows,
            "projected_units": projected,
            "verdict": verdict,
            "reasons": reasons,
            "usage_guarded_loops": [{"file": g[0], "line": g[1]} for g in sorted(guarded)],
            "contributors": contributors,
        }, items

    def findings_for(self, ctx, entry_name, items):
        """Turn markers and tagged costs into GOV001 to GOV006 findings."""
        caps = self.limits["result_caps"]
        cap_each = caps["ResultSet.each"]["rows"]
        cap_range = caps["ResultSet.getRange"]["rows"]
        out = []
        seen_gov003 = set()

        def add(code, it, message):
            out.append({"code": code, "title": FINDING_TITLES[code], "file": it["file"], "line": it["line"],
                        "message": message, "fix_pattern": FINDING_FIX[code], "entry_points": [entry_name]})

        for it in items:
            tags = it.get("tags") or {}
            in_loop = it["depth"] >= 1 or it["page"] is not None
            if "gov001" in tags and in_loop:
                add("GOV001", it, "record.load runs inside a loop and '%s' is only read with getValue or "
                                  "getText. search.lookupFields reads the same fields for 1 unit, and one "
                                  "search before the loop reads them for every row at once."
                    % tags["gov001"]["var"])
            if "gov002" in tags:
                add("GOV002", it, "'%s' is loaded, %d field(s) are set and it is saved, with no sublist "
                                  "work. record.submitFields writes body fields in one call for a "
                                  "third of the units." % (tags["gov002"]["var"], tags["gov002"]["sets"]))
            if "gov003" in tags and in_loop:
                key = (it["file"], tags["gov003"])
                if key not in seen_gov003:
                    seen_gov003.add(key)
                    add("GOV003", it, "A search or query is created or run on every iteration (%s). Run it "
                                      "once before the loop and read the rows from a map keyed by id."
                        % it["label"])
            if "gov004" in tags and in_loop:
                add("GOV004", it, "%s runs on every iteration: %d units each, plus network time that counts "
                                  "against the script time limit." % (it["label"], it["units"]))
            if "gov006" in tags:
                info = tags["gov006"]
                if info["method"] == "each" and self.rows > cap_each:
                    add("GOV006", it, "ResultSet.each stops after %s results (verify against the current "
                                      "N/search help). The assumed %s rows would be cut short without an "
                                      "error." % (fmt(cap_each), fmt(self.rows)))
                elif info["method"] == "getRange":
                    literal = info.get("range")
                    if literal is not None and literal > cap_range:
                        add("GOV006", it, "getRange asks for %s rows in one call. One call returns at most "
                                          "%s (verify against the current N/search help)."
                            % (fmt(literal), fmt(cap_range)))
                    elif not in_loop and self.rows > cap_range:
                        add("GOV006", it, "A single getRange call returns at most %s results (verify "
                                          "against the current N/search help). The assumed %s rows need a "
                                          "paged search or a getRange loop." % (fmt(cap_range), fmt(self.rows)))
        if (ctx.script_type or "").lower() == "scheduledscript":
            priced = {}
            checked = set()
            for it in items:
                if it["outer"] is None or not (it["depth"] >= 1 or it["page"] is not None):
                    continue
                if (it.get("tags") or {}).get("usage_check"):
                    checked.add(it["outer"])
                elif it["kind"] == "cost" and it["units"] > 0:
                    priced.setdefault(it["outer"], 0)
                    priced[it["outer"]] += it["units"]
            for outer in sorted(priced):
                if outer in checked:
                    continue
                out.append({
                    "code": "GOV005", "title": FINDING_TITLES["GOV005"], "file": outer[0], "line": outer[1],
                    "message": "This loop makes governed calls (%d units per pass) and never reads "
                               "getRemainingUsage. A Scheduled script that runs out of units stops where it "
                               "is, with the work half done." % priced[outer],
                    "fix_pattern": FINDING_FIX["GOV005"], "entry_points": [entry_name],
                })
        return out

    # -- whole run -------------------------------------------------------------

    @staticmethod
    def _skipped(rel, note):
        return {"file": rel, "role": "skipped", "notes": [note], "entry_points": [], "findings": [],
                "unreached_calls": []}

    def _analyze_file(self, ctx, report):
        """Budget every entry point of one script file. Returns [(entry, items)]."""
        found = []
        merged = {}
        for name, func in ctx.exports.items():
            limit_row, standard = self.limit_for(ctx.script_type, name)
            if limit_row is None and any(r["script_type"].lower() == ctx.script_type.lower()
                                         for r in self.limits["limits"]):
                report["notes"].append("'%s' is returned by the module but is not an entry point "
                                       "for %s: not budgeted" % (name, ctx.script_type))
                continue
            entry, items = self.analyze_entry(ctx, name, func, limit_row, standard)
            found.append((entry, items))
            for f in self.findings_for(ctx, name, items):
                key = (f["code"], f["file"], f["line"])
                if key in merged:
                    if name not in merged[key]["entry_points"]:
                        merged[key]["entry_points"].append(name)
                else:
                    merged[key] = f
        report["entry_points"] = sorted((e for e, _ in found), key=lambda e: e["line"])
        report["findings"] = sorted(merged.values(), key=lambda f: (f["file"], f["line"], f["code"]))
        return found

    @staticmethod
    def _unreached(ctx, reached):
        """Priced calls in a file that no analysed function leads to."""
        out = []
        for evs in ctx.events.values():
            for ev in evs:
                if ev.kind == "cost" and (ctx.rel, ev.pos) not in reached:
                    owner = ctx.owner_of(ev.pos)
                    out.append({"line": ev.line, "call": ev.label, "units": ev.units,
                                "function": owner.name if owner else None})
        out.sort(key=lambda c: (c["line"], c["call"]))
        return out

    @staticmethod
    def _downgrade(entry, reason):
        entry["reasons"].append(reason)
        if entry["verdict"] == "PASS":
            entry["verdict"] = "WARN"

    def run(self):
        file_reports = []
        libraries = {}
        analysed = []           # (ctx, report) for script files with at least one entry point
        entry_libs = []         # (entry, library files it reached)
        reached = set()         # (file, position) of every priced call an entry point leads to
        problems = 0
        for path in self.files:
            rel = self.rel(path)
            try:
                size = path.stat().st_size
            except OSError:
                file_reports.append(self._skipped(rel, "could not be read"))
                problems += 1
                continue
            if size > MAX_FILE_BYTES:
                file_reports.append(self._skipped(rel, "larger than %d bytes, not analysed" % MAX_FILE_BYTES))
                continue
            try:
                ctx = self.ctx(path)
            except OSError:
                file_reports.append(self._skipped(rel, "could not be read"))
                problems += 1
                continue
            except Exception as exc:        # one unparseable file must not lose the other results
                file_reports.append(self._skipped(
                    rel, "could not be analysed (%s): this file was NOT analysed" % type(exc).__name__))
                problems += 1
                continue
            report = {"file": rel, "api_version": ctx.api_version, "script_type": ctx.script_type,
                      "role": "entry", "notes": list(ctx.read_notes), "entry_points": [], "findings": [],
                      "unreached_calls": []}
            if not ctx.is_suitescript2:
                report["role"] = "skipped"
                report["notes"].append("no define() or require() module found: not a SuiteScript 2.x file. "
                                       "SuiteScript 1.0 is not covered.")
                file_reports.append(report)
                continue
            if not ctx.script_type:
                report["role"] = "library"
                libraries[rel] = report
                file_reports.append(report)
                continue
            if ctx.api_version and ctx.api_version.startswith("1"):
                report["notes"].append("@NApiVersion %s: only SuiteScript 2.x calls are priced" % ctx.api_version)
            report["notes"].extend(ctx.export_notes)
            try:
                found = self._analyze_file(ctx, report)
            except Exception as exc:
                self._active.clear()
                self._depth = 0
                file_reports.append(self._skipped(
                    rel, "could not be analysed (%s): this file was NOT analysed" % type(exc).__name__))
                problems += 1
                continue
            for entry, items in found:
                libs = set()
                for it in items:
                    if it["kind"] == "cost":
                        reached.add((it["file"], it["pos"]))
                    elif "lib" in it["tags"]:
                        libs.add(it["tags"]["lib"])
                entry_libs.append((entry, libs))
            if report["entry_points"]:
                analysed.append((ctx, report))
            else:
                report["notes"].append("@NScriptType %s is declared but no returned entry point function "
                                       "was found: this file was NOT analysed" % ctx.script_type)
                problems += 1
            file_reports.append(report)
        unreached_total = 0
        # Priced calls in a script file that no entry point leads to.
        for ctx, report in analysed:
            missed = self._unreached(ctx, reached)
            if missed:
                report["unreached_calls"] = missed
                unreached_total += len(missed)
                for entry in report["entry_points"]:
                    self._downgrade(entry, "%d governed call(s) in this file not reached from any entry "
                                           "point, units not counted" % len(missed))
        # The same check for library modules, measured from the functions they return.
        used_libs = sorted(self.reached_libs)
        for rel in used_libs:
            lib = self._by_rel.get(rel)
            if lib is None:
                continue
            lib_reached = set(reached)
            try:
                for func in lib.exports.values():
                    sub = self.flatten(lib, func)
                    if sub is None or sub is _DEEP:
                        continue
                    lib_reached.update((it["file"], it["pos"]) for it in sub if it["kind"] == "cost")
            except Exception:
                self._active.clear()
                self._depth = 0
            missed = self._unreached(lib, lib_reached)
            if not missed:
                continue
            unreached_total += len(missed)
            lines = ", ".join("%d" % c["line"] for c in missed[:8]) + (", ..." if len(missed) > 8 else "")
            if rel in libraries:
                libraries[rel]["unreached_calls"] = missed
                libraries[rel]["notes"].append(
                    "%d governed call(s) cannot be reached from the functions this module returns "
                    "(line %s): units not counted" % (len(missed), lines))
            for entry, libs in entry_libs:
                if rel in libs:
                    self._downgrade(entry, "%d governed call(s) in %s cannot be reached from the functions "
                                           "it returns (line %s), units not counted" % (len(missed), rel, lines))
        self.reached_libs = set(used_libs)
        for rel, report in libraries.items():
            if rel in self.reached_libs:
                report["notes"].append("library module: its functions are counted where an entry point "
                                       "calls them")
            else:
                report["notes"].append("library module with no @NScriptType: not called from a scanned "
                                       "entry point, so not budgeted")
        totals = {"PASS": 0, "WARN": 0, "FAIL": 0}
        for report in file_reports:
            for entry in report["entry_points"]:
                totals[entry["verdict"]] += 1
        entry_count = sum(totals.values())
        if totals["FAIL"]:
            verdict, code = "FAIL", EXIT_FAIL
        elif totals["WARN"] or problems:
            verdict, code = "WARN", EXIT_WARN
        else:
            verdict, code = "PASS", EXIT_PASS
        all_findings = []
        for report in file_reports:
            all_findings.extend(report["findings"])
        return {
            "tool": "governance_guard",
            "version": VERSION,
            "notice": NOTICE,
            "assume_rows": self.rows,
            "assume_rows_is_default": self.rows_is_default,
            "costs_checked": self.costs.get("table_checked"),
            "limits_checked": self.limits.get("table_checked"),
            "result_caps": {k: v["rows"] for k, v in self.limits["result_caps"].items()},
            "summary": {
                "files_scanned": len(self.files),
                "entry_points": entry_count,
                "pass": totals["PASS"], "warn": totals["WARN"], "fail": totals["FAIL"],
                "files_not_analysed": problems,
                "unreached_calls": unreached_total,
                "findings": len(all_findings),
                "verdict": verdict,
                "exit_code": code,
            },
            "files": file_reports,
        }


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------

def fmt(n):
    return "{:,}".format(n)


def units(n):
    return "%s unit%s" % (fmt(n), "" if n == 1 else "s")


def _cell(text):
    return str(text).replace("|", "/").replace("\n", " ")


COUNTED = {"fixed": "fixed", "per_iteration": "per iteration", "nested": "nested", "per_page": "per page"}
UNREACHED_INTRO = ("The tool found these calls but no entry point leads to them through calls it can "
                   "follow, so their units are in none of the totals above. Usual causes: a class "
                   "method, a function picked from an object at run time, a callback passed by name, "
                   "code at module level, or a helper nothing calls. Read the code and add the units "
                   "by hand.")


def render_markdown(result):
    rows = result["assume_rows"]
    s = result["summary"]
    out = []
    out.append("# SuiteScript governance report: static estimate, verify in your account")
    out.append("")
    out.append("The numbers below come from reading the source, not from running it. Unit costs were "
               "checked on %s and limits on %s against the NetSuite help topics named in costs.json and "
               "limits.json. Nothing here was measured in NetSuite, and a cost or limit may have changed "
               "since those dates."
               % (result["costs_checked"], result["limits_checked"]))
    out.append("")
    out.append("- Result: **%s** (exit code %d)" % (s["verdict"], s["exit_code"]))
    out.append("- Entry points: %d (%d PASS, %d WARN, %d FAIL) in %d file(s)"
               % (s["entry_points"], s["pass"], s["warn"], s["fail"], s["files_scanned"]))
    if result["assume_rows_is_default"]:
        out.append("- Assumed rows per loop: %s. This is the default because --assume-rows was not given. "
                   "Rerun with the largest line or result count the script meets in production." % fmt(rows))
    else:
        out.append("- Assumed rows per loop: %s (--assume-rows)" % fmt(rows))
    if s["files_not_analysed"]:
        out.append("- Files that could not be analysed: %d (see the file notes)" % s["files_not_analysed"])
    out.append("")
    out.append("## Summary")
    out.append("")
    entries = [(f, e) for f in result["files"] for e in f["entry_points"]]
    if entries:
        out.append("| File | Script type | Entry point | Limit | Fixed | Per iteration | Max safe iterations "
                   "| Units at %s rows | Verdict |" % fmt(rows))
        out.append("|---|---|---|---:|---:|---:|---:|---:|---|")
        for f, e in entries:
            per = fmt(e["per_iteration_units"])
            if e["nested_units"]:
                per += " + %s nested" % fmt(e["nested_units"])
            for pc in e["page_costs"]:
                per += " + %s per page of %s" % (fmt(pc["units"]), fmt(pc["page_size"]))
            out.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                _cell(f["file"]), _cell(f["script_type"]), _cell(e["name"]),
                fmt(e["limit"]) if e["limit"] is not None else "unknown",
                fmt(e["fixed_units"]), per,
                _safe_text(e), fmt(e["projected_units"]), e["verdict"]))
    else:
        out.append("No entry points were found.")
    out.append("")
    others = [f for f in result["files"] if not f["entry_points"] and f.get("notes")]
    for f in result["files"]:
        if not f["entry_points"]:
            continue
        out.append("## %s" % f["file"])
        out.append("")
        if f["role"] == "entry":
            out.append("Script type: %s. API version: %s." % (f.get("script_type") or "none",
                                                               f.get("api_version") or "not declared"))
            out.append("")
        for note in f.get("notes", []):
            out.append("- Note: %s" % note)
        if f.get("notes"):
            out.append("")
        for e in f["entry_points"]:
            out.extend(_render_entry(f, e))
        if f["findings"]:
            out.append("### Findings")
            out.append("")
            for fd in f["findings"]:
                where = "line %d" % fd["line"] if fd["file"] == f["file"] else "%s line %d" % (fd["file"], fd["line"])
                out.append("- **%s** at %s, reached from %s: %s. %s Fix pattern: %s."
                           % (fd["code"], where, ", ".join(fd["entry_points"]), fd["title"],
                              fd["message"], fd["fix_pattern"]))
            out.append("")
        if f.get("unreached_calls"):
            out.append("### Governed calls not reached from an entry point")
            out.append("")
            out.append(UNREACHED_INTRO)
            out.append("")
            for c in f["unreached_calls"]:
                where = "in %s" % c["function"] if c["function"] else "at module level"
                out.append("- line %d: %s, %s, %s" % (c["line"], _cell(c["call"]), units(c["units"]), where))
            out.append("")
    if others:
        out.append("## Files without a budget")
        out.append("")
        for f in others:
            for note in f["notes"]:
                out.append("- `%s`: %s" % (f["file"], note))
        out.append("")
    out.append("## How to read this")
    out.append("")
    out.append("- Fixed units are spent once per run. Per iteration units are spent once per loop pass. "
               "Max safe iterations is floor((limit - fixed) / per iteration).")
    out.append("- Per page units are spent once for each page of a search that is read page by page: "
               "pages = rows / page size, rounded up. Max safe iterations then is the largest row "
               "count whose total stays within the limit.")
    out.append("- Every loop is assumed to run the same number of times (%s). A branch inside a loop is "
               "counted as if it always runs." % fmt(rows))
    out.append("- ASSUMED rows were priced on the assumption named in the Detail column, the highest "
               "rate where rates differ, because a record type, task type, receiver or page size could "
               "not be read from the code. UNRESOLVED rows are calls into a module that was not "
               "followed, and NOT IN TABLE rows are calls into an N/ module that costs.json does not "
               "list: their units are missing from the totals.")
    out.append("- Nested rows are counted once per outer pass. Their real cost grows with the product of "
               "both loop counts, so an entry point with nested rows is never reported as PASS.")
    out.append("- Governed calls listed as not reached from an entry point are in no total. An entry "
               "point in a file with such calls is never reported as PASS.")
    out.append("- Confirm in a sandbox by logging remaining usage at entry and exit and comparing with "
               "this estimate.")
    out.append("")
    return "\n".join(out)


def _safe_text(e):
    if e["limit"] is None:
        return "unknown"
    if e["max_safe_iterations"] is None:
        return "no loop cost"
    text = fmt(e["max_safe_iterations"])
    if e["nested_units"]:
        text += " at most"
    return text


def _render_entry(f, e):
    out = []
    rows = e["assumed_rows"]
    out.append("### %s: %s" % (e["name"], e["verdict"]))
    out.append("")
    if e["limit"] is not None:
        scope = ", for each invocation" if e.get("limit_per") == "invocation" else ""
        out.append("- Limit: %s units (%s%s)" % (fmt(e["limit"]), e["limit_label"], scope))
    else:
        out.append("- Limit: unknown for this script type")
    line = "- Fixed: %s. Per iteration: %s." % (units(e["fixed_units"]), units(e["per_iteration_units"]))
    if e["nested_units"]:
        line += " Nested: %s per inner pass." % units(e["nested_units"])
    for pc in e["page_costs"]:
        line += " Per page of %s rows: %s." % (fmt(pc["page_size"]), units(pc["units"]))
    out.append(line)
    loop_units = e["per_iteration_units"] + e["nested_units"]
    if e["limit"] is not None:
        if e["max_safe_iterations"] is None:
            out.append("- Max safe iterations: not limited by loop cost (no governed call inside a loop)")
        else:
            extra = " at most, because nested loops cost more than this model counts" if e["nested_units"] else ""
            out.append("- Max safe iterations: %s%s" % (fmt(e["max_safe_iterations"]), extra))
    percent = ""
    if e["limit"]:
        percent = " (%d percent of the limit)" % (e["projected_units"] * 100 // e["limit"])
    if loop_units or e["page_costs"]:
        terms = [fmt(e["fixed_units"])]
        if loop_units:
            terms.append("%s x %s" % (fmt(loop_units), fmt(rows)))
        for pc in e["page_costs"]:
            terms.append("%s x %s page%s" % (fmt(pc["units"]), fmt(pc["pages"]), "" if pc["pages"] == 1 else "s"))
        out.append("- At %s rows: %s = %s%s"
                   % (fmt(rows), " + ".join(terms), units(e["projected_units"]), percent))
    else:
        out.append("- Each run: %s%s" % (units(e["projected_units"]), percent))
    if e["usage_guarded_loops"]:
        where = ", ".join("line %d" % g["line"] if g["file"] == f["file"] else "%s line %d" % (g["file"], g["line"])
                          for g in e["usage_guarded_loops"])
        out.append("- Usage guard: the loop at %s reads getRemainingUsage, so a run that gets close to the "
                   "limit can stop early. The figures still show what every row costs in one run." % where)
    if e["reasons"]:
        out.append("- Why %s: %s" % (e["verdict"], "; ".join(e["reasons"])))
    out.append("")
    if e["contributors"]:
        out.append("| Line | Call | Units | Counted as | Detail |")
        out.append("|---:|---|---:|---|---|")
        for c in e["contributors"]:
            where = str(c["line"]) if c["file"] == f["file"] else "%s:%d" % (c["file"], c["line"])
            detail = c["detail"]
            if c["via"]:
                detail = (detail + "; " if detail else "") + "via " + " > ".join(c["via"])
            counted = COUNTED[c["counted_as"]]
            if c["counted_as"] == "nested":
                counted += " (depth %d)" % c["loop_depth"]
            elif c["counted_as"] == "per_page":
                counted += " of %s" % fmt(c["page_size"])
            in_loop = c["counted_as"] != "fixed"
            if "unresolved" in c["flags"]:
                counted = "UNRESOLVED, not counted" + (" (inside a loop)" if in_loop else "")
            elif "unpriced" in c["flags"]:
                counted = "NOT IN TABLE, not counted" + (" (inside a loop)" if in_loop else "")
            out.append("| %s | %s | %s | %s | %s |" % (where, _cell(c["call"]), fmt(c["units"]), counted,
                                                      _cell(detail)))
    else:
        out.append("No governed calls found in this entry point.")
    out.append("")
    return out


def render_console(result, written):
    lines = [NOTICE]
    rows = result["assume_rows"]
    for f in result["files"]:
        for e in f["entry_points"]:
            lines.append("%s %s: %s fixed=%d per_iteration=%d nested=%d per_page=%d limit=%s max_safe=%s "
                         "units_at_%d_rows=%d"
                         % (f["file"], e["name"], e["verdict"], e["fixed_units"], e["per_iteration_units"],
                            e["nested_units"], e["per_page_units"],
                            e["limit"] if e["limit"] is not None else "unknown",
                            e["max_safe_iterations"] if e["max_safe_iterations"] is not None else "n/a",
                            rows, e["projected_units"]))
        for fd in f["findings"]:
            lines.append("%s %s line %d: %s" % (fd["code"], fd["file"], fd["line"], fd["title"]))
        for c in f.get("unreached_calls", []):
            lines.append("NOT REACHED %s line %d: %s (%s), in no total"
                         % (f["file"], c["line"], c["call"], units(c["units"])))
    for path in written:
        lines.append("wrote %s" % path)
    s = result["summary"]
    lines.append("result: %s (exit code %d)" % (s["verdict"], s["exit_code"]))
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Command line
# ---------------------------------------------------------------------------

class _Parser(argparse.ArgumentParser):
    def error(self, message):
        sys.stderr.write("error: %s\n" % message)
        sys.exit(EXIT_INPUT)


def build_parser():
    here = Path(__file__).resolve().parent
    p = _Parser(
        prog="governance_guard.py",
        description="Static estimate of NetSuite governance units per SuiteScript 2.x entry point. "
                    "Reads source files only: no network, no NetSuite connection.",
        epilog="Exit codes: 0 every entry point PASS, 1 at least one WARN, 2 at least one FAIL, "
               "3 input error. Without --out the report is printed and nothing is written.",
    )
    p.add_argument("path", metavar="PATH", help="a SuiteScript .js file or a folder to scan")
    p.add_argument("--assume-rows", type=int, default=None, metavar="N",
                   help="worst-case loop count: the largest line or result count the script meets "
                        "(default %d)" % DEFAULT_ROWS)
    p.add_argument("--costs", default=str(here / "costs.json"), metavar="FILE",
                   help="unit cost table (default: costs.json beside this script)")
    p.add_argument("--limits", default=str(here / "limits.json"), metavar="FILE",
                   help="script type limit table (default: limits.json beside this script)")
    p.add_argument("--out", default=None, metavar="DIR",
                   help="folder to write governance.json and GOVERNANCE.md into (created if missing)")
    p.add_argument("--format", choices=("md", "json", "both"), default="both",
                   help="which report to produce (default both; without --out, both prints Markdown)")
    p.add_argument("--ignore-module", action="append", default=[], metavar="NAME",
                   help="dependency path, as written in define(), whose calls cost no units "
                        "(for example a date or utility library). Repeatable.")
    p.add_argument("--version", action="version", version="governance_guard " + VERSION)
    return p


def collect_files(target):
    if target.is_file():
        return target.parent, [target]
    files = []
    for p in sorted(target.rglob("*")):
        name = p.name.lower()       # .JS counts too: rglob("*.js") is case sensitive on POSIX
        if not name.endswith(".js") or name.endswith(".min.js"):
            continue
        parts = p.relative_to(target).parts
        if any(part in SKIP_DIRS or part.startswith(".") for part in parts[:-1]):
            continue
        if not p.is_file():
            continue
        files.append(p)
    return target, files


def analyze_path(path, assume_rows=None, costs=None, limits=None, ignore_modules=()):
    """Library entry: analyse PATH and return the result dictionary. Raises InputError."""
    here = Path(__file__).resolve().parent
    if costs is None:
        costs = load_table(here / "costs.json", "costs")
    if limits is None:
        limits = load_table(here / "limits.json", "limits")
    target = Path(path)
    if not target.exists() and "\\" in str(path):
        alt = Path(str(path).replace("\\", "/"))    # a Windows-style path given on a POSIX shell
        if alt.exists():
            target = alt
    if not target.exists():
        raise InputError("path not found: %s" % path)
    if target.is_file() and target.suffix.lower() != ".js":
        raise InputError("not a .js file: %s" % path)
    rows_default = assume_rows is None
    rows = DEFAULT_ROWS if rows_default else assume_rows
    if rows < 1:
        raise InputError("--assume-rows must be 1 or more")
    root, files = collect_files(target)
    if not files:
        raise InputError("no .js files found in %s" % path)
    result = Analyzer(root, files, costs, limits, rows, rows_default, ignore_modules).run()
    if result["summary"]["entry_points"] == 0 and result["summary"]["files_not_analysed"] == 0:
        notes = [n for f in result["files"] for n in f.get("notes", [])]
        hint = (" (" + notes[0] + ")") if notes else ""
        raise InputError("no SuiteScript 2.x entry points found in %s%s" % (path, hint))
    return result


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        costs = load_table(args.costs, "costs")
        limits = load_table(args.limits, "limits")
        result = analyze_path(args.path, args.assume_rows, costs, limits, args.ignore_module)
        written = []
        if args.out:
            out_dir = Path(args.out)
            if out_dir.exists() and not out_dir.is_dir():
                raise InputError("--out is not a folder: %s" % args.out)
            try:
                out_dir.mkdir(parents=True, exist_ok=True)
                # write_bytes keeps LF line endings on every platform. Path.write_text only
                # takes a newline argument from Python 3.10, and this script supports 3.8.
                if args.format in ("json", "both"):
                    target = out_dir / "governance.json"
                    target.write_bytes((json.dumps(result, indent=2) + "\n").encode("utf-8"))
                    written.append(target.as_posix())
                if args.format in ("md", "both"):
                    target = out_dir / "GOVERNANCE.md"
                    target.write_bytes(render_markdown(result).encode("utf-8"))
                    written.append(target.as_posix())
            except OSError as exc:
                raise InputError("cannot write to %s (%s)" % (args.out, exc.strerror or exc))
            text = render_console(result, written)
        elif args.format == "json":
            text = json.dumps(result, indent=2)
        else:
            text = render_markdown(result)
        _emit(text)
        return result["summary"]["exit_code"]
    except InputError as exc:
        sys.stderr.write("error: %s\n" % exc)
        return EXIT_INPUT
    except Exception as exc:    # never show a traceback to the user
        sys.stderr.write("error: unexpected failure (%s: %s)\n" % (type(exc).__name__, exc))
        return EXIT_INPUT


def _emit(text):
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (ValueError, OSError):
        pass
    sys.stdout.write(text + "\n")


if __name__ == "__main__":
    sys.exit(main())
