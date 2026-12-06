---
name: suitelet-builder
description: Builds SuiteScript 2.1 Suitelets with N/ui/serverWidget forms, fields, sublists, buttons and an attached client script, with correct GET and POST handling, redirect after save, and the deployment choices (internal versus Available Without Login) and their security cost. Use when someone says "write a Suitelet", "Suitelet form", "custom page in NetSuite", "Suitelet button does nothing", "Suitelet POST loses sublist data", "external Suitelet URL", or "Available Without Login".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Suitelet builder

A Suitelet is one `onRequest` function that serves both the page and the form post. The usual faults are small and expensive: the button calls a function that was never attached, the sublist is read as one delimited string and only the first row survives, a refresh re-posts the form, and an external URL is switched on without anyone deciding what an anonymous visitor may do. This skill sets up the form, the POST handling and the deployment so those do not happen.

## When to use
- A user needs a custom page: a form, a picker, an approval screen, a bulk-action screen.
- A Suitelet button does nothing, a POST returns the same page, or sublist rows go missing.
- Someone asks for a URL that works without a NetSuite login.
- A Suitelet is being used as an API for another system.

## Workflow
1. **Who calls it.** Internal users in a browser: Suitelet. Another system calling with credentials: stop and use a RESTlet (see `restlet-api-designer`). Oracle states Suitelets are not intended for systems integration use cases.
2. **GET builds the page.** `serverWidget.createForm({ title })`, then `form.addField`, `form.addSublist`, `form.addSubmitButton({ label })`, then `context.response.writePage(form)`. The serverWidget calls cost no governance units. Give every field and sublist an id with the `custpage` prefix, lowercase, no spaces.
3. **Attach the client script if anything is interactive.** Set `form.clientScriptModulePath` to a path relative to the Suitelet file, or `form.clientScriptFileId` to a File Cabinet id. Use one, not both. A button added with `form.addButton({ id, label, functionName })` needs `functionName` to be a function the client module exports. Without the attachment the button renders and does nothing.
4. **POST reads the submission.** Simple fields: `context.request.parameters[fieldId]`. Sublist rows: `request.getLineCount({ group })`, then for each line `request.getSublistValue({ group, name, line })`. Lines start at 0 and the field option is `name`, not `fieldId`. Oracle's inline editor sample reads one `sublistdata` string split on `\u0001` and uses only the first two values, so do not copy it for more than one row.
5. **Validate before acting.** Check the method, required values, types and ranges. On failure, build the form again with a visible error and the submitted values, and do not redirect.
6. **Redirect after a successful POST.** `context.response.sendRedirect({ type: https.RedirectType.SUITELET, identifier: <script id>, id: <deployment id>, parameters: { custparam_status: 'saved' } })`. A refresh then repeats the GET, not the save. Oracle says redirect parameters must carry the `custparam` prefix (its own sample omits it, so test).
7. **Keep it inside 1,000 units.** A Suitelet has 1,000 usage units for everything combined. Record work costs units (a custom record save is 4, a transaction save 20). For anything large, submit a Map/Reduce through N/task and show a status link (see `n-task-orchestration`).
8. **Choose the deployment.** Status Testing runs for the script owner and the chosen audience. Released runs for everyone in the audience. Set the audience, a production log level (Error or Audit) and leave Available Without Login off unless step 9 applies.
9. **External (Available Without Login) only with a decision.** Read `references/external-suitelets.md` first. Saving the deployment with the box ticked creates an External URL. It needs Released status, and the external role Online Form User must be selected or visitors get a privileges error. Only some SuiteScript APIs work without a session. Ask the user before enabling it, and before deploying anything to production.
10. **Test.** GET in a browser, POST valid, POST invalid, POST twice (refresh), a role outside the audience, and for external deployments a private window with no login. Do this in sandbox.

Starting points: `templates/suitelet-form.js` and `templates/suitelet-form-client.js`.

## Rules
- `serverWidget.createForm` is supported in Suitelets only. The form object and its fields also work in a `beforeLoad` user event, but a user event cannot create the form.
- `Form.addButton` and `Form.addSublist` ids added to an existing page must be lowercase with the `custpage` prefix. Use the prefix on a Suitelet's own form too, so the same code moves to a user event without renaming.
- `Form.addSubmitButton` posts the whole form. Fields you did not add are not in `request.parameters`.
- A POST from an inline editor sublist: use `getLineCount` and `getSublistValue`. Leaving a sublist value null on `setSublistValue` when re-rendering raises an error, so write an empty string for blanks (verify in your account).
- Never write request values into HTML unescaped. Escape `&`, `<`, `>` and quotes before they go into `INLINEHTML` fields or `response.write`.
- Do not hard-code the Suitelet URL. Use `url.resolveScript({ scriptId, deploymentId })`, and add `returnExternalURL: true` for the external form. Oracle warns that data-center-specific hostnames break after an account move.
- Available Without Login: Oracle says data in such a Suitelet is less secure because there is no authentication. Treat every parameter as hostile input and return nothing you would not put on a public page.
- An external Suitelet in Testing status returns a "not allowed to go directly to this page" style error. Released with no Online Form User role selected returns a privileges error.
- Redirecting to an external URL is allowed only from a Suitelet with Available Without Login enabled.
- A client script attached through `clientScriptModulePath` logs to the parent deployment according to the property page, while the logging governance page says N/log calls in a form-attached client script are ignored. Do not rely on client-side logging. Verify in your account.
- Do not write a password or token into a form field's default value. For a password field use `form.addCredentialField` (see `suitescript-api-secrets`).

## Output
1. The Suitelet file and the client script, named, with the relative path set.
2. The field and sublist id list and which are required.
3. The deployment settings: status, audience, log level, internal or external, and why.
4. A test plan with the cases from step 10.
5. A line for anything not verified.

## Example
Request: "I need a page where finance picks a vendor, adds several bill lines, and posts. After saving, refresh shows a duplicate."

Answer shape: GET builds a form with a SELECT field and an inline editor sublist with `custpage` ids, attaches `./vendor-bills-client.js` for a `saveRecord` check, and adds a submit button. POST loops `getLineCount` and `getSublistValue({ group, name, line })`, validates, creates records inside the unit budget (hand off to Map/Reduce past about 30 bills), then `sendRedirect` back to the same Suitelet with `custparam_status=saved` so a refresh is a plain GET. Deployed Released to the Finance role only, Available Without Login off. Tested in sandbox.
