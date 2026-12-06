---
name: suitescript-1-to-2-migration
description: Plans and performs migration of SuiteScript 1.0 scripts to SuiteScript 2.1: the nlapi and nlobj to N/ module mapping, entry point mapping per script type, record and search API differences, standard versus dynamic mode, a testing plan, and the 2.0 to 2.1 step. Use when someone asks to "convert 1.0 to 2.1", "migrate nlapiLoadRecord", "upgrade a SuiteScript 2.0 script to 2.1", "what replaces nlapiSubmitField", or a converted script behaves differently from the old one.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# SuiteScript 1.0 to 2.1 Migration

A line-by-line rename of `nlapi` calls produces a 2.1 script that loads, runs and gives different results: sublist lines now start at 0, date fields come back as `Date` objects, a 1.0 search quietly returned at most 1,000 rows and the 2.1 result set has its own limits, and records are saved in standard mode so field order and sourcing change. Oracle has set the 2028.2 release as the point by which scripts on 1.0 and on the 2.0 or 2.x annotations should be on 2.1. This skill makes the move one script at a time with a test plan that compares old and new results.

## When to use
- Converting a 1.0 script, or a 2.0 or 2.x script, to 2.1.
- Looking up the 2.x equivalent of an `nlapi` or `nlobj` call.
- A migrated script runs but creates different data, throws a strict-mode error or returns fewer rows.

## Workflow
1. **Inventory.** List every script on 1.0 or on 2.0/2.x: type, record type, deployments, last run, owner, calls to other scripts. Mixed 1.0 and 2.1 scripts on the same record work, but a 1.0 variable named `log` or `util` clashes with the 2.1 globals of those names and throws.
2. **Order the work.** Start with the least risky, such as a client script on a custom form or a small scheduled script. Leave scripts that write financial data until the pattern is proven. Scripts that call 1.0 libraries need those libraries moved too, because 1.0 APIs cannot be called from 2.1 scripts.
3. **Convert the structure.** Add the JSDoc header (`@NApiVersion 2.1`, `@NScriptType <Type>`, optional `@NModuleScope`), wrap the code in `define([...modules], (record, search, ...) => { ... })`, and return an object that maps entry point names to functions. Use `references/entry-point-map.md` for the names and arguments per script type. The new file must be the same script type as the existing script record.
4. **Convert the calls.** Map each call with `references/api-map.md`. Method parameters become one options object: `record.load({ type, id })`. Enums replace string literals: `record.Type.SALES_ORDER`.
5. **Fix the behaviour differences** in `references/behavior-differences.md`: 0-based lines, `getValue` types, mode, search limits, strict mode, subrecords, `nlapiYieldScript` and `nlapiSetRecoveryPoint` (no equivalent: use Map/Reduce).
6. **Choose the record mode on purpose.** `record.load`, `create`, `copy` and `transform` default to standard mode: sourcing, calculation and validation happen at `save()` and field order rarely matters. `isDynamic: true` behaves like the UI, order matters (set Customer before Terms), and methods such as `selectNewLine`, `setCurrentSublistValue` and `commitLine` need it. In a User Event script `context.newRecord` and `context.oldRecord` are always standard mode. A 1.0 script that used `nlapiSelectNewLineItem` and `nlapiSetCurrentLineItemValue` probably needs `isDynamic: true` or a rewrite to `insertLine` and `setSublistValue`.
7. **Test in a sandbox** with the plan below. Keep the 1.0 file so the old behaviour can be run on a copy of the same data for comparison.
8. **Swap.** Upload the converted file and point the existing script record at it. Oracle says NetSuite then sets the SuiteScript API Version field to 2.1 on save. Keep the old file in the File Cabinet and note its path so you can point back. Do this in sandbox first. Ask the user before changing a production script record.
9. **Watch after release.** Read the Execution Log for the first runs and check the unhandled-error email list on the script record.

