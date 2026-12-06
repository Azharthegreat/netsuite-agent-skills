#!/usr/bin/env python3
"""Check a CSV file against a small JSON mapping before a NetSuite CSV import.

Offline, Python 3.8+ standard library only. It reads the CSV and the mapping
file you pass and prints a report. It never talks to NetSuite.

Usage:
    python csv_preflight.py data.csv mapping.json [--strict] [--format text|json]
                            [--max-per-code 20]

Exit codes: 0 no errors, 1 errors found (or warnings with --strict), 2 bad input.

Row numbers in the report count records in the file, with the header as row 1.
A quoted cell that spans several physical lines counts as one row.

Mapping file keys (all optional unless noted):
    record_type            free text, shown in the report
    import_type            "add", "update" or "add_or_update" (free text, shown in the report)
    delimiter              column separator, default ","
    encoding               default "utf-8-sig" (strips a byte order mark)
    external_id_column     column that carries the external id (or internal id for updates)
    group_by               column whose repeated value groups rows into one record
                           (transaction line imports). Rows of one record must be consecutive.
    required_columns       columns that must exist in the header
    non_empty_columns      columns that must have a value on every row
    first_row_columns      columns that must have a value on the first row of each record
    body_columns           body fields. Only the first row of a record is read by NetSuite,
                           so a different non-empty value on a later row is reported
    date_columns           {"Column": "%m/%d/%Y"} or {"Column": ["%m/%d/%Y", "%d/%m/%Y"]}
    numeric_columns        {"Column": {"min": 0, "max": 100, "integer": true}}
    boolean_columns        columns that must hold TRUE/FALSE, YES/NO, T/F, Y/N
    multi_select_columns   {"Column": "|"} delimiter used inside the cell
    text_columns           columns that must not hold scientific notation (UPC, long ids)
    decimal_mark           "." (default) or ","
    max_records            default 25000
    max_file_mb            default 50
    max_lines_per_record   default 5000
"""
import argparse
import csv
import json
import os
import re
import sys
from collections import OrderedDict, namedtuple
from datetime import datetime

TRUE_VALUES = {"true", "yes", "t", "y"}
FALSE_VALUES = {"false", "no", "f", "n"}
SCI_RE = re.compile(r"^[+-]?\d+([.,]\d+)?[eE][+-]?\d+$")

Issue = namedtuple("Issue", "severity code row column message")

DEFAULTS = {
    "delimiter": ",",
    "encoding": "utf-8-sig",
    "decimal_mark": ".",
    "max_records": 25000,
    "max_file_mb": 50,
    "max_lines_per_record": 5000,
}

LIST_KEYS = ("required_columns", "non_empty_columns", "first_row_columns",
             "body_columns", "boolean_columns", "text_columns")
DICT_KEYS = ("date_columns", "numeric_columns", "multi_select_columns")


class MappingError(Exception):
    """The mapping file is unreadable or has the wrong shape."""


def load_mapping(path):
    try:
        with open(path, "r", encoding="utf-8-sig") as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        raise MappingError("cannot read mapping file %s: %s" % (path, exc))
    if not isinstance(data, dict):
        raise MappingError("mapping file must hold a JSON object")
    mapping = dict(DEFAULTS)
    mapping.update(data)
    for key in LIST_KEYS:
        value = mapping.get(key, [])
        if not isinstance(value, list):
            raise MappingError("%s must be a list" % key)
        mapping[key] = value
    for key in DICT_KEYS:
        value = mapping.get(key, {})
        if not isinstance(value, dict):
            raise MappingError("%s must be an object" % key)
        mapping[key] = value
    if mapping["decimal_mark"] not in (".", ","):
        raise MappingError("decimal_mark must be '.' or ','")
    return mapping


class Report(object):
    def __init__(self, mapping):
        self.mapping = mapping
        self.issues = []
        self.rows = 0
        self.records = 0
        self.header = []

    def add(self, severity, code, row, column, message):
        self.issues.append(Issue(severity, code, row, column, message))

    @property
    def errors(self):
        return [i for i in self.issues if i.severity == "error"]

    @property
    def warnings(self):
        return [i for i in self.issues if i.severity == "warning"]


