# What the analyzer sees and what it misses

`scripts/governance_guard.py` reads source text. It does not run the script, does not parse JavaScript into a full syntax tree and does not connect to NetSuite. This file lists what that means in practice, so you know which rows to trust and which to check by reading the code.

## How it works, in seven steps

1. **Mask.** Comments, string contents, template literals and regex literals are blanked out, keeping every line break. A call that appears only in a comment or a string is never counted. The compiler forms `(0, record_1.load)(...)` and `record_1.default.load(...)` that TypeScript and Babel emit are read as `record_1.load(...)`.
2. **Header.** `@NApiVersion` and `@NScriptType` are read from the JSDoc block above `define`.
3. **Aliases.** The dependency list of `define([...], function (a, b) {...})` is matched to the callback parameters, so `r.load` is priced as `N/record.load` whatever the parameter is called. The arrow form, `require([...], ...)` and `var x = require('N/record')` are handled the same way. A module copied to another name (`var r = record;`) and members taken out of a module (`const { load, submitFields: submit } = record;`, or `({ load }) =>` in the `define` callback) are followed too.
4. **Functions and loops.** Function declarations, function expressions and arrow functions assigned to names, object properties and method shorthand are located with their body spans. So are `for`, `for...in`, `for...of`, `while`, `do...while` and callbacks passed to `forEach`, `map`, `filter`, `every`, `some`, `reduce`, `reduceRight`, `find`, `findIndex`, `flatMap` and `each`.
5. **Pricing.** Each governed call found in a function is priced from `costs.json` and tagged with its loop depth: 0 is fixed, 1 is per iteration, 2 or more is nested. A loop that walks the pages of one search is a page loop: calls directly inside it are counted per page.
6. **Propagation.** Starting from each entry point in the returned object, costs flow through calls to local functions and to modules found inside the scanned folder. A call inside a loop adds the callee's costs at that loop depth. A local function is found by name and scope: a helper declared inside one function is only visible there, so two inner helpers with the same name in different entry points stay apart.
7. **Cross-check.** Every priced call in a script file that no entry point reached is listed under "Governed calls not reached from an entry point", and the entry points of that file become WARN. The same check runs on each library module that was followed, measured from the functions it returns.

## Unknowns and how to resolve them

| Report label | What happened | What to do |
|---|---|---|
| ASSUMED transaction rate | The `type` of a record call is a variable or expression, or the type id is not in the bundled lists | Read the code and find the real type. Replace the variable with a literal or a file-level constant, or add the id to `record_classes` in `costs.json`. Rerun. |
| ASSUMED on `Record.save` | `.save()` is called on something the tool cannot tie to a `load`, `create`, `copy` or `transform` | Usually a record passed in as a parameter. Work out its type and correct the units by hand, or load and save in the same function. |
| ASSUMED highest task rate | `task.create` was called without a readable `taskType` | Read the task type and look up the units in `references/unit-costs.md`. |
| ASSUMED module call | A parameter or local variable has the same name as a module alias, and a call in the cost table (`record.load`) is made through that name | Rename the parameter or variable so it no longer hides the module, then rerun. |
| ASSUMED query rate | `runPaged()` is called on something the tool cannot tie to a search or a query | A search costs 5, a query, SuiteQL or dataset costs 10. Correct the figure by hand if it is a search. |
| ASSUMED page size | A loop walks pages, and the page size is a variable the tool cannot read, or the paged data arrived as a parameter | Write `pageSize` as a number or a constant declared once, or work out pages = rows / page size yourself. |
| unresolved cross-file call, units not counted | A function from a custom module was called and the module was not followed: the file is not in the scanned folder, the path is a bundle, SuiteApp or `@NAmdConfig` name, or the function is not in the returned object | Scan the folder that contains both files. If the module is a pure utility with no N/ calls, pass `--ignore-module` with the dependency string exactly as written in `define`. Otherwise open the module and add its units by hand. |
| NOT IN THE COST TABLE, units not counted | A call into an N/ module that `costs.json` neither prices nor lists under `free_modules` | Look the call up in the SuiteScript 2.1 API Governance help topic. Add it under `calls`, or add the module to `free_modules`, as described in `references/unit-costs.md`. |
| governed call not reached from an entry point | The call is in the file, but the tool found no path to it: a class method, a function picked from an object at run time (`handlers[method](context)`), a callback passed by name, code at module level, a returned function that is not an entry point, or a helper nothing calls | Read the code. If an entry point really runs the call, add its units by hand, at the loop depth you find. If nothing runs it, the WARN stays until the dead code is removed. |
| recursive call | A function calls itself, directly or through another function | Units are counted for one pass only. Work out the recursion depth yourself. |
| helper chain longer than 150 calls | Helpers call helpers more than 150 deep | Units below that point are not counted. Read the tail of the chain by hand. |
| nested | A governed call sits inside two or more loop levels | The report counts it once for each outer pass. The real cost is closer to units x outer count x inner count. Work out both counts and multiply. |
| skipped: could not be analysed | One file made the analyzer fail | The other files are still reported and the run is WARN. Check that file by hand. |

