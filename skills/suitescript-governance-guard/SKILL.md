---
name: suitescript-governance-guard
description: Estimates NetSuite governance usage units for SuiteScript 2.x code before deployment. Runs a bundled Python static analyzer that reports, for each entry point (User Event, Suitelet, RESTlet, Scheduled, Map/Reduce stages and others), the fixed units, the units per loop iteration, the script type limit, how many lines or results fit under it, and a PASS, WARN or FAIL verdict with line-numbered contributors and pattern findings GOV001 to GOV006, then guides the rewrite with named fix patterns. Use when writing or reviewing SuiteScript 2.x, when a script fails with SSS_USAGE_LIMIT_EXCEEDED, or when asked to check governance, usage limits or units before deploying a NetSuite script. Produces a static estimate from an editable cost table. It does not connect to NetSuite and does not cover SuiteScript 1.0.
---

# SuiteScript Governance Guard

Count the governance units a SuiteScript 2.x entry point spends before it ships. The bundled script reads the source, prices the governed calls listed in `scripts/costs.json` (an editable table), separates calls outside loops (fixed) from calls inside loops (per iteration, or per page for a paged search) and works out how many lines or results fit under the limit for that script type. The result is a static estimate. Say so every time you report it.

## When to use

- You are writing or reviewing a SuiteScript 2.x file: User Event, Suitelet, RESTlet, Scheduled, Map/Reduce, Client, Workflow Action, Mass Update, Portlet, Bundle or SDF Installation.
- A script failed with `SSS_USAGE_LIMIT_EXCEEDED`, often on a large record after passing on a small one.
- The user asks to check governance, usage units or limits before a deployment.
- You have just written SuiteScript yourself. Run the check before handing the file over.

Do not use it for SuiteScript 1.0 (`nlapi` calls), for time limit or concurrency problems, or as proof that a script is safe in production.

## Workflow

Follow these steps in order.

1. **Confirm the trigger.** The files are SuiteScript 2.x (`define([...])` with an `@NApiVersion 2.x` or `2.1` header), or the user reported a usage limit error.

2. **Ask for the realistic worst case.** Ask one question: "What is the largest line count or result count this script will meet in production?" Pass the answer as `--assume-rows`. If the user does not know, run with the default of 200 and say plainly that 200 is a placeholder.

3. **Run the analyzer** on the file or the folder. Scan the folder when the script requires custom modules, so helpers in other files are followed.

   ```
   python scripts/governance_guard.py <PATH> --assume-rows <N> --out <DIR>
   ```

4. **Present one row for each entry point**: limit, fixed units, units per iteration (and per page, when a search is read page by page), maximum safe iterations, units at the assumed rows, verdict. Use the summary table from `GOVERNANCE.md`. Then list the contributors with line numbers for anything that is not PASS, and every call under "Governed calls not reached from an entry point".

5. **Fix each FAIL or WARN.** Open the flagged lines, read the code around them, and apply a named pattern from `references/fix-patterns.md`:
   - `lookupFields` in place of a load used only for reads (GOV001)
   - `submitFields` in place of load, set, save (GOV002)
   - one search before the loop and a lookup map, in place of a search or load on every line (GOV001, GOV003)
   - paged search when results can pass the caps (GOV006)
   - a remaining-usage check plus rescheduling in Scheduled scripts (GOV005)
   - moving the work to Map/Reduce when the per-row cost cannot be reduced enough (FAIL, GOV004)

   Check the conditions listed under each pattern before applying it. `submitFields` and `lookupFields` do not handle sublist lines.

6. **Treat ASSUMED, UNRESOLVED, NOT IN TABLE and not reached rows as unknowns.** For an assumed row, read the code to find the real record type, make it readable (a literal or a constant), and rerun. For an unresolved cross-file call, scan the folder that contains the helper, or read the helper and add its units by hand. For a call listed as not reached, read the code to see which entry point really runs it and add its units by hand. See `references/analyzer-limits.md`.

7. **Rerun and show before and after**: fixed, per iteration, per page, safe iterations and verdict, side by side. After the paged search pattern the page fetches show as "per page", and a reschedule call inside a remaining-usage guard shows as fixed. `references/fix-patterns.md` says what the rerun shows for each pattern.

8. **Tell the user how to confirm in their account.** Point to `references/verify-in-account.md`: log remaining usage at entry and exit in a sandbox run with two record sizes, then compare with the estimate. Call the numbers a static estimate throughout.

## Running the script

Commands are relative to this skill folder. Python 3.8 or later, standard library only. Use `python3` where `python` is not Python 3.

Print the Markdown report, write nothing:

```
python scripts/governance_guard.py path/to/script.js --assume-rows 400
```

Scan a folder and write both reports into a folder you choose:

```
python scripts/governance_guard.py path/to/FileCabinet/SuiteScripts --assume-rows 400 --out governance-report
```

Try it on the bundled sample, before and after the fix:

