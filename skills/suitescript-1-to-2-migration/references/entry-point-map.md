# Entry point map: 1.0 script types to 2.1

From Oracle's "Differences Between SuiteScript 1.0 and SuiteScript 2.x Script Types" pages. In 1.0, the script type and function names were set on the script record. In 2.1 the header tag `@NScriptType` names the type, and the file returns an object that maps entry point names to functions. Most 2.1 entry points receive one context object instead of separate arguments.

| Script type (`@NScriptType`) | 1.0 | 2.1 entry points | Notes |
|---|---|---|---|
| User Event (`UserEventScript`) | one function per trigger, `type` as an argument | `beforeLoad`, `beforeSubmit`, `afterSubmit`, each `(context)` | `type` becomes `context.type`, compare with `context.UserEventType`. `form` and `request` become `context.form` and `context.request` (`request` is set only for browser requests in `beforeLoad`). `nlapiGetNewRecord()` becomes `context.newRecord`. `nlapiGetOldRecord()` becomes `context.oldRecord` (beforeSubmit and afterSubmit only). |
| Client (`ClientScript`) | `pageInit`, `fieldChanged`, `validateField`, `recalc`, and others | `pageInit`, `fieldChanged`, `validateField`, `sublistChanged`, and the other client entry points | `recalc` becomes `sublistChanged`. In `pageInit`, `type` becomes `mode`. In `fieldChanged` and `validateField`, `type` becomes `sublistId`, `name` becomes `fieldId`, `linenum` becomes `line`. Every context gets `currentRecord`. Sublist `linenum` was 1-based, `line` is 0-based. |
| Scheduled (`ScheduledScript`) | function with a `type` argument | `execute(context)` | `context.type` carries the invocation type. Schedule with `task.create` and submit. No recovery points and no yield: a restarted script begins again. |
| Mass Update (`MassUpdateScript`) | function with `rec_type` and `rec_id` | `each(params)` | `params.type` and `params.id` replace `rec_type` and `rec_id`. See `mass-update-script-builder`. |
| Suitelet (`Suitelet`) | function with `request`, `response` | `onRequest(context)` | `context.request`, `context.response`. `setScript` becomes the form's `clientScriptFileId` or `clientScriptModulePath`. |
| Portlet (`Portlet`) | function with the portlet object and column | `render(params)` | `params.portlet`, `params.column`. `setRefreshInterval` is removed. |
| Workflow Action (`WorkflowActionScript`) | a function (1.0 arguments `id`, `form`, `type`) | `onAction(context)` | `context.workflowId`, `context.form`, `context.type`, plus `context.newRecord` and `context.oldRecord`. See `workflow-action-script-builder`. |
| Bundle Installation (`BundleInstallationScript`) | bundle installation event functions | `beforeInstall`, `afterInstall`, `beforeUpdate`, `afterUpdate`, `beforeUninstall`, each `(params)` | 1.0 passed `toversion` and `fromversion`. In 2.1 the install entry points and `beforeUninstall` get `params.version`, update entry points get `params.fromVersion` and `params.toVersion`. See `bundle-installation-script`. |
| RESTlet (`Restlet`) | functions named on the script record per HTTP method | `get`, `post`, `put`, `delete` | Return type and `post` string handling differ in 2.1 (no implicit stringify). Test each method with a representative request. See `restlet-api-designer`. |
| Map/Reduce (`MapReduceScript`) | no 1.0 equivalent | `getInputData`, `map`, `reduce`, `summarize` | Use it to replace scheduled scripts that depended on recovery points. See `suitescript-mapreduce-builder`. |
| SDF Installation (`SDFInstallationScript`) | no 1.0 equivalent | `run(scriptContext)` | `fromVersion` is `null` on a new installation. |

## Not verified

The RESTlet row's 1.0 side and the full list of client entry points are from general knowledge plus Oracle's partial table. Oracle's RESTlet and client pages are the authority.
