#!/usr/bin/env python3
"""Triage an exported NetSuite Script Execution Log CSV and print a Markdown report.

Offline, Python 3.8+ standard library only. Reads the CSV files you pass.

Usage:
    python log_triage.py export.csv [more.csv ...] [--top 10] [--output report.md]
                         [--show-columns] [--error-levels error,emergency]
                         [--delimiter ,] [--encoding utf-8-sig]
                         [--col-type NAME] [--col-date NAME] [--col-time NAME]
                         [--col-script NAME] [--col-deployment NAME]
                         [--col-title NAME] [--col-details NAME]

Column assumptions: Oracle's help does not list the columns of the Script Execution
Logs export, so this script looks for common header names (case-insensitive) and lets
you override each one with a --col-* flag. Run --show-columns first to see what it found.

Exit codes: 0 report written, 2 bad input (file unreadable, no usable text column).
"""
import argparse
import csv
import io
import json
import re
import sys
from collections import Counter, OrderedDict, defaultdict
from datetime import datetime

# code -> (source, meaning, usual fix). source is "oracle" when an Oracle help page
# states it, otherwise "community" (forum or third-party write-ups, verify in your account).
CATALOG = OrderedDict([
    ("SSS_USAGE_LIMIT_EXCEEDED", (
        "oracle",
        "The script used more governance units than its script type allows "
        "(for example 1,000 for user event, 10,000 for scheduled, 5,000 for RESTlet), "
        "or a map/reduce function invocation hit its hard limit.",
        "Take record.load and search.create out of loops. Use search.lookupFields or "
        "record.submitFields instead of load and save. Check "
        "runtime.getCurrentScript().getRemainingUsage(). Move bulk work to Map/Reduce.")),
    ("SSS_TIME_LIMIT_EXCEEDED", (
        "oracle",
        "The execution ran longer than the per-type cap (300 seconds for user event, "
        "RESTlet and Suitelet; 3,600 for scheduled; map 300, reduce 900).",
        "Find the slow call (search, record load, HTTP). Split the work into smaller "
        "batches or move it to Map/Reduce. Low usage units do not prevent this error.")),
    ("SSS_INSTRUCTION_COUNT_EXCEEDED", (
        "oracle",
        "SuiteScript 1.0, 2.0 and 2.x scripts executed too many low-level instructions.",
        "Check every loop has an exit that can be reached. Reduce nested loops.")),
    ("SSS_STATEMENT_COUNT_EXCEEDED", (
        "oracle",
        "A SuiteScript 2.1 script executed too many JavaScript statements.",
        "Check every loop has an exit that can be reached. Reduce nested loops.")),
    ("PERSISTED_DATA_LIMIT_FOR_MAPREDUCE_SCRIPT_EXCEEDED", (
        "oracle",
        "A Map/Reduce script holds more than 200 MB of persisted key/value data.",
        "Write less data per key, shorten values, or split the job into several deployments.")),
    ("KEY_LENGTH_IS_OVER_3000_BYTES", (
        "oracle",
        "A Map/Reduce context.write used a key longer than 3,000 characters.",
        "Use a short key and pass the data in the value.")),
    ("VALUE_LENGTH_IS_OVER_10_MB", (
        "oracle",
        "A Map/Reduce context.write used a value larger than 10 MB.",
        "Write smaller values, or write ids and reload the data in the next stage.")),
    ("SSS_INVALID_SRCH_SETTING", (
        "oracle",
        "A search was created with an unknown search parameter name.",
        "Check the option names passed to search.create or runPaged.")),
    ("SSS_INVALID_SRCH_SETTING_VALUE", (
        "oracle",
        "A search was created with an unsupported value for a search parameter.",
        "Check the option values passed to search.create or runPaged.")),
    ("SSS_REQUEST_LIMIT_EXCEEDED", (
        "community",
        "Account-level concurrency is full, so a request was refused. Often seen on "
        "RESTlets and web services when several integrations run at once.",
        "Stagger or throttle callers, lower per-integration concurrency, and shorten "
        "long calls. Ask whether more SuiteCloud Plus licenses are needed.")),
    ("UNEXPECTED_ERROR", (
        "community",
        "Catch-all platform error with little detail. Commonly reported for invalid "
        "SuiteQL syntax and for failures outside the script's own try/catch.",
        "Wrap the entry point in try/catch and log the error object. Reproduce with "
        "the same data in sandbox. If it persists, open a support case with the "
        "error id shown in the details.")),
    ("RCRD_HAS_BEEN_CHANGED", (
        "community",
        "The record changed between load and save, usually because two scripts or "
        "users updated it at the same time. Not defined in Oracle's help.",
        "Reload and retry, or use record.submitFields which does not need a full load. "
        "Look for another script or workflow on the same record.")),
    ("INVALID_KEY_OR_REF", (
        "community",
        "A reference field holds an id or key that is invalid for the record, "
        "for example an item from another subsidiary.",
        "Check the internal id exists, is active, and is allowed on that record "
        "(subsidiary, currency, form).")),
    ("INVALID_FLD_VALUE", (
        "community",
        "A field received a value of the wrong type or a value not in its list.",
        "Pass booleans to checkboxes, Date objects to date fields, and valid list ids.")),
    ("INVALID_SEARCH_FILTER_EXPR", (
        "community",
        "A search filter has an invalid field id, operator or value.",
        "Confirm the field exists on the searched record type and any join is valid.")),
    ("SSS_MISSING_REQD_ARGUMENT", (
        "community",
        "A required argument was null, undefined or empty.",
        "Validate inputs before the call and pass every required option.")),
    ("SSS_INVALID_API_USAGE", (
        "community",
        "An API was used in a way it does not allow, for example getText on a field "
        "in Standard mode right after setValue.",
        "Use getValue on fields the script has just set.")),
    ("YOU_DO_NOT_HAVE_PERMISSIONS", (
        "community",
        "The role running the script lacks access to the record, field or feature.",
        "Change the deployment's run-as role or grant the role the needed permission.")),
    ("INSUFFICIENT_PERMISSION", (
        "community",
        "Permission violation for the running role.",
        "Read the permission named in the message and grant it to the role, or run "
        "the deployment as a role that has it.")),
    ("FEATURE_DISABLED", (
        "community",
        "The script uses a module or feature that is not enabled in the account.",
        "Enable the feature, or remove the dependency.")),
    ("SS_EXCESSIVE_MEMORY_FOOTPRINT", (
        "community",
        "The script held too much data in memory.",
        "Process smaller batches and release large arrays.")),
    ("TypeError", (
        "javascript",
        "A JavaScript TypeError, usually reading a property of null or undefined.",
        "Guard the value before use. The stack in the details shows the line.")),
    ("ReferenceError", (
        "javascript",
        "A JavaScript ReferenceError: a variable or module is not defined.",
        "Check the define() dependency list and variable names.")),
    ("SyntaxError", (
        "javascript",
        "A JavaScript SyntaxError, often from parsing JSON that is not JSON.",
        "Log the raw text and check it before JSON.parse.")),
    ("RangeError", (
        "javascript",
        "A JavaScript RangeError, for example an invalid array length.",
        "Check array sizes and numeric arguments.")),
])