```
python scripts/governance_guard.py fixtures/ue_so_lines.js --assume-rows 400
python scripts/governance_guard.py fixtures/ue_so_lines_fixed.js --assume-rows 400
python scripts/governance_guard.py fixtures/mr_sync.js
```

Expected: the first is FAIL (30 fixed, 8 per line, safe to 121 lines, 3,230 units). The second is WARN at 400 rows (41 fixed, 2 per line, safe to 479 lines, 841 units, above 70 percent of the limit) and PASS at the default 200 rows. The third is PASS for all four stages, with one GOV002 finding in `map`.

| Option | Meaning |
|---|---|
| `PATH` | One `.js` file or a folder, scanned recursively. `node_modules`, hidden folders and `.min.js` files are skipped. |
| `--assume-rows N` | Worst-case loop count. Default 200. The report states when the default was used. |
| `--out DIR` | Write `governance.json` and `GOVERNANCE.md` into DIR. Without it the report goes to standard output and no file is written. |
| `--format md\|json\|both` | Which report to produce. Default `both`. |
| `--costs FILE` | Cost table. Default `scripts/costs.json`. |
| `--limits FILE` | Limit table. Default `scripts/limits.json`. |
| `--ignore-module NAME` | A dependency string from `define([...])` whose calls cost no units, such as a date library. Repeatable. |

Exit codes: `0` every entry point PASS, `1` at least one WARN or a file that could not be analysed, `2` at least one FAIL, `3` input error (path not found, no SuiteScript 2.x entry point, broken table). On exit code 3 read the one-line error, fix the input and run again. Do not guess a result.

## Reading the output

Sample summary row for `fixtures/ue_so_lines.js` at 400 rows:

```
| File | Script type | Entry point | Limit | Fixed | Per iteration | Max safe iterations | Units at 400 rows | Verdict |
| ue_so_lines.js | UserEventScript | afterSubmit | 1,000 | 30 | 8 | 121 | 3,230 | FAIL |
```

- **Fixed**: units spent once per run, from calls outside every loop.
- **Per iteration**: units spent on each pass of a loop, from calls one loop level deep.
- **Per page**: shown as `2 + 5 per page of 1,000`. Units spent once for each page when one search is read page by page (`PagedData.fetch`, or `getRange` with a moving range). Pages are `rows / page size`, rounded up. The page size is read from `pageSize`, default 50.
- **Max safe iterations**: `floor((limit - fixed) / per iteration)`. Here `floor((1000 - 30) / 8) = 121` lines. With per page units it is the largest row count whose total fits.
- **Units at N rows**: `fixed + per iteration x N + per page x pages`. Here `30 + 8 x 400 = 3,230`.
- **Verdict**: FAIL when that figure is over the limit. WARN when it is above 70 percent of the limit, when any contributor is assumed, unresolved, not in the cost table, recursive or nested, or when the file has governed calls that no entry point reaches. PASS otherwise.

Contributor rows give the line, the call, the units and how it was counted:

| Counted as | Meaning |
|---|---|
| fixed | Outside every loop |
| per iteration | Inside one loop: `for`, `while`, `do`, or a callback passed to `forEach`, `map`, `each` and similar |
| per page of N | Inside a loop over the pages of one search, N rows to a page |
| nested (depth 2 or more) | Inside a loop inside a loop. Counted once for each outer pass; the real cost grows with the product of both counts. Never PASS. |
| UNRESOLVED, not counted | A call into a module the scan did not follow. Its units are missing from the totals. |
| NOT IN TABLE, not counted | A call into an N/ module that `costs.json` neither prices nor lists as free. Its units are missing from the totals. |

Detail column labels: `ASSUMED` means something could not be read from the code (record type, task type, receiver, page size) and the text says what was assumed, the highest rate where rates differ. `via a > b` shows the helper chain that reached the call. `runs once` marks a call inside a remaining-usage guard that leaves the loop.

A file section can end with **Governed calls not reached from an entry point**. Those calls were found in the file but no entry point leads to them through calls the tool can follow (class methods, a function picked from an object at run time, a callback passed by name, module-level code, dead helpers). They are in no total, and every entry point in that file is WARN at best.

Findings:

| Code | Meaning | Fix pattern |
|---|---|---|
| GOV001 | `record.load` in a loop, record only read with `getValue` or `getText` | lookupFields, or one search and a map |
| GOV002 | Load, one to three `setValue` calls, save, no sublist work | submitFields |
| GOV003 | Search or query created or run inside a loop | Hoist the search, build a map |
| GOV004 | HTTP request inside a loop | Batch, or Map/Reduce |
| GOV005 | Scheduled script loop with governed calls and no `getRemainingUsage` check | Usage check and reschedule, or Map/Reduce |
| GOV006 | `each` or a single `getRange` where the assumed rows pass the result cap | Paged search |

Findings are heuristics and do not change the verdict. In `governance.json` the same data sits under `files[].entry_points[]` (`fixed_units`, `per_iteration_units`, `nested_units`, `per_page_units`, `page_costs`, `limit`, `max_safe_iterations`, `projected_units`, `verdict`, `reasons`, `usage_guarded_loops`, `contributors`), `files[].findings[]` and `files[].unreached_calls[]`. A sample of both reports is in `fixtures/expected/`.

