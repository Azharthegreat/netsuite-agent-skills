# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_4243798608.html : N/error Module (members, SuiteScriptError properties name, message, id, stack, cause, type, notifyOff; server scripts only; the module does not throw)
- section_4243803203.html : error.create(options) (name and message required strings, notifyOff optional boolean default false, emails the Unhandled Errors subtab list when false, SSS_MISSING_REQD_ARGUMENT, WRONG_PARAMETER_TYPE, governance none)
- section_0227032340.html : N/error Module Script Samples
- section_4574548135.html : N/log Module (levels and what each shows, title 99 characters, details truncated at 3,999, 60-minute volume limit, client scripts on forms ignore log)
- section_N3352137.html : Governance on Script Logging (100,000 N/log calls per 60 minutes across all scripts, automatic Log Level increase, retention, 5 million log limit per database instance)
- chapter_N2997347.html : Setting Script Execution Log Levels
- section_157072844224.html : SuiteScript 2.1 API Governance (log methods have no listed unit cost)
- section_1499299768.html : Map/Reduce Script Error Handling (uncaught error in getInputData goes to summarize, in map or reduce ends the invocation and continues)
- section_1517279521.html : retryCount (0 to 3) and exitOnError (default false)
- article_0901033444.html : Map/Reduce Script Code Samples (summarize error handling with inputSummary.error and the stage errors iterators)
- section_4634920277.html : SuiteScript 2.x RESTlet Error Handling (200 for caught errors, 400 for uncaught runtime errors, error body format for JSON, XML and text)
- section_4407992070.html : beforeSubmit(context) (runs before any write operation)
- section_4103738686.html : Before Record Submit Trigger, section_4103739018.html : After Record Submit Trigger (workflow triggers, used for the contrast between before and after)
- section_N3536574.html : SOAP Web Services Warnings, Errors, and Faults, section_4568642498.html : General Import Errors (an afterSubmit failure leaves the record created or updated)
- section_4375937190.html : Viewing a List of Script Execution Logs, section_4375896105.html : Using the Script Execution Log Subtab
- section_4460460309.html : Bundle Installation Script Type (failure stops the install, Installation Error code followed by the script's message)

## Not verified

- What message a user sees on the form when a User Event `beforeSubmit` throws. Oracle's pages used do not give the wording.
- Behaviour of Mass Update `each` and Workflow Action `onAction` when they throw. Not described in the pages used.
- Whether log calls filtered out by the deployment's log level count toward the 100,000 per 60 minutes. Oracle's example implies they do, the page does not say so.
- Retention: the governance page says system error logs are purged after 60 days and user logs after 30 days, and elsewhere says script execution logs are stored for up to 30 days. The two statements conflict.
- The exact threshold that triggers an automatic log level increase.
- Maximum message length for `error.create` messages.
- Which script types email the Unhandled Errors list for an uncaught error that was not created with `error.create`.
- The full list of `error.Type` values. Read the enum page for your release.
- Pages for `beforeSubmit`, the workflow triggers, SOAP web services and General Import Errors were read through search excerpts, not in full. Re-read them before quoting.