def _cell(row, index):
    if index is None or index >= len(row):
        return ""
    return row[index].strip()


def _check_date(value, formats):
    for fmt in formats:
        try:
            datetime.strptime(value, fmt)
            return True
        except ValueError:
            continue
    return False


def _check_number(value, spec, decimal_mark):
    """Return an (code, message) tuple for a bad number, or None when it is fine."""
    if SCI_RE.match(value):
        return ("SCI_NOTATION",
                "%r looks like scientific notation. Excel rounds long numbers this way "
                "and NetSuite imports the rounded value. Format the column as Text." % value)
    pattern = r"^[+-]?\d+(\%s\d+)?$" % decimal_mark
    if not re.match(pattern, value):
        return ("BAD_NUMBER",
                "%r is not a plain number (decimal mark %r, no thousands separator or "
                "currency symbol)." % (value, decimal_mark))
    number = float(value.replace(decimal_mark, "."))
    if spec.get("integer") and number != int(number):
        return ("BAD_INTEGER", "%r must be a whole number." % value)
    if "min" in spec and number < spec["min"]:
        return ("BELOW_MIN", "%r is below the minimum %s." % (value, spec["min"]))
    if "max" in spec and number > spec["max"]:
        return ("ABOVE_MAX", "%r is above the maximum %s." % (value, spec["max"]))
    return None


def preflight(csv_path, mapping):
    report = Report(mapping)
    try:
        size_bytes = os.path.getsize(csv_path)
    except OSError as exc:
        raise MappingError("cannot read CSV file %s: %s" % (csv_path, exc))
    if size_bytes > mapping["max_file_mb"] * 1024 * 1024:
        report.add("error", "FILE_TOO_LARGE", None, None,
                   "File is %.1f MB. Oracle documents a limit of %s MB per import job. "
                   "Split the file." % (size_bytes / 1048576.0, mapping["max_file_mb"]))

    csv.field_size_limit(min(sys.maxsize, 2 ** 31 - 1))
    try:
        with open(csv_path, "r", encoding=mapping["encoding"], newline="") as handle:
            _scan(handle, report)
    except UnicodeDecodeError as exc:
        report.add("error", "ENCODING", None, None,
                   "File is not valid %s: %s. Save it as UTF-8." % (mapping["encoding"], exc))
    return report