For Map/Reduce, each stage is a separate row with its own limit for each invocation. See `references/script-type-limits.md`.

## What to tell the user

Lead with the answer to their question, then the evidence. For "how many lines can it handle":

1. One sentence: the entry point, its limit, fixed units, units for each line, safe line count, and the verdict at their row count. Label it a static estimate.
2. The contributors with line numbers, most expensive per-iteration calls first.
3. Each finding, with the pattern you will apply and what it changes.
4. After the rewrite: the before and after numbers.
5. Any ASSUMED, UNRESOLVED, NOT IN TABLE or nested rows and any calls not reached that remain, stated as open questions.
6. How to confirm in sandbox, from `references/verify-in-account.md`.

Example wording: "Static estimate: `afterSubmit` has a 1,000 unit limit, spends 30 units once and 8 for each line, so it is safe up to 121 lines and fails at your 400 (3,230 units). The 8 comes from an item load (5), a customer lookup (1) and an audit update (2) on every line."

## Hard rules

- Always call the result a static estimate. Never say the numbers were measured, and never say the tool read the account or its execution logs. It cannot connect to NetSuite.
- Never say the script "cannot" or "will not" hit the usage limit. Say what the estimate shows and how to confirm it.
- Never present unit costs or limits as exact for the user's account or release. They come from `scripts/costs.json` and `scripts/limits.json`, checked on the dates printed in the report. Tell the user to verify them against the current help topics. See `references/unit-costs.md`.
- Never report PASS for an entry point that has ASSUMED, UNRESOLVED, NOT IN TABLE, recursive or nested rows, or whose file lists governed calls not reached from an entry point. Report it as WARN with the open question.
- Never invent a row count. If `--assume-rows` was not supplied by the user, say the default was used.
- Never claim every helper was followed. State which cross-file calls were not resolved and which governed calls were not reached.
- Do not run the tool on SuiteScript 1.0 and report the silence as a pass. It skips those files.
- Do not edit `costs.json` or `limits.json` to make a verdict pass. Change a figure only when the user has checked it against the help topic, and update its `checked` date.
- Do not apply a fix pattern without reading the surrounding code. Rewrites change behaviour: `submitFields` fires user events as an inline edit, `lookupFields` returns select fields as arrays.
- The script only reads the source and writes into `--out`. Do not point `--out` at the source folder.

## Limits

The analyzer reads text. It does not execute code. Be direct with the user about what that leaves out:

- Every loop is assumed to run `--assume-rows` times and every branch is assumed to run. Early exits are ignored, with one exception: calls inside an `if` that reads `getRemainingUsage` and ends in `break` or `return` count once. The estimate leans high.
- A loop counts per page only when it walks `pageRanges` or fetches from one search made outside the loop. Every other call in a loop is charged for every assumed row. An unreadable page size is assumed (50, or 1,000 rows for `getRange`) and flagged.
- Record types held in variables or expressions are priced at the transaction rate and marked ASSUMED.
- Only the governed calls listed in `scripts/costs.json` are priced. A call into an N/ module the table does not know is reported as NOT IN TABLE and forces WARN. It is not priced.
- Governed methods on objects the tool does not track (for example `Cache.get`, `Connection.upload` on an N/sftp connection, `Dataset.run`) count as zero without a warning. The list is in `references/unit-costs.md`.
- Helpers are followed by name and scope inside the file, and across files only through a relative path or a full `/SuiteScripts/` path inside the scanned folder. Bundle and SuiteApp modules, names mapped through `@NAmdConfig`, class methods, functions picked from an object at run time (`handlers[key](...)`), and callbacks passed by name to anything except the loop methods are not followed. Their governed calls are listed as not reached, or as UNRESOLVED, and are in no total.
- A module reached as `record['load'](...)` or handed to another function as an argument is not seen at all: those calls are neither priced nor listed.
- A parameter or local variable named like a module alias (`record`, `file`, `search`) hides the module inside that function. A `save()` on it is priced at the transaction rate and marked ASSUMED.
- Nested loops are counted once for each outer pass, not multiplied.
- User Event scripts and workflows triggered by a save in the analysed script are outside the estimate.
- Only usage units are estimated: no time limit, instruction count or concurrency.
- SuiteScript 1.0 is not covered.

The full list, with what to do about each item, is in `references/analyzer-limits.md`.

## Reference files

| File | Read it when |
|---|---|
| `references/unit-costs.md` | You need the cost of a call, the record classes, or want to edit `costs.json` |
| `references/script-type-limits.md` | You need a limit, a Map/Reduce stage budget, or the result caps behind GOV006 |
| `references/fix-patterns.md` | You are rewriting a flagged hot spot |
| `references/analyzer-limits.md` | A row is ASSUMED, UNRESOLVED or nested, or you doubt a PASS |
| `references/verify-in-account.md` | The user asks how to confirm the estimate in sandbox |
