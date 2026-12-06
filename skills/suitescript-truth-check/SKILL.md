---
name: suitescript-truth-check
description: Checks SuiteScript 2.x files against a bundled, versioned catalog of real NetSuite N/ modules, module members, enum values, entry points and annotation values, and reports every name as valid, invalid or unverified with its line and the closest real name. It also catches SuiteScript 1.0 names on 2.x objects, client-only modules in server scripts, 2.1 syntax under a 2.0 annotation, define parameter mismatches, and SDF script objects whose file path or type does not match the script. Use it whenever an AI agent has written or edited SuiteScript, and before any File Cabinet upload or SDF deploy, to find invented or misplaced API calls. It is a static check that never contacts a NetSuite account and does not prove that a script runs.
---

# SuiteScript Truth Check

Agents write SuiteScript that looks right and does not exist: `record.loadRecord`, `setFieldValue` on a
2.x record, `search.Operator.EQUALS`, `N/currentRecord` in a User Event, an entry point called
`beforeSave`. NetSuite has no local runtime, so these names fail only after upload. This skill runs
`scripts/ss_check.py`, which compares every NetSuite name in a script with a catalog built from the
official SuiteScript module reference, and tells you which names are real, which are wrong, and which
the catalog cannot judge.

## When to use

- You (or another agent) wrote or edited a SuiteScript 2.0, 2.x or 2.1 file.
- The user asks whether the NetSuite APIs in a script are real, or asks for a review before upload.
- An SDF project is about to be validated or deployed.
- A script was converted from SuiteScript 1.0 and may still carry 1.0 names.

Do not use it for SuiteScript 1.0 files (they are skipped), for TypeScript sources (check the compiled
JavaScript, the tool reads `alias.default.member` from compiled default imports), or as proof that a
script works.

## Workflow

Follow these steps in order.

1. **Find the target.** Use the script file, the folder of scripts, or the SDF project root (the folder
   that contains `src/`, or the folder that contains `Objects/` and `FileCabinet/`). Pass the project
   root when one exists, because the SDF rules run only when the tool can see `Objects/`.
2. **Run the check** with an output folder (commands below). Read `TRUTH-CHECK.md` first, then
   `findings.json` if you need exact fields.
3. **Read the three statuses correctly.**
   - `invalid`: the catalog or a structural rule says the name does not exist or is not allowed here.
   - `unverified`: the catalog does not cover the name, or a heuristic warning fired. The name may
     be real. Look it up before you touch it.
   - `valid`: the name matched the catalog.
4. **Fix only the `invalid` items.** Use the suggested real name. For 1.0 style names (ST007, ST010)
   open `references/one-to-two-names.md`. After every rename, check the argument shape in the official
   help, because 2.x methods take an options object and sublist lines start at 0. The tool does not
   check arguments.
5. **Resolve the `unverified` items by lookup.** Search the official SuiteScript help for the name.
   If it is real, add it to `scripts/catalog.json` as described in `references/catalog-format.md` and
   rerun. If it is not real, fix the code. Never delete or rewrite code only because it is unverified.
   Warnings (ST008 under 2.x, ST009 unused dependency, ST011, a `//` annotation, a deprecated module)
   need a human or account-level decision: report them, and change code only when the cause is clear.
   A client script key such as `onSave` next to real entry points is unverified on purpose: it may
   be a button handler, and renaming it to `saveRecord` changes when it runs. Ask before renaming.
6. **Check annotation and entry point findings** (ST005, ST006) against `references/entry-points.md`.
   Either the script type annotation is wrong or the returned object is. Decide which from what the
   script is meant to do, then correct that one.
7. **For SDF projects, fix ST012 and ST013.** Make the `scriptfile` path match the file's exact letter
   case, make the object type match `@NScriptType`, repair any object file that is not well-formed
   XML, and make relative module paths match real files. A script object backed by a SuiteScript 1.0
   file is accepted and never needs `@NScriptType`. An absolute module path that is not in the
   project (a bundle or SuiteApp file) is not an error. See `references/sdf-reference-rules.md`.
8. **Rerun until no `invalid` remains.** Then report: what was invalid and how you fixed it, what is
   still unverified and what you found when you looked it up, the warnings, the catalog release and
   date from the report header, and the limits below.

## Commands

Run from this skill's folder, or put the folder path in front of `scripts/ss_check.py`. Use `python -B`
so no `__pycache__` folder is created.

```
python -B scripts/ss_check.py PATH --out DIR
```

