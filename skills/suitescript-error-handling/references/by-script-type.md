# Error handling by script type

"Documented" means a statement on an Oracle page listed in `sources.md`. "Verify" means Oracle's pages used do not describe it, so run one deliberate failure in sandbox and record what you see.

| Script type | Where to throw | What happens on an uncaught error | Catch pattern | Status |
|---|---|---|---|---|
| User Event `beforeSubmit` | Validation, before the write | The save does not happen. Oracle describes `beforeSubmit` as running before any write operation. The user sees an error message. | Throw `error.create` with `notifyOff: true` for expected rule violations. Do not catch unexpected errors. | Save blocked: documented. Exact message wording: verify. |
| User Event `afterSubmit` | Never for validation | The record is already saved. Oracle's web services and CSV import topics show an afterSubmit failure leaves the record created or updated. | Catch, log with record id, queue a retry (a scheduled or Map/Reduce script), or throw only if the owner must be told. | Documented in import and web services topics, UI wording: verify. |
| User Event `beforeLoad` | Rarely | Page may not open. | Catch, log, show the page without the extra UI. | Verify. |
| Client script `validate*`, `saveRecord` | At the field or save | Return `false` to stop the action, after telling the user. `error.create` is for server scripts only. | `try { ... } catch (e) { dialog.alert(...); return false; }` (N/ui/dialog is a client-side module). | `error.create` server-only: documented. The rest: verify. |
| Suitelet `onRequest` | At the top of the handler | An error page is shown to the user, and the Unhandled Errors list is emailed unless `notifyOff` is true. | Catch, log, write a friendly message to `context.response`. | Email behaviour: documented for `notifyOff`. Page text: verify. |
| Scheduled `execute` | Per record | The run ends. | Catch per record, count failures, log each, throw `error.create` after the loop if the count is above zero. | Verify the owner notification in your account. |
| Map/Reduce | In `map` or `reduce` | `getInputData` error: goes to `summarize`, no restart. `map` or `reduce` error: the invocation ends and the job moves to other key-value pairs (unless `retryCount` or `exitOnError`). | Do not swallow errors in `map` or `reduce`. Read them in `summarize`. | Documented. |
| RESTlet | Entry point | Uncaught runtime errors return HTTP 400. A caught error returns 200, so the body must say it failed. | Wrap, return `{ error: { code, message } }`. | Documented. |
| Mass Update `each` | Per record | Not documented. | Catch, log type and id, and choose whether to rethrow after a sandbox test. | Verify. |
| Workflow Action `onAction` | At the start for bad input | Not documented. | Catch, log, return a value the workflow can branch on (such as 0). | Verify. |
| Bundle Installation | `before*` entry points | The install, update or uninstall stops. The installer gets an Installation Error code followed by your message. | `throw error.create(...)` with a message the admin can act on. | Documented. Message format: verify. |
| Portlet, Plug-ins | Handler | Verify. | Catch, log, render an empty state. | Verify. |

## What each audience sees

| Audience | Sees | Controlled by |
|---|---|---|
| End user at a form | an error message from a thrown error in `beforeSubmit`, a message you display in a client script | the `message` property, the script type |
| Integration caller | RESTlet body and status code | your error envelope, HTTP 200 vs 400 |
| Script owner and others on the Unhandled Errors subtab | email when an error is thrown and `notifyOff` is false | `notifyOff`, the list on the script record |
| Developer | Execution Log on the deployment: error name and message in the Details column | log level, the volume limit |

## Execution Log
- Customization > Scripting > Script Execution Logs lists logs for 30 days.
- The deployment's Execution Log subtab and the Server Script Log search share a 5 million per database instance limit.
- Raise the deployment's log level to Debug for a test, lower it to Error or Audit after.

## Not verified

Everything marked "verify" above. Oracle's pages used do not describe the user-facing wording for any script type, nor what a Mass Update or Workflow Action failure does to the run.
