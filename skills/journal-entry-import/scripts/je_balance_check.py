#!/usr/bin/env python3
"""Check a journal entry import CSV before it goes into NetSuite.

Offline, Python 3.8+ standard library only. It reads the CSV you pass and prints
a report. It never talks to NetSuite and never changes the file.

Each journal is the set of rows that share one value in the identifier column
(External ID, Entry No.). The checks:

    unbalanced journals            debits and credits do not match (exact Decimal maths)
    missing accounts               blank Account cell, or a name not in --accounts
    mixed currencies               more than one currency value inside one journal
    total row                      a trailing row with amounts but no account
    too few lines                  fewer than 2 lines (4 with --intercompany)
    amount format                  not a number, more than 2 decimals, more than 10 digits
    header values that drift       subsidiary, date, period, currency ... differ between rows
    line limits                    over 1,000 lines (warning) or 10,000 lines (error)

Usage:
    python je_balance_check.py journals.csv [--id-col "External ID"]
        [--account-col Account] [--debit-col Debit] [--credit-col Credit]
        [--currency-col Currency] [--header-cols "Subsidiary,Date,Posting Period"]
        [--accounts accounts.txt] [--intercompany --line-subsidiary-col "Line Subsidiary"]
        [--delimiter ,] [--decimal-mark .] [--strict] [--format text|json]
        [--max-per-code 20]

Exit codes: 0 no errors, 1 errors found (or warnings with --strict), 2 bad input.

Row numbers count records in the file with the header as row 1.
Column names are matched ignoring case and surrounding spaces. Oracle's own
examples show a dash in an empty debit or credit cell, so a lone "-" counts as empty.

Statistical journals use an Amount column rather than debit and credit columns.
This script does not check them.
"""
import argparse
import csv
import json
import os
import re
import sys
from collections import OrderedDict, namedtuple
from decimal import Decimal, InvalidOperation

Issue = namedtuple("Issue", "severity code journal row message")

MAX_LINES_ERROR = 10000
MAX_LINES_WARN = 1000
MAX_INT_DIGITS = 10
MAX_DECIMALS = 2
DEFAULT_HEADER_COLS = "Subsidiary,Currency,Date,Posting Period,Reversal Date,Exchange Rate"


class InputError(Exception):
    pass


def norm(name):
    return re.sub(r"\s+", " ", (name or "").strip()).lower()


def find_col(headers, wanted):
    """Return the index of the header that matches `wanted`, or None."""
    target = norm(wanted)
    for i, h in enumerate(headers):
        if norm(h) == target:
            return i
    return None


def is_empty(value):
    v = (value or "").strip()
    return v == "" or v == "-"


def parse_amount(text, decimal_mark="."):
    """Return (Decimal or None, problem or None). Empty cells give (None, None)."""
    if is_empty(text):
        return None, None
    raw = text.strip()
    if decimal_mark == ",":
        cleaned = raw.replace(".", "").replace(",", ".")
    else:
        cleaned = raw.replace(",", "")
    try:
        value = Decimal(cleaned)
    except InvalidOperation:
        return None, "not a number"
    if not value.is_finite():
        return None, "not a number"
    return value, None


def load_accounts(path):
    names = set()
    with open(path, "r", encoding="utf-8-sig") as fh:
        for line in fh:
            line = line.rstrip("\r\n")
            if line.strip() and not line.lstrip().startswith("#"):
                names.add(line)
    return names


def account_known(cell, known):
    if cell in known:
        return True
    # Oracle: with Use Account Numbers on, a number-only value such as 11000 is accepted.
    if cell.isdigit():
        prefix = cell + " "
        return any(k.startswith(prefix) for k in known)
    return False


def read_rows(path, delimiter, encoding="utf-8-sig"):
    try:
        fh = open(path, "r", encoding=encoding, newline="")
    except OSError as exc:
        raise InputError("cannot open %s: %s" % (path, exc))
    with fh:
        reader = csv.reader(fh, delimiter=delimiter)
        try:
            headers = next(reader)
        except StopIteration:
            raise InputError("the file is empty")
        rows = [r for r in reader]
    return headers, rows


class Options(object):
    def __init__(self, **kw):
        self.id_col = kw.get("id_col", "External ID")
        self.account_col = kw.get("account_col", "Account")
        self.debit_col = kw.get("debit_col", "Debit")
        self.credit_col = kw.get("credit_col", "Credit")
        self.currency_col = kw.get("currency_col", "Currency")
        self.header_cols = kw.get("header_cols", DEFAULT_HEADER_COLS)
        self.accounts = kw.get("accounts")  # set or None
        self.intercompany = kw.get("intercompany", False)
        self.line_subsidiary_col = kw.get("line_subsidiary_col", "Line Subsidiary")
        self.decimal_mark = kw.get("decimal_mark", ".")
        self.delimiter = kw.get("delimiter", ",")