- `PATH`: a `.js` file, a folder, or an SDF project root.
- `--out DIR`: writes `DIR/findings.json` and `DIR/TRUTH-CHECK.md`. The tool writes nowhere else.
  Without `--out` it writes nothing and prints one report: the Markdown report by default, or the
  JSON report with `--format json`.
- `--format md|json|both`: which report to produce. Default `both`. With `--out`, `both` writes the
  two files. Without `--out`, `both` and `md` print Markdown only.
- `--catalog FILE`, `--rules FILE`: use a different catalog or rules file. Defaults are
  `scripts/catalog.json` and `scripts/rules.json`.

Examples:

```
python -B scripts/ss_check.py fixtures/agent_written --out truth-check-out
python -B scripts/ss_check.py fixtures/valid
python -B scripts/ss_check.py path/to/project --format json
python -B scripts/ss_check.py path/to/ue_script.js --out truth-check-out --format md
python -B -m unittest discover -s tests -v
```

Exit codes:

| Code | Meaning | What to do |
|---|---|---|
| 0 | Nothing invalid, nothing unverified | Report the result and the limits |
| 1 | Unverified items only, or a file that could not be checked | Look each one up, then report |
| 2 | At least one invalid item | Fix and rerun |
| 3 | Input error: bad path, bad catalog, or nothing that looks like SuiteScript 2.x | Fix the command |

Exit code 0 on a folder means every 2.x file found was clean. Check the "Skipped files" section so a
file you expected to be checked was not left out. Files that are outside the tool's scope (SuiteScript
1.0, minified, larger than 2 MB) are skipped without changing the exit code. A file marked
**not checked** (not UTF-8, unreadable, or an internal error) raises the exit code to at least 1.

## Reading the report

`TRUTH-CHECK.md` has, in this order:

1. A header with the catalog release, the date it was checked, and the totals.
2. A summary table with one row per file.
3. For each file: **Invalid** (fix), **Unverified** (look up), **Warnings** (check by hand), then an
   **Inventory** of every module, member, enum value, object member and entry point with its status.
4. SDF object files, skipped files, and the limits.

Each finding has a rule id. The full catalog with examples is in `references/rule-catalog.md`.

| Rule | What it reports | Status |
|---|---|---|
| ST001 | `N/` module not in the catalog | invalid with a close match, else unverified. Warning for a deprecated module |
| ST002 | Member not on the module | invalid on a complete module, else unverified |
| ST003 | Enum or enum value not in the catalog | invalid on a complete list or when only underscores or case differ, else unverified |
| ST004 | Client-only module in a server script, or the reverse | invalid |
| ST005 | Entry point not allowed for the script type, or none returned | invalid, or unverified for a possible helper export or button handler |
| ST006 | Missing or misspelled `@NApiVersion`, `@NScriptType`, `@NModuleScope` | invalid, unverified for a script type the rules do not list, or warning for a tag in a `//` comment |
| ST007 | `nlapi` or `nlobj` name in a 2.x file | invalid |
| ST008 | A fixed list of 2.1 syntax features under `@NApiVersion 2.0` | invalid (warning under 2.x and for client scripts) |
| ST009 | Dependency and parameter lists disagree | invalid, or warning for an unbound dependency that is unused or is `N/log` or `N/util` |
| ST010 | 1.0 style method on a tracked object | invalid for 1.0 names, unverified for other unknown names |
| ST011 | Dynamic mode methods on a standard mode record | warning |
| ST012 | SDF object: file path case, missing file, type mismatch, script id, XML that does not parse | invalid, or warning for missing brackets, unusual id characters, or 1.0 function elements beside a 2.x file |
| ST013 | Custom module path missing or wrong case | invalid for relative paths and for an absolute path with wrong case, unverified for an absolute path not found in the project |

In `findings.json`, each finding carries `file`, `rule`, `status`, `severity` (`error`, `lookup` or
`warning`), `kind`, `name`, `line`, `lines`, `message`, `suggestion` (a real name to use) and `advice`
(free text). One finding covers every line where the same name appears.

## What to tell the user

Say these things plainly, in this order:

1. The catalog release and date the check used.
2. Each invalid item: the line, the wrong name, the real name, and that you changed it. Mention any
   argument shape you had to change after a rename.
3. Each unverified item: what you found in the official help, and whether you kept, fixed or added it
   to the catalog.
4. Each warning and the decision it needs (for example, which version `2.x` resolves to in the account).
5. The rerun result: counts and exit code.
6. That the check is static. It read the source text. It did not run the script, did not contact
   NetSuite, and does not show that the script deploys or behaves correctly. Field ids, record ids,
   search columns and argument shapes were not checked.

