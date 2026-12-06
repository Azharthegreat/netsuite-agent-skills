# Behaviour differences that change results

Each row is a place where a correct rename still gives a different result. Sources are listed in `sources.md`.

## Indexes and call shape

| Topic | 1.0 | 2.1 |
|---|---|---|
| Sublist and line index | starts at 1 | starts at 0 |
| Arguments | positional | one options object, parameter names can differ from 1.0 |
| Enums | string literals | plain objects with read-only string values, such as `record.Type.SALES_ORDER`, `runtime.Permission`, `error.Type` |
| Modules | global functions | `define(['N/record', ...])`, a few globals such as `log` need no import |
| Reserved globals | none | `log` and `util` are reserved. A 1.0 variable named `log` or `util` on a record where a 2.1 script also runs causes an error. |
| Subrecords | create, edit, view, cancel, commit | one method creates or loads a subrecord, no explicit save, saved with the parent. Address subrecords need the subrecord methods. |

## Record values and mode

| Topic | Behaviour |
|---|---|
| Date fields | `Record.getValue` returns a `Date` object for date and date-time fields. Use `Record.getText` for a string. A `Date` turned into a string implicitly uses the browser's time zone setting. |
| Multi-select fields | `Record.getValue` returns an array. |
| Search results | `Result.getValue` returns strings. Multi-select columns come back as a comma-separated list. |
| `search.lookupFields` | select and multi-select values come back as arrays of `{ value, text }`. |
| Default mode | `record.create`, `copy`, `load` and `transform` start in standard mode. |
| Standard mode | sourcing, calculation and validation are deferred to `save()`. Field order rarely matters. `Record.getText` is limited: allowed for a field after `setText` on it, and for a loaded or copied record on any field you have not changed with `setValue`. |
| Dynamic mode (`isDynamic: true`) | like the UI. Order matters (Customer before Terms on an invoice). Needed for `selectNewLine`, `setCurrentSublistValue`, `commitLine`. `getText` is unrestricted. |
| User Event contexts | `context.newRecord` and `context.oldRecord` are always standard mode. `getText` in the wrong order can throw `SSS_INVALID_API_USAGE`. |
| Mode check | `Record.isDynamic`, `CurrentRecord.isDynamic`. |

## Search

| Topic | Behaviour |
|---|---|
| Standard `N/search` search | 1,000 records |
| Saved search via `search.load`, `run()`, `ResultSet.each` | up to 4,000 results |
| `ResultSet.getRange` | 1,000 rows per call by index (`start` inclusive, `end` exclusive) |
| `Search.runPaged` | page size 5 to 1,000 (default 50). Define a unique sort order. Up to 1,000 pages. 5 units. |
| Text column in results | 4,000 bytes |
| Governance | `search.create` and `Search.run()` cost nothing, `ResultSet.each` and `getRange` cost 10 per call, `runPaged` 5, `search.load` 5, `lookupFields` 1 |

## Scheduling and yielding

- `nlapiScheduleScript` becomes `task.create(...).submit()`.
- `nlapiYieldScript` and `nlapiSetRecoveryPoint` have no equivalent. A restarted 2.1 scheduled script starts over. Use Map/Reduce for long jobs.

## 2.1 runtime (also applies to 2.0 to 2.1)

Oracle lists these behaviour changes: reserved words as identifiers, strict mode (an undeclared variable assignment throws a ReferenceError), Error object properties, invalid JSON parsing, reassigning a `const`, the `for each...in` statement, `toLocaleDateString()` formats, conditional catch blocks, `toSource()`, trailing zeros in decimals, `parseInt()`, promises in server scripts, RESTlet `post` string handling and RESTlet return type.

Client scripts run on the browser's ECMAScript level. Oracle notes some 2.1 features are not fully supported in client scripts (subrecords), that a client script deployed to All Records may need ES5.1 syntax, and that 2.1 client scripts are not currently supported in the Scriptable Cart.

## Logging

`nlapiLogExecution(type, title, details)` becomes `log.debug`, `log.audit`, `log.error` or `log.emergency` with `{ title, details }`. Title is limited to 99 characters, details are truncated at 3,999 characters. Client scripts attached to a form ignore `log.*`, use `console.log` there.

## Not verified

- Whether every difference in Oracle's 2.1 behaviour list can affect your scripts. Test the ones your code touches: search the file for `for each`, `toLocaleDateString`, `parseInt`, `toSource`, `const` reassignment and undeclared variables.
