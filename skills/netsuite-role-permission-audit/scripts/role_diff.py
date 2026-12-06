#!/usr/bin/env python3
"""Compare two exported NetSuite role permission CSV files.

Reports permissions that were added, removed or changed between an OLD and a NEW file,
and says whether each level change raises or lowers access. Offline, standard library only.

Expected input: one CSV per role with a header row and one row per permission.
Default columns (case-insensitive): "permission" and "level".
Optional columns: a display name and a restriction value.

Column names, delimiter, level order and numeric level mapping are all configurable, so the
same script reads a hand-made export, a saved search export, or a SuiteQL result saved as CSV
(see --preset suiteql, which uses the columns of the rolepermissions table).

Exit codes: 0 success, 1 differences found and --fail-on-diff given, 2 input or usage error.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys

DEFAULT_LEVELS = ["None", "View", "Create", "Edit", "Full"]

# Verify the numeric mapping against your account before relying on it.
SUITEQL_LEVEL_MAP = {"0": "None", "1": "View", "2": "Create", "3": "Edit", "4": "Full"}

PRESETS = {
    "default": {
        "key": "permission",
        "level": "level",
        "name": None,
        "restriction": None,
        "level_map": {},
    },
    "suiteql": {
        "key": "permkey",
        "level": "permlevel",
        "name": "name",
        "restriction": "restriction",
        "level_map": SUITEQL_LEVEL_MAP,
    },
}


class RoleDiffError(Exception):
    """Raised for bad input; the CLI turns it into exit code 2."""


def parse_level_map(text):
    """Parse '0=None,1=View' into a dict. Empty text gives an empty dict."""
    result = {}
    if not text:
        return result
    for part in text.split(","):
        part = part.strip()
        if not part:
            continue
        if "=" not in part:
            raise RoleDiffError("Bad level map entry %r, expected raw=Level" % part)
        raw, level = part.split("=", 1)
        result[raw.strip()] = level.strip()
    return result


def _header_lookup(fieldnames):
    return {(name or "").strip().lower(): name for name in (fieldnames or [])}


def _column(lookup, wanted, path, required):
    if wanted is None:
        return None
    found = lookup.get(wanted.strip().lower())
    if found is None and required:
        raise RoleDiffError(
            "%s: column %r not found. Columns present: %s"
            % (path, wanted, ", ".join(sorted(lookup)) or "(none)")
        )
    return found


def normalize_level(raw, order, level_map, where):
    """Return the canonical level name for a raw cell, or raise RoleDiffError."""
    text = (raw or "").strip()
    text = level_map.get(text, text)
    for name in order:
        if name.lower() == text.lower():
            return name
    raise RoleDiffError(
        "%s: unknown level %r. Known levels: %s. Use --levels or --level-map if your export differs."
        % (where, raw, ", ".join(order))
    )


def read_permissions(path, key_col, level_col, order, name_col=None,
                     restriction_col=None, delimiter=",", level_map=None):
    """Read a permission CSV into {key: {"level", "restriction", "name"}}."""
    level_map = level_map or {}
    try:
        handle = open(path, newline="", encoding="utf-8-sig")
    except OSError as exc:
        raise RoleDiffError("Cannot read %s: %s" % (path, exc))
    with handle:
        reader = csv.DictReader(handle, delimiter=delimiter)
        lookup = _header_lookup(reader.fieldnames)
        key_field = _column(lookup, key_col, path, True)
        level_field = _column(lookup, level_col, path, True)
        name_field = _column(lookup, name_col, path, False)
        restriction_field = _column(lookup, restriction_col, path, False)

        permissions = {}
        for line_number, row in enumerate(reader, start=2):
            key = (row.get(key_field) or "").strip()
            if not key:
                continue
            where = "%s line %d" % (path, line_number)
            entry = {
                "level": normalize_level(row.get(level_field), order, level_map, where),
                "restriction": (row.get(restriction_field) or "").strip() if restriction_field else "",
                "name": (row.get(name_field) or "").strip() if name_field else "",
            }
            existing = permissions.get(key)
            if existing is not None and (
                existing["level"] != entry["level"]
                or existing["restriction"] != entry["restriction"]
            ):
                raise RoleDiffError(
                    "%s: permission %r appears twice with different values" % (where, key)
                )
            permissions[key] = entry
    return permissions


def diff_permissions(old, new, order):
    """Compare two permission dicts. Returns a result dict with sorted lists."""
    rank = {name: index for index, name in enumerate(order)}
    added, removed, changed = [], [], []
    unchanged = 0

    for key in sorted(set(old) | set(new)):
        before = old.get(key)
        after = new.get(key)
        if before is None:
            added.append({"key": key, "name": after["name"], "level": after["level"],
                          "restriction": after["restriction"]})
        elif after is None:
            removed.append({"key": key, "name": before["name"], "level": before["level"],
                            "restriction": before["restriction"]})
        elif before["level"] != after["level"] or before["restriction"] != after["restriction"]:
            if rank[after["level"]] > rank[before["level"]]:
                direction = "increase"
            elif rank[after["level"]] < rank[before["level"]]:
                direction = "decrease"
            else:
                direction = "restriction"
            changed.append({
                "key": key,
                "name": after["name"] or before["name"],
                "old_level": before["level"],
                "new_level": after["level"],
                "old_restriction": before["restriction"],
                "new_restriction": after["restriction"],
                "direction": direction,
            })
        else:
            unchanged += 1

    return {
        "added": added,
        "removed": removed,
        "changed": changed,
        "unchanged": unchanged,
        "increases": sum(1 for item in changed if item["direction"] == "increase"),
        "decreases": sum(1 for item in changed if item["direction"] == "decrease"),
        "restriction_changes": sum(1 for item in changed if item["direction"] == "restriction"
                                   or item["old_restriction"] != item["new_restriction"]),
    }


def list_at_level(permissions, level):
    """Permissions in a file that sit at exactly the given level (case-insensitive)."""
    wanted = level.lower()
    return sorted(
        key for key, entry in permissions.items() if entry["level"].lower() == wanted
    )


def has_differences(result):
    return bool(result["added"] or result["removed"] or result["changed"])


def _label(item):
    name = item.get("name")
    return "%s (%s)" % (item["key"], name) if name else item["key"]


def _restriction(text):
    return " restriction=%s" % text if text else ""


def render_text(result, old_path, new_path, level_report=None):
    lines = ["Role permission diff: %s -> %s" % (old_path, new_path)]
    lines.append("")
    lines.append("Added (%d)" % len(result["added"]))
    for item in result["added"]:
        lines.append("  + %s: %s%s" % (_label(item), item["level"], _restriction(item["restriction"])))
    lines.append("Removed (%d)" % len(result["removed"]))
    for item in result["removed"]:
        lines.append("  - %s: %s%s" % (_label(item), item["level"], _restriction(item["restriction"])))
    lines.append("Changed (%d)" % len(result["changed"]))
    for item in result["changed"]:
        detail = "%s -> %s" % (item["old_level"], item["new_level"])
        if item["old_restriction"] != item["new_restriction"]:
            detail += ", restriction %r -> %r" % (item["old_restriction"], item["new_restriction"])
        lines.append("  ~ %s: %s [%s]" % (_label(item), detail, item["direction"]))
    if level_report is not None:
        level, keys = level_report
        lines.append("")
        lines.append("Permissions at %s in the new role (%d)" % (level, len(keys)))
        for key in keys:
            lines.append("  * %s" % key)
    lines.append("")
    lines.append(
        "Summary: %d added, %d removed, %d changed (%d increases, %d decreases), %d unchanged"
        % (len(result["added"]), len(result["removed"]), len(result["changed"]),
           result["increases"], result["decreases"], result["unchanged"])
    )
    return "\n".join(lines) + "\n"


def build_parser():
    parser = argparse.ArgumentParser(
        description="Compare two exported role permission CSV files (old and new)."
    )
    parser.add_argument("old_csv", help="CSV for the older or reference role")
    parser.add_argument("new_csv", help="CSV for the newer or candidate role")
    parser.add_argument("--preset", choices=sorted(PRESETS), default="default",
                        help="column and level defaults (suiteql = rolepermissions columns)")
    parser.add_argument("--key-column", help="permission identifier column (default per preset)")
    parser.add_argument("--level-column", help="permission level column (default per preset)")
    parser.add_argument("--name-column", help="optional display-name column")
    parser.add_argument("--restriction-column", help="optional restriction column")
    parser.add_argument("--delimiter", default=",", help="CSV delimiter (default ,)")
    parser.add_argument("--levels", default=",".join(DEFAULT_LEVELS),
                        help="level names from lowest to highest access")
    parser.add_argument("--level-map", help="raw=Level pairs, for numeric exports, e.g. 0=None,4=Full")
    parser.add_argument("--list-level", metavar="LEVEL",
                        help="also list permissions at this level in the new file, e.g. Full")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--fail-on-diff", action="store_true",
                        help="exit 1 when any difference is found")
    return parser


def run(args):
    preset = PRESETS[args.preset]
    order = [part.strip() for part in args.levels.split(",") if part.strip()]
    if not order:
        raise RoleDiffError("--levels is empty")
    level_map = dict(preset["level_map"])
    level_map.update(parse_level_map(args.level_map))

    key_col = args.key_column or preset["key"]
    level_col = args.level_column or preset["level"]
    name_col = args.name_column or preset["name"]
    restriction_col = args.restriction_column or preset["restriction"]

    reader = dict(key_col=key_col, level_col=level_col, order=order, name_col=name_col,
                  restriction_col=restriction_col, delimiter=args.delimiter, level_map=level_map)
    old = read_permissions(args.old_csv, **reader)
    new = read_permissions(args.new_csv, **reader)
    result = diff_permissions(old, new, order)

    level_report = None
    if args.list_level:
        level_report = (args.list_level, list_at_level(new, args.list_level))

    if args.format == "json":
        payload = dict(result)
        payload["old_file"] = args.old_csv
        payload["new_file"] = args.new_csv
        if level_report is not None:
            payload["new_role_at_level"] = {"level": level_report[0], "permissions": level_report[1]}
        output = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    else:
        output = render_text(result, args.old_csv, args.new_csv, level_report)
    return result, output


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        result, output = run(args)
    except RoleDiffError as exc:
        sys.stderr.write("error: %s\n" % exc)
        return 2
    sys.stdout.write(output)
    if args.fail_on_diff and has_differences(result):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