def _scan(handle, report):
    mapping = report.mapping
    reader = csv.reader(handle, delimiter=mapping["delimiter"])
    try:
        header = [h.strip() for h in next(reader)]
    except StopIteration:
        report.add("error", "EMPTY_FILE", None, None, "File has no header row.")
        return
    report.header = header

    index = {}
    seen_headers = {}
    empty_header_indexes = []
    for position, name in enumerate(header):
        if not name:
            empty_header_indexes.append(position)
            continue
        if name in seen_headers:
            report.add("warning", "DUPLICATE_HEADER", 1, name,
                       "Header %r appears twice. The Import Assistant ignores the first "
                       "column and imports only the second." % name)
        seen_headers[name] = position
        index[name] = position

    for name in mapping["required_columns"]:
        if name not in index:
            report.add("error", "MISSING_COLUMN", 1, name,
                       "Required column %r is not in the header." % name)

    configured = set()
    for key in ("non_empty_columns", "first_row_columns", "body_columns",
                "boolean_columns", "text_columns"):
        configured.update(mapping[key])
    for key in ("date_columns", "numeric_columns", "multi_select_columns"):
        configured.update(mapping[key].keys())
    for key in ("external_id_column", "group_by"):
        if mapping.get(key):
            configured.add(mapping[key])
    for name in sorted(configured):
        if name not in index and name not in mapping["required_columns"]:
            report.add("warning", "UNMAPPED_COLUMN", 1, name,
                       "Column %r is named in the mapping but not in the file, so its "
                       "checks were skipped." % name)

    ext_col = mapping.get("external_id_column")
    group_col = mapping.get("group_by")
    ext_idx = index.get(ext_col) if ext_col else None
    group_idx = index.get(group_col) if group_col else None
    date_specs = {}
    for name, fmt in mapping["date_columns"].items():
        date_specs[name] = [fmt] if isinstance(fmt, str) else list(fmt)

    seen_external = {}
    groups = OrderedDict()
    previous_group = None
    reported_nonconsecutive = set()
    blank_rows = []
    empty_header_reported = set()

    for row_num, row in enumerate(reader, start=2):
        if not any(cell.strip() for cell in row):
            blank_rows.append(row_num)
            continue
        for blank in blank_rows:
            report.add("warning", "BLANK_ROW", blank, None,
                       "Blank row between data rows.")
        blank_rows = []
        report.rows += 1

        if len(row) > len(header):
            report.add("warning", "RAGGED_ROW", row_num, None,
                       "Row has %d cells but the header has %d. Cells without a header "
                       "are not imported." % (len(row), len(header)))
        for position in empty_header_indexes:
            if position not in empty_header_reported and _cell(row, position):
                empty_header_reported.add(position)
                report.add("warning", "DATA_WITHOUT_HEADER", row_num, "column %d" % (position + 1),
                           "Column %d has data but no header, so it is not imported."
                           % (position + 1))

        for name in mapping["non_empty_columns"]:
            if name in index and not _cell(row, index[name]):
                report.add("error", "EMPTY_VALUE", row_num, name,
                           "%r is empty. It must have a value on every row." % name)

        if ext_idx is not None and not _cell(row, ext_idx):
            report.add("error", "EMPTY_KEY", row_num, ext_col,
                       "%r is empty. Every row needs the unique identifier." % ext_col)

        _check_cells(report, row, row_num, index, date_specs)

        if group_idx is not None:
            key = _cell(row, group_idx)
            if not key:
                continue
            group = groups.get(key)
            if group is None:
                group = {"first_row": row_num, "lines": 0, "body": {}}
                groups[key] = group
                for name in mapping["first_row_columns"]:
                    if name in index and not _cell(row, index[name]):
                        report.add("error", "EMPTY_FIRST_ROW_VALUE", row_num, name,
                                   "%r is empty on the first row of record %r. NetSuite "
                                   "reads body fields from the first row only." % (name, key))
                for name in mapping["body_columns"]:
                    if name in index:
                        group["body"][name] = _cell(row, index[name])
            else:
                if key != previous_group and key not in reported_nonconsecutive:
                    reported_nonconsecutive.add(key)
                    report.add("error", "NON_CONSECUTIVE_GROUP", row_num, group_col,
                               "Rows for %r are not together. The first row was %d. Each "
                               "record's rows must be consecutive." % (key, group["first_row"]))
                for name in mapping["body_columns"]:
                    if name in index:
                        value = _cell(row, index[name])
                        first = group["body"].get(name, "")
                        if value and first and value != first:
                            report.add("warning", "BODY_VALUE_CONFLICT", row_num, name,
                                       "%r is %r here but %r on the first row of record %r. "
                                       "Only the first row is imported." % (name, value, first, key))
            group["lines"] += 1
            previous_group = key
        elif ext_idx is not None:
            value = _cell(row, ext_idx)
            if value:
                if value in seen_external:
                    report.add("error", "DUPLICATE_EXTERNAL_ID", row_num, ext_col,
                               "%r already appears on row %d." % (value, seen_external[value]))
                else:
                    seen_external[value] = row_num

    report.records = len(groups) if group_idx is not None else report.rows
    if report.records > mapping["max_records"]:
        report.add("error", "TOO_MANY_RECORDS", None, None,
                   "%d records. Oracle documents a limit of %s records per import job. "
                   "Split the file." % (report.records, mapping["max_records"]))
    for key, group in groups.items():
        if group["lines"] > mapping["max_lines_per_record"]:
            report.add("error", "TOO_MANY_LINES", group["first_row"], group_col,
                       "Record %r has %d lines. Oracle advises no more than %s lines per "
                       "transaction in a CSV import (10,000 for journal entries)."
                       % (key, group["lines"], mapping["max_lines_per_record"]))


