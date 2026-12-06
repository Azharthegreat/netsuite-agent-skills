---
name: user-event-not-firing-triage
description: Ordered diagnosis for "my User Event script did not run" or "my Client script does not fire". Walks deployment status and audience, Applies To, Event Type, Context Filtering, the way the record was saved (UI, inline edit, CSV import, web services, another script), log level and the Execution Log, then returns a findings table. Use when a User Event, Client script, or workflow trigger works for one user or one path and not another.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# User Event / Client Script Not Firing: Triage

"It did not run" has about a dozen causes and most are settings, not code. Developers often rewrite the script when the deployment was in Testing, the role was missing from the Audience, or the record came in through a CSV import with scripts switched off. This skill checks the cheap, common causes first and proves each one with evidence before suggesting a fix.

## When to use
- A User Event script runs for you but not for another user, an integration, an import or a scheduled job.
- A Client script works in one form or role and not another.
- A script ran yesterday and stopped after a deployment or role change.
- `afterSubmit` is silent but `beforeSubmit` runs, or the reverse.

## Workflow
Work through the checks in order. Record each as PASS, FAIL or NOT CHECKED in the findings table (`templates/triage-output-template.md`). Stop at the first FAIL that explains the symptom, but finish the checks that are free.

1. **Collect the facts.** Script type (User Event or Client), record type, how the record is saved in the failing case (UI, inline edit, CSV import, SOAP, REST, another script), who or which role, and the time of the last failing attempt. Ask for what is missing. Do not guess the save path.
2. **Script and file.** The script record exists, the file path is valid, the file declares `@NScriptType UserEventScript` or `ClientScript`, and the entry points you expect are returned from the module. A typo in a returned name means that entry point never runs.
3. **Deployment exists and is Deployed.** Open the Script Deployments. The Deployed box must be checked. Check there is a deployment for the record type you are saving.
4. **Status and Audience** (User Event and record-level Client scripts).
   - Testing: Oracle states only the script owner can execute it. Released: it runs for the audience.
   - No Audience entered: the script runs only for the owner, even when Released.
   - Audience logic: if you choose both roles and departments the user needs one of each; other combinations are OR. OneWorld adds a Subsidiaries field.
   - Run the failing user's actual role. An integration or a Suitelet-initiated save uses its own role.
5. **Applies To.** The record type on the deployment matches the record being saved. A custom transaction, a similar record, or a record whose form differs is a common mismatch. Check SuiteScript Supported Records for the type, since a few record types do not support User Events.
6. **Event Type on the deployment.** Event Type on a User Event deployment restricts the events and overrides those in the script file. Blank means the script runs on the events handled in the file. A deployment set to Create or Edit does not run on inline edit (`xedit`).
7. **Context Filtering.** On the deployment's Context Filtering subtab, the Execution Context list defaults to everything except Web Application and Web Store. A script does not run in an unselected context. Check the Localization Context too: it filters by the country of the active record. Log `runtime.executionContext` from the probe script to see which context the failing path really uses.
8. **How the record was saved.** Use `references/save-path-matrix.md`. The facts that matter most:
   - Inline edit arrives as `xedit` with only the edited fields in `newRecord`.
   - CSV import needs "Run Server SuiteScript and Trigger Workflows" ticked for that import.
   - SOAP web services need the Disable Server SuiteScript and Workflow Triggers preference to be off, and a request header can override it.
   - A User Event cannot be triggered by another User Event. Saves from scheduled, Map/Reduce, portlet and Suitelet scripts can trigger them.
9. **Code guards.** Search your own script for early returns: `if (context.type !== context.UserEventType.CREATE) return;`, a role check, or a `runtime.executionContext` check. Most "did not fire" reports are a guard that is correct for the UI and wrong for the failing path.
10. **Other scripts on the record.** Check the Scripted Records page for other deployments on the record and their order. An uncaught error in an earlier `beforeSubmit` stops the save, so `afterSubmit` never runs.
11. **Execution Log.** Open the Execution Log subtab on the Script Deployment page (default view shows today). Check the deployment Log Level. Debug shows everything, Audit hides debug, Error shows only errors. NetSuite raises the log level of a script that logs too much (the owner gets an email), which hides your `log.debug` lines. Logs are kept up to 30 days. Client scripts attached to a form ignore `log.*`; use `console.log` and read the browser console.
12. **Prove it with the probe.** If the cause is still unclear, add `templates/ue-probe.js` as a second User Event deployment on the same record in sandbox, set Log Level to Audit, repeat the failing save and read what was logged. Deploying the probe is a write: ask first.
13. **Report** the findings table and the one change that fixes it.

## Rules
- Check settings before reading code. Settings are faster to check and more often wrong.
- Never change a deployment (Status, Audience, Context, Event Type) in a live account without the user's say-so. Report the change and ask. Test in sandbox first.
- Never claim a script "does not fire" until the Execution Log, read at a suitable log level, shows no entry for the failing save.
- Client scripts only run in edit mode. A `pageInit` does not run when the page is only viewed; it runs when the user clicks Edit.
- Client scripts run in the browser. CSV imports, web services and server scripts never run them.
- Oracle's page on `record.submitFields` does not say whether User Events fire. Oracle defines `xedit` as inline editing that returns only the edited fields. Reports from the community say a `submitFields` save arrives as `xedit`. Treat that as likely and confirm with the probe script before telling the user.
- A User Event triggered by a script runs with the context of that script (Scheduled, Map/Reduce, Suitelet, and so on), so Context Filtering must include it.
- Asynchronous `afterSubmit` runs only during webstore checkout. If the script expects async, it will not.
- Message records created by inbound case capture run only `beforeLoad` and `afterSubmit`, never `beforeSubmit`.
- Attaching or detaching a child custom record triggers an `edit` event on the parent.
- Voiding a transaction has no `UserEventType`. `edit` scripts may fire but may behave differently. Check the memo and the voided flag.

## Output
A findings table followed by a verdict:

| # | Check | Where | Evidence | Result | Fix |
|---|---|---|---|---|---|

Then: root cause in one sentence, the smallest change that fixes it, what you did not check, and whether any change needs the user's approval.

## Example
Request: "Our afterSubmit UE on sales orders runs when users save in the UI, but orders pushed by the integration never trigger it."

Answer shape: ask which integration (SOAP, REST, CSV, script). Checks 3 to 6 PASS (deployed, Released, roles in Audience, Applies To sales order, Event Type blank). Check 7 FAIL: Context Filtering excludes REST Web Services. Check 8 notes the SOAP preference in case the integration is SOAP. Verdict: add the integration's context to the deployment (ask before changing), then confirm with the probe that `runtime.executionContext` for the integration is the one selected.