Any of these makes the verdict WARN at best. The estimate is incomplete in those places, and the report says where.

## What the estimate assumes

- **Every loop runs `--assume-rows` times.** One number stands for the line count, the result count and every other loop bound. If a script has a loop over 400 lines and another over 12 addresses, the tool uses the same figure for both. Use the largest and treat the result as an upper estimate for the smaller loops.
- **Every branch runs.** A governed call inside `if (auditId) {...}` is counted as if the condition is always true. A call in the `else` branch is counted too, so `if/else` with a governed call on each side is counted twice. This leans the estimate high.
- **`break`, `return` and `continue` are ignored, with one exception.** A loop that exits early is still counted in full. The exception is the remaining-usage guard: in `if (script.getRemainingUsage() < 200) { reschedule(i); break; }` the calls inside the block count once, as fixed, because they run when the loop gives up and not on every pass. The condition has to read `getRemainingUsage`, directly or through a variable assigned from it, and the block has to end in `break` or `return`. A `return` inside a `forEach` callback does not leave the loop and is not treated as a guard. The report names every loop that reads `getRemainingUsage` on a "Usage guard" line.
- **The `for` init clause runs once.** `for (var rs = search...; ...)` prices the init as fixed. The condition and update clauses, and a `while` condition, are priced on every pass.
- **One call to `each` or `getRange` is 10 units whatever the result count.** That matches the help topic.
- **A page loop runs once for each page, not once for each row.** A loop is a page loop when it walks `x.pageRanges`, or when it calls `fetch` or a moving `getRange` on paged data or a result set that was made outside the loop. Calls directly inside it are counted per page: pages = assumed rows / page size, rounded up. A row loop inside the page loop (`page.data.forEach`) is counted per iteration, because all pages together hold the assumed rows. A page loop inside a row loop is nested. Any other governed call you put directly in a page loop is also counted per page, so the tool trusts that such a loop really pages.
- **A search made inside a loop is a search for every row.** `fetch` or `getRange` on it stays per iteration.
- **Try and catch blocks are plain code.** A retry loop written as recursion or `while (true)` is not understood as a retry.

## What it does not see