class Report(object):
    def __init__(self):
        self.issues = []
        self.journals = OrderedDict()  # id -> dict(rows, debit, credit, balanced)
        self.rows_read = 0

    def add(self, severity, code, journal, row, message):
        self.issues.append(Issue(severity, code, journal, row, message))

    def count(self, severity):
        return sum(1 for i in self.issues if i.severity == severity)


def check(headers, rows, opts):
    report = Report()

    if any(h.strip() == "" for h in headers):
        report.add("error", "BLANK_HEADER", None, 1,
                   "Row 1 has an empty column heading. NetSuite rejects the file: "
                   "'No empty or blank headers are allowed in the CSV file'.")

    idx_id = find_col(headers, opts.id_col)
    idx_acc = find_col(headers, opts.account_col)
    idx_dr = find_col(headers, opts.debit_col)
    idx_cr = find_col(headers, opts.credit_col)
    missing = [name for name, idx in (("id", idx_id), ("account", idx_acc),
                                       ("debit", idx_dr), ("credit", idx_cr)) if idx is None]
    if missing:
        raise InputError("column(s) not found in the header: %s. Header is: %s. "
                         "Pass --id-col, --account-col, --debit-col, --credit-col."
                         % (", ".join(missing), " | ".join(headers)))
    idx_cur = find_col(headers, opts.currency_col)
    idx_line_sub = find_col(headers, opts.line_subsidiary_col) if opts.intercompany else None
    if opts.intercompany and idx_line_sub is None:
        raise InputError("--intercompany needs the line subsidiary column %r in the header"
                         % opts.line_subsidiary_col)

    header_idx = []
    for name in [c for c in opts.header_cols.split(",") if c.strip()]:
        i = find_col(headers, name)
        if i is not None and i not in (idx_id, idx_acc, idx_dr, idx_cr):
            header_idx.append((name.strip(), i))

    def cell(row, i):
        return row[i] if i is not None and i < len(row) else ""

    groups = OrderedDict()   # id -> list of (rownum, row)
    order_seen = []          # to detect non-consecutive ids
    no_id_rows = []
    for n, row in enumerate(rows, start=2):
        if not any(c.strip() for c in row):
            continue
        report.rows_read += 1
        jid = cell(row, idx_id).strip()
        acct = cell(row, idx_acc)
        has_amount = not (is_empty(cell(row, idx_dr)) and is_empty(cell(row, idx_cr)))
        if is_empty(acct) and has_amount and not jid:
            report.add("error", "TOTAL_ROW", None, n,
                       "Row has amounts but no account and no id. It looks like a totals row. "
                       "NetSuite reads it as a line and returns 'Please enter the value(s) for Account'. "
                       "Delete it.")
            continue
        if not jid:
            no_id_rows.append((n, row))
            continue
        if jid not in groups:
            groups[jid] = []
        if order_seen and order_seen[-1] != jid and jid in order_seen:
            report.add("warning", "NON_CONSECUTIVE", jid, n,
                       "Rows of this journal are not together. Keep them in one block. "
                       "Oracle's page does not say whether split rows are accepted; verify in your account.")
        if not order_seen or order_seen[-1] != jid:
            order_seen.append(jid)
        groups[jid].append((n, row))

    if no_id_rows:
        if not groups:
            groups["(no id)"] = no_id_rows
            report.add("warning", "NO_ID_COLUMN_VALUES", None, no_id_rows[0][0],
                       "No row carries an id. Oracle says a file with no Entry No. or External ID "
                       "is imported as a single journal. Add an id if the file holds several.")
        else:
            for n, _row in no_id_rows:
                report.add("error", "BLANK_ID", None, n,
                           "Row has no id while other rows do. The identifier must be on every row.")

    for jid, lines in groups.items():
        total_dr = Decimal("0")
        total_cr = Decimal("0")
        currencies = OrderedDict()
        blank_currency_rows = []
        by_line_sub = OrderedDict()
        line_count = len(lines)

        if line_count < 2:
            report.add("error", "TOO_FEW_LINES", jid, lines[0][0],
                       "Journal has %d line. Each imported journal needs at least 2 lines." % line_count)
        if opts.intercompany and line_count < 4:
            report.add("error", "TOO_FEW_LINES", jid, lines[0][0],
                       "Intercompany journal has %d lines. It needs at least 4: one debit and one credit "
                       "each for the originating and receiving subsidiary." % line_count)
        if line_count > MAX_LINES_ERROR:
            report.add("error", "TOO_MANY_LINES", jid, lines[0][0],
                       "Journal has %d lines. Oracle supports up to 10,000 lines." % line_count)
        elif line_count > MAX_LINES_WARN:
            report.add("warning", "MANY_LINES", jid, lines[0][0],
                       "Journal has %d lines. Over 1,000 lines gives poor import and UI performance "
                       "and the journal may not be editable in the UI." % line_count)

        for n, row in lines:
            acct = cell(row, idx_acc)
            if is_empty(acct):
                report.add("error", "MISSING_ACCOUNT", jid, n, "Account is empty.")
            else:
                if acct != acct.strip():
                    report.add("error", "ACCOUNT_WHITESPACE", jid, n,
                               "Account %r has leading or trailing spaces. Oracle says match the name "
                               "exactly with no leading or trailing spaces." % acct)
                if opts.accounts is not None and not account_known(acct.strip(), opts.accounts):
                    report.add("error", "UNKNOWN_ACCOUNT", jid, n,
                               "Account %r is not in the accounts file." % acct)

            dr, dr_problem = parse_amount(cell(row, idx_dr), opts.decimal_mark)
            cr, cr_problem = parse_amount(cell(row, idx_cr), opts.decimal_mark)
            for label, value, problem, raw in (("Debit", dr, dr_problem, cell(row, idx_dr)),
                                               ("Credit", cr, cr_problem, cell(row, idx_cr))):
                if problem:
                    report.add("error", "BAD_AMOUNT", jid, n, "%s %r is %s." % (label, raw, problem))
                elif value is not None:
                    exp = value.as_tuple().exponent
                    if exp < -MAX_DECIMALS and value != value.quantize(Decimal("0.01")):
                        report.add("error", "TOO_MANY_DECIMALS", jid, n,
                                   "%s %s has more than 2 decimal places. NetSuite allows 2 decimals "
                                   "and 10 digits before the point." % (label, raw.strip()))
                    int_digits = len(str(abs(value).to_integral_value(rounding="ROUND_DOWN")))
                    if int_digits > MAX_INT_DIGITS:
                        report.add("error", "TOO_MANY_DIGITS", jid, n,
                                   "%s %s has more than 10 digits before the decimal point." % (label, raw.strip()))
                    if value < 0:
                        report.add("warning", "NEGATIVE_AMOUNT", jid, n,
                                   "%s %s is negative. Oracle does not document negative debits or credits; "
                                   "post the opposite side instead." % (label, raw.strip()))
            if dr is not None and cr is not None:
                if dr == 0 or cr == 0:
                    report.add("warning", "ZERO_ON_OTHER_SIDE", jid, n,
                               "A 0.00 sits beside an amount. Oracle's 'Rounding Error' fix is to leave the "
                               "other side empty.")
                else:
                    report.add("warning", "BOTH_SIDES", jid, n,
                               "Debit and credit are both filled on one line.")
            elif dr is None and cr is None and not is_empty(acct):
                report.add("warning", "NO_AMOUNT", jid, n, "Line has an account but no debit or credit.")
            elif dr == 0 and cr is None or cr == 0 and dr is None:
                report.add("warning", "ZERO_AMOUNT", jid, n, "Line amount is zero.")

            line_dr = dr or Decimal("0")
            line_cr = cr or Decimal("0")
            total_dr += line_dr
            total_cr += line_cr

            if idx_cur is not None:
                cur = cell(row, idx_cur).strip()
                if cur:
                    currencies.setdefault(cur, []).append(n)
                else:
                    blank_currency_rows.append(n)
            if idx_line_sub is not None:
                sub = cell(row, idx_line_sub).strip()
                bucket = by_line_sub.setdefault(sub, [Decimal("0"), Decimal("0")])
                bucket[0] += line_dr
                bucket[1] += line_cr

        if len(currencies) > 1:
            parts = ", ".join("%s (rows %s)" % (c, ",".join(str(r) for r in rs[:5]))
                              for c, rs in currencies.items())
            report.add("error", "MIXED_CURRENCY", jid, lines[0][0],
                       "More than one currency inside one journal: %s. A journal has one currency." % parts)
        elif currencies and blank_currency_rows:
            report.add("warning", "CURRENCY_BLANK_SOME", jid, blank_currency_rows[0],
                       "Currency is blank on some rows. A blank takes the default (base or root "
                       "subsidiary currency), which may differ from the other rows.")

        for name, i in header_idx:
            vals = OrderedDict()
            for n, row in lines:
                v = cell(row, i).strip()
                if v:
                    vals.setdefault(v, n)
            if len(vals) > 1:
                report.add("warning", "HEADER_VALUE_DRIFT", jid, lines[0][0],
                           "%s has %d different values in one journal (%s). Header values should repeat "
                           "unchanged on every row." % (name, len(vals), " | ".join(vals.keys())))

        diff = total_dr - total_cr
        balanced = diff == 0
        if not balanced:
            report.add("error", "UNBALANCED", jid, lines[0][0],
                       "Debits %s and credits %s differ by %s." % (total_dr, total_cr, abs(diff)))
        if opts.intercompany:
            for sub, (sdr, scr) in by_line_sub.items():
                if sdr != scr:
                    report.add("warning", "SUBSIDIARY_SIDE_UNBALANCED", jid, lines[0][0],
                               "Line subsidiary %r has debits %s and credits %s. Oracle's example gives "
                               "each subsidiary one debit and one credit; check the due to/from setup."
                               % (sub or "(blank)", sdr, scr))
        report.journals[jid] = {"lines": line_count, "debit": str(total_dr), "credit": str(total_cr),
                                "balanced": balanced}
    return report