## Hard rules

- Never call a result "verified in NetSuite", "tested" or "safe to deploy". The tool has no connection
  to any account.
- Never treat `unverified` as wrong, and never treat `valid` as proof that the call works. `valid`
  means the name exists in the catalog.
- Never claim the catalog is complete or current for every release. Quote its release and date.
- Never invent a replacement name. Use the suggestion, the reference tables, or the official help. If
  none of them gives a name, say so.
- Never add a name to `catalog.json` from memory or from a forum post. Add only what the official
  SuiteScript help confirms, and note the date in the catalog.
- Never say the tool checked argument shapes, option names, field ids or permissions.
- Do not present this skill as an Oracle or NetSuite product, or as endorsed by Oracle.
- Do not edit `scripts/ss_check.py` to make a finding disappear. Fix the script or the catalog.

## Limits

- The check is text analysis. It does not parse JavaScript into a syntax tree and can miss or misread
  unusual code: aliases that are destructured, renamed, passed to helper functions or reached with
  bracket access are not followed.
- Object methods are checked only on variables assigned directly from a cataloged factory call
  (`record.load`, `record.create`, `record.copy`, `record.transform`, `search.create`, `search.load`,
  a `.run()` on those, and a few others listed in the catalog), on the `newRecord`, `oldRecord` and
  `currentRecord` properties of a function parameter (`context.newRecord`, also when destructured),
  on a function parameter that is itself named `newRecord` or `oldRecord`, and on direct chains of
  those. A variable that is also assigned from anything else is not judged, whatever its name. A
  record returned by your own helper function is not judged.
- ST008 detects only these features: arrow functions, `let`, `const`, template literals, classes,
  `async` and `await`, spread and rest, optional chaining, nullish coalescing, `for...of`, default
  parameter values, destructuring in a `var` declaration and the `**` operator. Other ES2015 and
  later syntax (shorthand properties, destructured parameters, generators and more) is not detected,
  so a file with no ST008 finding is not proven to be ES5.1.
- Compiled TypeScript: `alias.default.member` is read as `alias.member`. The `default` step itself is
  never judged.
- `log` and `util` are global objects in SuiteScript 2.x. Calls on them are checked against the
  catalog only when `N/log` or `N/util` is bound to a define parameter.
- A `define` call with no dependency array whose callback takes `require` (the AMD simplified
  wrapper) is listed in the inventory and not judged. The NetSuite define Object page does not
  describe that form.
- The catalog holds 55 module names. 24 have full member lists, 4 are partial, and 27 are known by name
  only. Names outside it are reported as unverified.
- Module side is checked per module, not per member. A few members are server only inside a module
  marked "both" (for example `https.requestRestlet`).
- `@NApiVersion 2.x` resolves to 2.0 or 2.1 depending on the account. The tool cannot see that setting.
- SDF checks cover script object files only: the `scriptfile` path, the object type, script ids and the
  file name, plus whether each XML file under `Objects/` parses. Manifest dependencies, `deploy.xml`,
  deployments' record types and other object types are not checked. For a script object backed by a
  SuiteScript 1.0 file only the path and ids are checked.
- An absolute module path (`/SuiteScripts/...`, `/SuiteBundles/...`, `/SuiteApps/...`) is resolved only
  against `FileCabinet` in the project. The tool cannot see files that exist only in the account.
- Files larger than 2 MB and files with a line longer than 5,000 characters are skipped. Files that
  are not UTF-8 (for example UTF-16) are reported as not checked.

## Files in this skill

- `scripts/ss_check.py`: the checker. Python 3.8 or later, standard library only.
- `scripts/catalog.json`: modules, members, enums, object members, with release and date.
- `scripts/rules.json`: script types and entry points, annotation values, 1.0 name tables, SDF limits.
- `references/rule-catalog.md`: ST001 to ST013 with examples and fixes, and the JSON output fields.
- `references/catalog-format.md`: catalog schema, coverage, and how to extend it.
- `references/entry-points.md`: entry points and annotation values per script type.
- `references/one-to-two-names.md`: SuiteScript 1.0 names and their 2.x equivalents.
- `references/sdf-reference-rules.md`: how SDF script objects reference files, and the rules checked.
- `fixtures/agent_written/`: a small SDF project with the usual agent mistakes. `fixtures/valid/`: a
  script that passes. `fixtures/expected/`: the report the first one produces. `fixtures/README.md`
  lists what is wrong in the sample and the result to expect.
- `tests/`: the unit tests for the checker.