- **Dynamic record types.** `record.load({ type: rec.type })` is priced at the transaction rate. See ASSUMED above.
- **Cross-file helpers outside the scanned folder**, modules resolved through `@NAmdConfig` path mappings, and bundle or SuiteApp modules (`/SuiteBundles/...`, `/SuiteApps/...`, `/.bundle/...`). Two forms are followed: a relative path (`./lib/util`), and an absolute `/SuiteScripts/...` path whose whole remainder exists inside the scanned folder. A module is never matched to a local file just because the file names are equal. Everything else is an UNRESOLVED row. Rows from another file show `file:line` in the Line column.
- **Callbacks passed as variables.** `rows.forEach(processRow)` is followed when `processRow` is a function in the same file. A callback stored on an object, passed through another function, or handed to `.then(handler)` by name is not followed. Its governed calls are listed as not reached.
- **Functions stored on objects** are followed only when called as `this.name(...)`, as `holder.name(...)` where `holder = { name: function ... }` is in the same file, or when returned as an entry point. A class method called on an instance (`new Worker().run(ids)`) and a function picked at run time (`handlers[method](context)`) are not followed. Their governed calls are listed as not reached.
- **Names that hide a module.** In `(record) => record.save()` the parameter hides the N/record alias. The tool sees that for parameters, for `var`, `let` and `const` declarations and for `for (const record of ...)`. The save is priced at the transaction rate and marked ASSUMED. A `catch (record)` clause and a function named like the alias are not seen.
- **Receivers the tool cannot identify.** `x.submit()`, `x.each()`, `x.getRange()` and `x.fetch()` are not priced when `x` is a parameter or comes from another file. `x.run()` is priced only for a query, or when the result is read with `asMappedResults`, `results` or `iterator`.
- **Module members reached in other ways.** A member taken out of a module is followed when the whole pattern is one plain object pattern: `const { load } = record`. Nested patterns, a member assigned later (`var load; load = record.load;`), a module passed to another function as an argument, and `record['load'](...)` are not seen, and calls made that way are not priced and not listed.
- **Result sets passed as parameters.** `.each` and `.getRange` are priced only when the receiver chain contains `.run(` or the variable was assigned from such a chain in a visible scope.
- **Code inside template literal placeholders.** A governed call inside a template placeholder is blanked with the rest of the template.
- **Module-level code.** Calls outside any function, which run when the module loads, are not attributed to an entry point. They are listed as not reached.
- **Library modules nobody scanned calls.** The not-reached check covers script files and the library modules an entry point reached. A library that no scanned entry point uses gets a note and no budget.
- **Other scripts.** A `record.save` in your script can trigger User Event scripts and workflows on that record. Their usage counts against their own limits and is not part of this estimate. Their run time still adds to yours. Confirm both with the logging in `references/verify-in-account.md`.
- **Governed methods on untracked objects**, listed in `references/unit-costs.md`, such as `Cache.get` and the N/sftp connection calls. They count as zero and raise no warning.
- **N/ modules outside the cost table.** A call into an N/ module that `costs.json` does not know is flagged NOT IN TABLE and not priced.
- **Time, instruction count and concurrency limits.** Only usage units are estimated.
- **SuiteScript 1.0.** Files without a `define` or `require` module are skipped with a note. `nlapi` calls are never priced.
- **Minified or bundled files.** Files ending in `.min.js`, anything under `node_modules` and files over 2 MB are skipped.
- **Encodings.** Files are read as UTF-8. A UTF-16 file is detected, decoded and analysed, with a note in the report.

## Pattern findings are heuristics

| Finding | Rule as implemented | Can be wrong when |
|---|---|---|
| GOV001 | `x = record.load(...)` at loop depth 1 or more, and every later use of `x` in that function is `x.getValue(...)` or `x.getText(...)` | The record is also used through another name, or the field cannot be read by a search |
| GOV002 | `x = record.load(...)`, then only `setValue` or `setText` (1 to 3 calls) and `save` on `x` | A field written is not inline editable, or the save relies on sourcing that `submitFields` skips |
| GOV003 | `search.create`, `search.load`, `query.runSuiteQL`, `.runPaged(` or a `.run()` that feeds `each` or `getRange`, inside a loop. One finding for one search, also when it is assigned to a variable and run on the next line | The search really must differ on every pass and cannot be merged into one |
| GOV004 | An N/http, N/https or N/https/clientCertificate request inside a loop | The remote API has no batch endpoint |
| GOV005 | In a Scheduled script, an outermost loop with governed calls and no `getRemainingUsage` anywhere inside it or in the functions it calls. A page loop counts too | The loop is bounded by a small constant |
| GOV006 | `ResultSet.each` when `--assume-rows` is above 4,000; a `getRange` outside any loop when `--assume-rows` is above 1,000; a `getRange` with literal bounds more than 1,000 apart | The search is known to return few rows. The tool cannot know result counts, so it uses the figure you gave. |

A finding does not change the verdict. The verdict comes from the unit budget and the unknowns.

## When to distrust a PASS

- The script calls a module the scan did not include and you used `--ignore-module` to silence it.
- The file reaches a module in a way the tool does not read: `record['load'](...)`, a member assigned to a variable after its declaration, or a module handed to another function as an argument. Those calls are not seen at all, so they are not even listed as not reached.
- A governed method on an untracked object does the heavy work, for example N/sftp transfers or N/cache reads in a loop.
- `--assume-rows` was left at the default and nobody knows the production worst case.

In each of those cases, confirm with the logging in `references/verify-in-account.md` before calling the script safe.