def _check_cells(report, row, row_num, index, date_specs):
    mapping = report.mapping
    for name, formats in date_specs.items():
        if name in index:
            value = _cell(row, index[name])
            if value and not _check_date(value, formats):
                report.add("error", "BAD_DATE", row_num, name,
                           "%r does not match %s. Dates must follow the date format in the "
                           "importing user's preferences." % (value, " or ".join(formats)))
    for name, spec in mapping["numeric_columns"].items():
        if name in index:
            value = _cell(row, index[name])
            if value:
                problem = _check_number(value, spec or {}, mapping["decimal_mark"])
                if problem:
                    report.add("error", problem[0], row_num, name, problem[1])
    for name in mapping["text_columns"]:
        if name in index:
            value = _cell(row, index[name])
            if value and SCI_RE.match(value):
                report.add("error", "SCI_NOTATION", row_num, name,
                           "%r looks like scientific notation. Format the column as Text "
                           "before saving the CSV." % value)
    for name in mapping["boolean_columns"]:
        if name in index:
            value = _cell(row, index[name])
            if value and value.lower() not in TRUE_VALUES | FALSE_VALUES:
                report.add("error", "BAD_BOOLEAN", row_num, name,
                           "%r is not one of TRUE, YES, T, Y, FALSE, NO, F, N." % value)
    for name, delimiter in mapping["multi_select_columns"].items():
        if name in index:
            value = _cell(row, index[name])
            if value and delimiter in value:
                parts = value.split(delimiter)
                spaced = all(
                    (i == 0 or p.startswith(" ")) and (i == len(parts) - 1 or p.endswith(" "))
                    for i, p in enumerate(parts))
                if not spaced:
                    report.add("warning", "MULTISELECT_SPACING", row_num, name,
                               "%r: Oracle says to leave a space on each side of the "
                               "multi-select delimiter %r." % (value, delimiter))


def format_text(report, csv_path, max_per_code):
    mapping = report.mapping
    lines = []
    lines.append("CSV preflight: %s" % os.path.basename(csv_path))
    if mapping.get("record_type"):
        lines.append("Record type: %s   Import type: %s" % (
            mapping.get("record_type"), mapping.get("import_type", "not set")))
    lines.append("Rows read: %d   Records: %d   Columns: %d" % (
        report.rows, report.records, len(report.header)))
    lines.append("Errors: %d   Warnings: %d" % (len(report.errors), len(report.warnings)))
    lines.append("")
    if not report.issues:
        lines.append("No problems found. This does not prove the import will succeed. "
                     "Run a small sandbox import next.")
        return "\n".join(lines)
    for severity in ("error", "warning"):
        subset = [i for i in report.issues if i.severity == severity]
        if not subset:
            continue
        lines.append("%s (%d)" % (severity.upper() + "S", len(subset)))
        per_code = {}
        suppressed = {}
        for issue in subset:
            count = per_code.get(issue.code, 0)
            if count >= max_per_code:
                suppressed[issue.code] = suppressed.get(issue.code, 0) + 1
                continue
            per_code[issue.code] = count + 1
            where = "row %s" % issue.row if issue.row else "file"
            column = " [%s]" % issue.column if issue.column else ""
            lines.append("  %-22s %s%s: %s" % (issue.code, where, column, issue.message))
        for code, extra in sorted(suppressed.items()):
            lines.append("  %-22s ... and %d more" % (code, extra))
        lines.append("")
    return "\n".join(lines).rstrip()


def format_json(report):
    return json.dumps({
        "rows": report.rows,
        "records": report.records,
        "errors": len(report.errors),
        "warnings": len(report.warnings),
        "issues": [i._asdict() for i in report.issues],
    }, indent=2)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check a CSV against a JSON mapping "
                                     "before a NetSuite CSV import.")
    parser.add_argument("csv_file")
    parser.add_argument("mapping_file")
    parser.add_argument("--strict", action="store_true",
                        help="treat warnings as errors for the exit code")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--max-per-code", type=int, default=20,
                        help="show at most this many issues per code in text output")
    args = parser.parse_args(argv)
    try:
        mapping = load_mapping(args.mapping_file)
        report = preflight(args.csv_file, mapping)
    except MappingError as exc:
        sys.stderr.write("error: %s\n" % exc)
        return 2
    if args.format == "json":
        print(format_json(report))
    else:
        print(format_text(report, args.csv_file, args.max_per_code))
    if report.errors or (args.strict and report.warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