# Codes surfaced in their own section because they point at script design problems.
FLAGGED = (
    "SSS_USAGE_LIMIT_EXCEEDED",
    "SSS_TIME_LIMIT_EXCEEDED",
    "SSS_INSTRUCTION_COUNT_EXCEEDED",
    "SSS_STATEMENT_COUNT_EXCEEDED",
    "SSS_REQUEST_LIMIT_EXCEEDED",
    "UNEXPECTED_ERROR",
    "PERSISTED_DATA_LIMIT_FOR_MAPREDUCE_SCRIPT_EXCEEDED",
    "KEY_LENGTH_IS_OVER_3000_BYTES",
    "VALUE_LENGTH_IS_OVER_10_MB",
)

COLUMN_ALIASES = {
    "type": ["type", "log level", "level", "log type", "severity"],
    "date": ["date", "date created", "created", "timestamp", "datetime"],
    "time": ["time", "time created"],
    "script": ["script", "script name", "script id", "script title"],
    "deployment": ["deployment", "deployment id", "script deployment", "deployment name"],
    "title": ["title", "subject"],
    "details": ["details", "detail", "message", "description"],
}

DATE_FORMATS = (
    "%m/%d/%Y %I:%M %p", "%m/%d/%Y %I:%M:%S %p", "%m/%d/%Y %H:%M:%S", "%m/%d/%Y %H:%M",
    "%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S",
    "%Y-%m-%d %H:%M", "%m/%d/%Y", "%d/%m/%Y", "%Y-%m-%d",
)

