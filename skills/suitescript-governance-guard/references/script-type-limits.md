# Script type limits

These are the limits shipped in `scripts/limits.json`, last checked on **2026-11-13**. Verify each one against the current **Script Type Usage Unit Limits** help topic, and the Map/Reduce stages against **Map/Reduce Governance**, before you rely on it. Exceeding a limit throws `SSS_USAGE_LIMIT_EXCEEDED`.

## Limits by script type

| @NScriptType | Entry points the tool budgets | Limit (units) | Verify against |
|---|---|---:|---|
| ClientScript | pageInit, fieldChanged, postSourcing, sublistChanged, lineInit, validateField, validateLine, validateInsert, validateDelete, saveRecord, localizationContextEnter, localizationContextExit | 1,000 | Script Type Usage Unit Limits |
| UserEventScript | beforeLoad, beforeSubmit, afterSubmit | 1,000 | Script Type Usage Unit Limits |
| Suitelet | onRequest | 1,000 | Script Type Usage Unit Limits |
| Portlet | render | 1,000 | Script Type Usage Unit Limits |
| WorkflowActionScript | onAction | 1,000 | Script Type Usage Unit Limits |
| MassUpdateScript | each | 1,000 | Script Type Usage Unit Limits |
| Restlet | get, post, put, delete | 5,000 | Script Type Usage Unit Limits |
| ScheduledScript | execute | 10,000 | Script Type Usage Unit Limits |
| BundleInstallationScript | beforeInstall, afterInstall, beforeUpdate, afterUpdate, beforeUninstall | 10,000 | Script Type Usage Unit Limits |
| SDFInstallationScript | run | 10,000 | Script Type Usage Unit Limits |

## Map/Reduce stages

A Map/Reduce script has no limit for the whole run. Each function invocation has its own hard limit, so the tool budgets every stage separately.

| @NScriptType | Stage | Limit per invocation (units) | Verify against |
|---|---|---:|---|
| MapReduceScript | getInputData | 10,000 | Map/Reduce Governance, hard limits |
| MapReduceScript | map | 1,000 | Map/Reduce Governance, hard limits |
| MapReduceScript | reduce | 5,000 | Map/Reduce Governance, hard limits |
| MapReduceScript | summarize | 10,000 | Map/Reduce Governance, hard limits |

How to read a Map/Reduce row in the report:

- `map` runs once for each key and value pair from the input, with a fresh 1,000 units each time. A load and a save in `map` is fine however many records the input returns. A loop inside `map` is what can hurt.
- `reduce` runs once for each key. `context.values` can be long, so a loop over it with a governed call inside is the usual risk. The `--assume-rows` figure stands for the longest list of values under one key.
- Map and reduce jobs also have a soft limit of 10,000 units for each job. When a job passes it, the system ends the job after the current invocation and starts a new one in its place. This is yielding. It is automatic and is not something the estimate needs to cover.
- Stage functions also have time and instruction limits. The tool does not estimate those.

## What "limit" means for the other types

- **User Event**: the tool budgets `beforeLoad`, `beforeSubmit` and `afterSubmit` separately, each against 1,000. If your account shows usage carrying over between them, treat the three rows as one budget and add them up. Confirm with the logging in `references/verify-in-account.md`.
- **Client**: the help topic describes the 1,000 units as metered for each script, not shared between the client scripts on a form. The tool budgets each entry point alone. Verify how usage resets between entry point calls in your account before relying on a client script row that is close to the limit.
- **Mass Update**: the help topic states the 1,000 units as applying to each record or each execution of the script. The tool treats `each` as one execution.
- **RESTlet**: 5,000 units for each request handled.
- **Scheduled**: 10,000 units for one execution, with no automatic yielding. A Scheduled script that needs more has to check remaining usage and reschedule itself, or become a Map/Reduce script. See `references/fix-patterns.md`.
- **Workflow Action**: the 1,000 units cover all custom actions in one workflow state combined, so a script that uses most of it leaves little for the other actions.

## Script types that are not in the table

The help topic also lists Custom Tool and Event Subscriber scripts at 1,000 units, custom plug-ins at 10,000, core plug-ins with limits that vary, SSP application scripts at 1,000 and the Script Debugger at 1,000. They are not in `limits.json`, because the tool has not been tested on their entry point shapes. A file with an `@NScriptType` the table does not know is still analysed: the units are counted, the limit shows as unknown and the verdict is WARN.

To add one, append a row to `limits` in `limits.json`:

```json
{
  "script_type": "ExampleScriptType",
  "label": "Example type",
  "entry_points": ["run"],
  "units": 1000,
  "source": "Name of the help topic you read the limit from",
  "checked": "2026-11-13"
}
```

Every row needs `script_type`, `entry_points`, `units`, `source` and `checked`. The script exits with code 3 if one is missing. The `script_type` value is matched against `@NScriptType` without regard to case. The row above shows the format only: take the type name, the entry point names and the limit from the help topic for the script type you are adding.

## Result caps and the default page size

These are row counts, not unit limits. They sit in `limits.json` under `result_caps`.

| Key | Rows | Used for | Verify against |
|---|---:|---|---|
| `ResultSet.each` | 4,000 results for one call | GOV006 | N/search help, ResultSet.each(callback) |
| `ResultSet.getRange` | 1,000 results for one call | GOV006, and the rows for each pass of a `getRange` paging loop when the step cannot be read | N/search help, ResultSet.getRange(options) |
| `PagedData.defaultPageSize` | 50 rows to a page | Pages of a `runPaged` call that gives no `pageSize` | N/search help, Search.runPaged(options) |

A script that walks results with `each` stops quietly at the cap. No error is thrown, the remaining rows are never seen. GOV006 is raised when `--assume-rows` is above a cap, or when a `getRange` call asks for more than 1,000 rows with literal `start` and `end` values. For `Search.runPaged`, the N/search help gives a page size between 5 and 1,000 (default 50) and a maximum of 1,000 pages; verify those against the current help as well.

## Limits that are not about units

Units are one of several governors. A script can stay under its unit limit and still fail with `SSS_TIME_LIMIT_EXCEEDED` or `SSS_INSTRUCTION_COUNT_EXCEEDED`, or run into concurrency limits on RESTlets and web services. None of those are estimated here. A loop with an HTTP request in it (GOV004) is the common way to meet the time limit first.