## Testing plan
For each migrated script, record the answer to every line before release:
- Same inputs, same outputs: run the 1.0 and the 2.1 version on a sandbox copy of the same records and diff the resulting field values, line counts and created records.
- Every event or entry point the script type has: for a User Event, create, edit, delete, copy, view (where used), and edits from the UI, CSV import and web services.
- Edge data: empty sublist, zero quantity, null dates, multi-select fields, inactive records, a record with more than 1,000 search matches.
- Roles: administrator, and the least privileged role that triggers the script.
- Governance: log `getRemainingUsage()` at start and end on the largest realistic input.
- Dates and time zones: a date field read, changed and saved.
- Errors: a deliberate failure, check the Execution Log shows the name and message and the user sees the same outcome as before.
- Client scripts: test in each browser the users have. 2.1 client scripts run on the browser's ECMAScript level, and Oracle notes some 2.1 features are not fully supported in client scripts, such as subrecords, and that 2.1 client scripts are not currently supported in the Scriptable Cart.

## SuiteScript 2.0 to 2.1
- Change the header to `@NApiVersion 2.1`. That turns on 2.1 syntax validation and language features. The API is the same, except modules that exist only in 2.1: N/llm, N/pgp, and N/crypto/random in server scripts.
- For an account-wide trial, Oracle describes a preference that runs 2.0 and 2.x server scripts under the 2.1 runtime: "Execute SuiteScript 2.0 Server Scripts as SuiteScript 2.1" (Setup > Company > Preferences > General Preferences). It affects only server scripts annotated 2.0 or 2.x. Client scripts and unsupported types still run as 2.0. Clear the box to go back.
- The 2.1 runtime engine differs. Behaviour changes Oracle lists: reserved words as identifiers, strict mode (assigning to an undeclared variable throws), Error object properties, invalid JSON parsing, reassigning a `const`, `for each...in`, `toLocaleDateString()` formats, `toSource()`, `parseInt()`, trailing zeros in decimals, promises in server scripts, RESTlet return type and `post` string handling.
- Debug 2.1 server scripts with the 2.1 debugger (browser debugger), not the SuiteScript debugger.
- Check the script record's Execute As Version field to see which runtime a script actually uses.

## Rules
- 1.0 APIs cannot be called from a 2.1 script. Remove every `nlapi` and `nlobj` use, do not wrap them.
- Sublist and line indexes start at 0 in 2.x. Start at 1 in 1.0. Check every loop and every `line` argument.
- `Record.getValue` returns a `Date` object for date fields, an array for multi-select fields. A search `Result.getValue` returns strings, with multi-select columns as a comma-separated list. `search.lookupFields` returns select and multi-select values as arrays of value and text.
- Search limits: `Search.run().getRange()` returns at most 1,000 rows per call. `ResultSet.each` handles up to 4,000 results. For more, use `Search.runPaged` (page size 5 to 1,000, default 50). Check which limit the 1.0 script relied on.
- `nlapiSendFax`, `nlapiAddDays`, `nlapiAddMonths`, `nlapiYieldScript` and `nlapiSetRecoveryPoint` have no module equivalent. Use plain `Date`, and Map/Reduce for work that needs yielding.
- A scheduled script restarted in 2.1 starts from the beginning. If it relied on recovery points, rebuild it as Map/Reduce, see `suitescript-mapreduce-builder`.
- Subrecords work differently: one method creates or loads a subrecord, subrecords are saved with the parent, and address subrecords need the subrecord methods. Read Oracle's subrecord topic before converting.
- Do not "fix" unrelated logic during migration. Convert, test, release. Refactor in a separate change.
- Verify every API name in `references/api-map.md` against Oracle's 1.0 to 2.x API map if a row matters for production. The map has gaps and "see notes" rows.

## Output
1. The inventory with the order of migration.
2. For each script: the converted file, the call mapping used, and the behaviour differences that applied.
3. The test results table (pass or fail per line of the plan).
4. The swap plan and the rollback file path.
5. A line for anything not verified.

## Example
Request: "Migrate this 1.0 User Event script. It loads the customer, reads the email and sets a comment on beforeSubmit."

Answer shape: header `@NScriptType UserEventScript`, `define(['N/record'], ...)`, `beforeSubmit(context)` replaces `userEventBeforeSubmit(type)`. `nlapiGetNewRecord()` becomes `context.newRecord`, `nlapiLoadRecord` becomes `record.load({ type, id })`, `rec.getFieldValue('email')` becomes `rec.getValue({ fieldId: 'email' })`, `nlapiSubmitRecord` is not needed for the record being saved (the platform saves it). The 1.0 `type` string becomes `context.type` compared with `context.UserEventType`. Tests: create, edit, delete and a CSV import. Not verified: the old script's behaviour when `context.oldRecord` is read on create.