JS_ERROR_RE = re.compile(r"\b(TypeError|ReferenceError|SyntaxError|RangeError)\b")
SSS_RE = re.compile(r"\b(SSS_[A-Z0-9_]+)\b")
JSON_NAME_RE = re.compile(r'"name"\s*:\s*"([A-Za-z0-9_.]+)"')
JSON_MESSAGE_RE = re.compile(r'"message"\s*:\s*"((?:[^"\\]|\\.)*)"')
GENERIC_CODE_RE = re.compile(r"\b([A-Z][A-Z0-9]*(?:_[A-Z0-9]+){1,})\b")
HEX_RE = re.compile(r"\b[0-9a-fA-F]{8,}\b")
NUM_RE = re.compile(r"\d+")
ERRORISH_RE = re.compile(r"\b(error|exception)\b", re.IGNORECASE)


class InputError(Exception):
    """The input cannot be used."""


def find_columns(header, overrides):
    """Return {role: actual header name or None}."""
    lowered = {h.strip().lower(): h for h in header}
    found = {}
    for role, aliases in COLUMN_ALIASES.items():
        override = overrides.get(role)
        if override:
            if override not in header:
                raise InputError("--col-%s %r is not in the header. Header is: %s"
                                 % (role, override, ", ".join(header)))
            found[role] = override
            continue
        found[role] = next((lowered[a] for a in aliases if a in lowered), None)
    return found


def detect_code(title, details):
    """Return the best error code or name found in the row, or None."""
    text = "%s\n%s" % (title or "", details or "")
    match = JSON_NAME_RE.search(text)
    if match:
        name = match.group(1)
        if name in CATALOG or GENERIC_CODE_RE.fullmatch(name) or JS_ERROR_RE.fullmatch(name):
            return name
    for code in CATALOG:
        if code in text:
            return code
    match = SSS_RE.search(text)
    if match:
        return match.group(1)
    match = JS_ERROR_RE.search(text)
    if match:
        return match.group(1)
    head = ("%s %s" % (title or "", details or ""))[:160]
    match = GENERIC_CODE_RE.search(head)
    if match and len(match.group(1)) >= 8:
        return match.group(1)
    return None


def message_text(title, details):
    """Pull the human message out of JSON-style details, else use the first line."""
    details = (details or "").strip()
    if details.startswith("{"):
        try:
            obj = json.loads(details)
            if isinstance(obj, dict) and obj.get("message"):
                return str(obj["message"])
        except ValueError:
            match = JSON_MESSAGE_RE.search(details)
            if match:
                return match.group(1)
    first_line = details.splitlines()[0] if details else ""
    return first_line or (title or "")