def render_text(report, path, max_per_code):
    out = []
    out.append("File: %s" % path)
    out.append("Journals: %d   Rows read: %d   Errors: %d   Warnings: %d"
               % (len(report.journals), report.rows_read, report.count("error"), report.count("warning")))
    unbalanced = [j for j, d in report.journals.items() if not d["balanced"]]
    out.append("Unbalanced journals: %d" % len(unbalanced))
    shown = {}
    for sev in ("error", "warning"):
        for issue in [i for i in report.issues if i.severity == sev]:
            shown[issue.code] = shown.get(issue.code, 0) + 1
            if shown[issue.code] == max_per_code + 1:
                out.append("  ... more %s items hidden (raise --max-per-code)" % issue.code)
            if shown[issue.code] > max_per_code:
                continue
            where = "row %s" % issue.row if issue.row else "file"
            jr = " journal %s" % issue.journal if issue.journal else ""
            out.append("%s %s [%s,%s] %s" % (issue.severity.upper(), issue.code, where, jr.strip() or "-", issue.message))
    if not report.issues:
        out.append("No problems found. This is not proof NetSuite will accept the file: "
                   "accounts, subsidiaries and periods are checked by NetSuite on import.")
    return "\n".join(out)


def build_parser():
    p = argparse.ArgumentParser(description="Check a journal entry import CSV (offline).")
    p.add_argument("csv_file")
    p.add_argument("--id-col", default="External ID")
    p.add_argument("--account-col", default="Account")
    p.add_argument("--debit-col", default="Debit")
    p.add_argument("--credit-col", default="Credit")
    p.add_argument("--currency-col", default="Currency")
    p.add_argument("--header-cols", default=DEFAULT_HEADER_COLS,
                   help="comma list of body columns that must hold one value per journal")
    p.add_argument("--accounts", help="text file, one account name per line, to check Account against")
    p.add_argument("--intercompany", action="store_true")
    p.add_argument("--line-subsidiary-col", default="Line Subsidiary")
    p.add_argument("--delimiter", default=",")
    p.add_argument("--decimal-mark", default=".", choices=[".", ","])
    p.add_argument("--encoding", default="utf-8-sig")
    p.add_argument("--strict", action="store_true", help="exit 1 on warnings too")
    p.add_argument("--format", default="text", choices=["text", "json"])
    p.add_argument("--max-per-code", type=int, default=20)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        accounts = load_accounts(args.accounts) if args.accounts else None
        headers, rows = read_rows(args.csv_file, args.delimiter, args.encoding)
        opts = Options(id_col=args.id_col, account_col=args.account_col, debit_col=args.debit_col,
                       credit_col=args.credit_col, currency_col=args.currency_col,
                       header_cols=args.header_cols, accounts=accounts,
                       intercompany=args.intercompany, line_subsidiary_col=args.line_subsidiary_col,
                       decimal_mark=args.decimal_mark, delimiter=args.delimiter)
        report = check(headers, rows, opts)
    except (InputError, OSError, UnicodeDecodeError) as exc:
        sys.stderr.write("error: %s\n" % exc)
        return 2
    if args.format == "json":
        payload = {
            "file": os.path.basename(args.csv_file),
            "rows_read": report.rows_read,
            "journals": report.journals,
            "issues": [i._asdict() for i in report.issues],
        }
        print(json.dumps(payload, indent=2))
    else:
        print(render_text(report, args.csv_file, args.max_per_code))
    errors = report.count("error")
    warnings = report.count("warning")
    if errors or (args.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
