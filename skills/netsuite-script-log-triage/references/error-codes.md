# Error codes the triage script recognises

Source column: **Oracle** means an Oracle NetSuite Help Center page names the code. **Community** means
only forum posts or third-party write-ups name it, so check it in your own account before relying on the
wording. The list is not complete. The script reports any other `SSS_*` or `UPPER_CASE_CODE` it sees as
"not in the catalog".

## Governance and time limits

| Code | Source | Meaning | Usual fix |
|---|---|---|---|
| SSS_USAGE_LIMIT_EXCEEDED | Oracle | The script used more usage units than its script type allows, or a map/reduce function invocation reached its hard limit. Oracle's map/reduce governance page names this code for exceeding a stage's hard limits, and its table lists units, time and instructions together. | Move `record.load` and `search.create` out of loops. Prefer `search.lookupFields` and `record.submitFields` to load and save. Check `runtime.getCurrentScript().getRemainingUsage()`. Move bulk work to Map/Reduce. |
| SSS_TIME_LIMIT_EXCEEDED | Oracle | The execution ran longer than the cap for its script type. | Find the slow call. Split into batches or move to Map/Reduce. Staying under the unit limit does not help. |
| SSS_INSTRUCTION_COUNT_EXCEEDED | Oracle | Too many low-level instructions (SuiteScript 1.0, 2.0 and 2.x scripts). | Check that every loop can finish. Reduce nested loops. |
| SSS_STATEMENT_COUNT_EXCEEDED | Oracle | Too many JavaScript statements (SuiteScript 2.1 scripts). | Same as above. |
| PERSISTED_DATA_LIMIT_FOR_MAPREDUCE_SCRIPT_EXCEEDED | Oracle | Map/Reduce holds more than 200 MB of persisted key/value data. | Write less per key, shorten values, or split the job. |
| KEY_LENGTH_IS_OVER_3000_BYTES | Oracle | A `context.write` key is longer than 3,000 characters. | Use a short key and put the data in the value. |
| VALUE_LENGTH_IS_OVER_10_MB | Oracle | A `context.write` value is larger than 10 MB. | Write ids and reload data in the next stage. |
| SSS_REQUEST_LIMIT_EXCEEDED | Community | Account concurrency is full. Seen on RESTlets and web services. | Stagger or throttle callers. Lower per-integration concurrency. Ask about SuiteCloud Plus licenses. |
| SS_EXCESSIVE_MEMORY_FOOTPRINT | Community | Too much data held in memory. | Smaller batches. Release large arrays. |

### Limits to compare against (from Oracle's Script Type Usage Unit Limits and Script Execution Time Limits pages)

| Script type | Usage units | Time limit (seconds) |
|---|---:|---:|
| Client | 1,000 | 300 |
| User event | 1,000 | 300 |
| Suitelet | 1,000 | 300 |
| RESTlet | 5,000 | 300 |
| Workflow action | 1,000 | 300 |
| Mass update | 1,000 | 300 |
| Portlet | 1,000 | 300 |
| Scheduled | 10,000 | 3,600 |
| Map/Reduce, getInputData | 10,000 per invocation | 3,600 |
| Map/Reduce, map | 1,000 per invocation | 300 |
| Map/Reduce, reduce | 5,000 per invocation | 900 |
| Map/Reduce, summarize | 10,000 per invocation | 3,600 |

## Search and record errors

| Code | Source | Meaning | Usual fix |
|---|---|---|---|
| SSS_INVALID_SRCH_SETTING | Oracle | Unknown search parameter name. | Check option names passed to `search.create` or `runPaged`. |
| SSS_INVALID_SRCH_SETTING_VALUE | Oracle | Unsupported value for a search parameter. | Check option values. |
| INVALID_SEARCH_FILTER_EXPR | Community | Invalid field id, operator or value in a filter. | Confirm the field exists on the record and the join is valid. |
| RCRD_HAS_BEEN_CHANGED | Community | Record changed between load and save. Oracle's help does not define it. | Reload and retry, or use `record.submitFields`. Look for a second script on the record. |
| INVALID_KEY_OR_REF | Community | A reference holds an invalid id, for example an item that does not belong to the transaction's subsidiary. | Check the id exists, is active and is allowed on that record. |
| INVALID_FLD_VALUE | Community | Wrong type or a value not in the list. | Booleans for checkboxes, Date objects for dates, valid list ids. |
| SSS_MISSING_REQD_ARGUMENT | Community | A required argument was null or empty. | Validate inputs, pass every required option. |
| SSS_INVALID_API_USAGE | Community | An API was used in a disallowed way, for example `getText` right after `setValue`. | Use `getValue` on fields the script just set. |

## Platform, permission and feature errors

| Code | Source | Meaning | Usual fix |
|---|---|---|---|
| UNEXPECTED_ERROR | Community | Catch-all platform error with little detail. Reported for invalid SuiteQL syntax and for failures outside the script's own try/catch. | Wrap the entry point in try/catch and log the error object. Reproduce in sandbox. Open a support case with the error id from the details if it persists. |
| YOU_DO_NOT_HAVE_PERMISSIONS | Community | The running role lacks access. | Change the deployment's run-as role or grant the permission. |
| INSUFFICIENT_PERMISSION | Community | Permission violation for the running role. | Grant the permission named in the message. |
| FEATURE_DISABLED | Community | The feature or module is not enabled. | Enable it or remove the dependency. |

## JavaScript errors (not NetSuite codes)

`TypeError`, `ReferenceError`, `SyntaxError` and `RangeError` appear when a script throws a plain
JavaScript error. The stack in the log details shows the file and line.

## Logging limits that affect what you can export

From Oracle's "Governance on Script Logging" and "Viewing a List of Script Execution Logs" pages:

- The Script Execution Logs page shows logs for 30 days.
- A company can make up to 100,000 `N/log` calls across all scripts within a 60-minute period. When a
  script logs too much, NetSuite raises its log level, and `log.debug` lines are then not stored.
- Downloads from the page may be limited to 10,000 entries.
- Log levels named in the help are Debug, Audit, Error and Emergency.