def signature(title, details, code):
    text = message_text(title, details)
    text = HEX_RE.sub("<hex>", text)
    text = NUM_RE.sub("<n>", text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > 140:
        text = text[:137] + "..."
    return text or "(empty message)"


def parse_when(date_text, time_text):
    candidates = []
    if date_text and time_text:
        candidates.append("%s %s" % (date_text.strip(), time_text.strip()))
    if date_text:
        candidates.append(date_text.strip())
    for text in candidates:
        for fmt in DATE_FORMATS:
            try:
                return datetime.strptime(text, fmt)
            except ValueError:
                continue
    return None


def md_cell(text, limit=None):
    text = re.sub(r"\s+", " ", str(text)).replace("|", "\\|").strip()
    if limit and len(text) > limit:
        text = text[:limit - 3] + "..."
    return text


class Triage(object):
    def __init__(self, error_levels):
        self.error_levels = error_levels
        self.rows = 0
        self.level_counts = Counter()
        self.error_rows = 0
        self.by_code = Counter()
        self.by_signature = {}
        self.by_script = {}
        self.code_scripts = defaultdict(Counter)
        self.times = []
        self.unparsed_dates = 0
        self.files = []

    def add_row(self, level, script, deployment, title, details, when_parsed, has_date):
        self.rows += 1
        if level is not None:
            self.level_counts[level or "(blank)"] += 1
        code = detect_code(title, details)
        if level is not None:
            is_error = level.strip().lower() in self.error_levels
        else:
            is_error = code is not None or bool(ERRORISH_RE.search("%s %s" % (title, details)))
        if not is_error:
            return
        self.error_rows += 1
        code_key = code or "UNCLASSIFIED"
        self.by_code[code_key] += 1
        script_key = (script or "(unknown script)", deployment or "")
        self.code_scripts[code_key][script_key] += 1
        sig = signature(title, details, code)
        entry = self.by_signature.setdefault((code_key, sig), {"count": 0, "scripts": set(),
                                                               "example": details or title})
        entry["count"] += 1
        entry["scripts"].add(script_key)
        info = self.by_script.setdefault(script_key, {"count": 0, "codes": Counter(), "sigs": set()})
        info["count"] += 1
        info["codes"][code_key] += 1
        info["sigs"].add(sig)
        if when_parsed:
            self.times.append(when_parsed)
        elif has_date:
            self.unparsed_dates += 1


def read_file(path, triage, overrides, delimiter, encoding):
    csv.field_size_limit(min(sys.maxsize, 2 ** 31 - 1))
    try:
        handle = open(path, "r", encoding=encoding, newline="")
    except OSError as exc:
        raise InputError("cannot read %s: %s" % (path, exc))
    with handle:
        reader = csv.reader(handle, delimiter=delimiter)
        try:
            header = [h.strip() for h in next(reader)]
        except StopIteration:
            raise InputError("%s is empty" % path)
        except UnicodeDecodeError as exc:
            raise InputError("%s is not valid %s: %s" % (path, encoding, exc))
        cols = find_columns(header, overrides)
        if not cols["details"] and not cols["title"]:
            raise InputError("no Details or Title column found in %s. Header is: %s. "
                             "Pass --col-details NAME." % (path, ", ".join(header)))
        position = {h: i for i, h in enumerate(header)}

        def get(row, role):
            name = cols[role]
            if name is None:
                return None
            i = position[name]
            return row[i] if i < len(row) else ""

        triage.files.append(path)
        try:
            for row in reader:
                if not any(c.strip() for c in row):
                    continue
                date_text = get(row, "date")
                when = parse_when(date_text, get(row, "time")) if date_text else None
                triage.add_row(
                    get(row, "type"), get(row, "script"), get(row, "deployment"),
                    get(row, "title"), get(row, "details"), when, bool(date_text))
        except UnicodeDecodeError as exc:
            raise InputError("%s is not valid %s: %s" % (path, encoding, exc))
    return cols


def source_label(source):
    return {"oracle": "Oracle help", "community": "community or third-party, verify",
            "javascript": "JavaScript"}.get(source, source)


def render(triage, top):
    out = []
    out.append("# Script log triage")
    out.append("")
    out.append("Files: %s" % ", ".join(md_cell(f) for f in triage.files))
    out.append("Rows read: %d. Error rows: %d." % (triage.rows, triage.error_rows))
    if triage.level_counts:
        out.append("Rows by level: " + ", ".join(
            "%s %d" % (k, v) for k, v in sorted(triage.level_counts.items())) + ".")
    if triage.times:
        out.append("Error time range: %s to %s." % (
            min(triage.times).strftime("%Y-%m-%d %H:%M"), max(triage.times).strftime("%Y-%m-%d %H:%M")))
    elif triage.error_rows:
        out.append("Error time range: not parsed (date format not recognised or no date column).")
    if triage.unparsed_dates:
        out.append("Note: %d error rows had a date value that was not recognised." % triage.unparsed_dates)
    out.append("")

    if not triage.error_rows:
        out.append("No error rows found. Check --error-levels, or whether the export "
                   "was filtered to Debug or Audit only.")
        return "\n".join(out) + "\n"

    flagged = [c for c in FLAGGED if triage.by_code.get(c)]
    out.append("## Limits and platform errors")
    out.append("")
    if flagged:
        out.append("| Code | Count | Scripts hit | What it means | Usual fix | Source |")
        out.append("|---|---:|---|---|---|---|")
        for code in flagged:
            source, meaning, fix = CATALOG[code]
            scripts = ", ".join(md_cell("%s%s" % (s, "/" + d if d else ""))
                                for (s, d), _ in triage.code_scripts[code].most_common(3))
            more = len(triage.code_scripts[code]) - 3
            if more > 0:
                scripts += " (+%d more)" % more
            out.append("| %s | %d | %s | %s | %s | %s |" % (
                code, triage.by_code[code], scripts, md_cell(meaning), md_cell(fix),
                source_label(source)))
    else:
        out.append("None of the governance, time or platform codes appear in these errors.")
    out.append("")

    out.append("## Errors by type")
    out.append("")
    out.append("| Type | Count | Share |")
    out.append("|---|---:|---:|")
    for code, count in triage.by_code.most_common():
        out.append("| %s | %d | %.0f%% |" % (code, count, 100.0 * count / triage.error_rows))
    out.append("")

    out.append("## Top message signatures")
    out.append("")
    out.append("Numbers and long ids are replaced so repeats group together.")
    out.append("")
    out.append("| Count | Type | Signature | Scripts |")
    out.append("|---:|---|---|---:|")
    ranked = sorted(triage.by_signature.items(), key=lambda kv: (-kv[1]["count"], kv[0]))
    for (code, sig), entry in ranked[:top]:
        out.append("| %d | %s | %s | %d |" % (entry["count"], code, md_cell(sig, 120),
                                              len(entry["scripts"])))
    out.append("")

    out.append("## Errors by script and deployment")
    out.append("")
    out.append("| Script | Deployment | Errors | Distinct messages | Main type |")
    out.append("|---|---|---:|---:|---|")
    ranked_scripts = sorted(triage.by_script.items(), key=lambda kv: (-kv[1]["count"], kv[0]))
    for (script, deployment), info in ranked_scripts[:top]:
        out.append("| %s | %s | %d | %d | %s |" % (
            md_cell(script), md_cell(deployment or "-"), info["count"], len(info["sigs"]),
            info["codes"].most_common(1)[0][0]))
    if len(ranked_scripts) > top:
        out.append("")
        out.append("%d more scripts not shown. Use --top to list more." % (len(ranked_scripts) - top))
    out.append("")

    unknown = [c for c in triage.by_code if c != "UNCLASSIFIED" and c not in CATALOG]
    if unknown or triage.by_code.get("UNCLASSIFIED"):
        out.append("## Not in the catalog")
        out.append("")
        if unknown:
            out.append("Codes seen that this script has no entry for: %s. Look them up before "
                       "acting." % ", ".join(sorted(unknown)))
        if triage.by_code.get("UNCLASSIFIED"):
            out.append("Error rows with no recognisable code: %d. They are grouped by "
                       "message signature above." % triage.by_code["UNCLASSIFIED"])
        out.append("")
    return "\n".join(out) + "\n"


def show_columns(path, overrides, delimiter, encoding, stream):
    with open(path, "r", encoding=encoding, newline="") as handle:
        header = [h.strip() for h in next(csv.reader(handle, delimiter=delimiter))]
    cols = find_columns(header, overrides)
    stream.write("Header: %s\n" % ", ".join(header))
    for role in COLUMN_ALIASES:
        stream.write("%-10s -> %s\n" % (role, cols[role] or "(not found)"))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Triage an exported NetSuite script log CSV.")
    parser.add_argument("files", nargs="+")
    parser.add_argument("--top", type=int, default=10)
    parser.add_argument("--output")
    parser.add_argument("--show-columns", action="store_true")
    parser.add_argument("--error-levels", default="error,emergency")
    parser.add_argument("--delimiter", default=",")
    parser.add_argument("--encoding", default="utf-8-sig")
    for role in COLUMN_ALIASES:
        parser.add_argument("--col-%s" % role, dest="col_%s" % role)
    args = parser.parse_args(argv)
    overrides = {role: getattr(args, "col_%s" % role) for role in COLUMN_ALIASES}
    try:
        if args.show_columns:
            for path in args.files:
                show_columns(path, overrides, args.delimiter, args.encoding, sys.stdout)
            return 0
        levels = {x.strip().lower() for x in args.error_levels.split(",") if x.strip()}
        triage = Triage(levels)
        for path in args.files:
            read_file(path, triage, overrides, args.delimiter, args.encoding)
    except (InputError, OSError, StopIteration) as exc:
        sys.stderr.write("error: %s\n" % exc)
        return 2
    report = render(triage, args.top)
    if args.output:
        with io.open(args.output, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(report)
    else:
        sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
