---
name: suitescript-error-handling
description: Designs error handling for SuiteScript 2.1: error.create with name, message and notifyOff, try/catch patterns for each script type, what users see in the UI versus the Execution Log, N/log levels and the limit on log volume, and how to surface failures from Map/Reduce summarize and from RESTlets. Use when someone asks "how do I throw an error", "error.create", "notifyOff", "log.error vs log.debug", "my catch swallows the error", "RESTlet returns 200 on failure", "map/reduce errors disappear", or logs are missing.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# SuiteScript Error Handling

Errors in NetSuite scripts go wrong in three ways. A catch block logs and returns, so the record saves with bad data and nobody is told. An error is thrown where the user cannot act on it, such as `afterSubmit`, after the record has already saved. Or the failure happens in a Map/Reduce `map` or a RESTlet and never reaches a person: the job reports finished, the RESTlet answers 200 with an error body. This skill decides, per script type, who must see the error, where it is thrown and what is logged.

## When to use
- Writing validation that must block a save or a request, with a message a user can understand.
- A script silently skips records, saves partial data or hides failures behind a catch.
- Debug logs are missing, or log volume is high and the log level was changed on its own.
- A Map/Reduce or RESTlet failure is not visible to the caller or to the owner.

## Workflow
1. **Decide who must see the failure.** The end user at the form, the integration calling an API, the script owner by email, or only the log. That choice sets where to throw and what to log.
2. **Create a clear error.** `error.create({ name, message, notifyOff })` returns a `SuiteScriptError`. It does not throw it. You must `throw error.create({...})`.
   - `name` is a code you choose (`INVALID_QTY`) or a value from `error.Type`. It is required and must be a string.
   - `message` is required, a string. It is the text shown in the Details column of the Execution Log.
   - `notifyOff` is optional, boolean, default false. When false, NetSuite emails the users on the script record's Unhandled Errors subtab when the error is thrown. Set `true` for validation errors you expect, so they do not email the owner for every bad input.
   - Missing `name` or `message` throws `SSS_MISSING_REQD_ARGUMENT`. A wrong type throws `WRONG_PARAMETER_TYPE`.
   - `error.create` is for server scripts. In a client script use a normal `Error` or a dialog.
3. **Place the try/catch by script type.** Use the table in `references/by-script-type.md`. Short form:
   - User Event `beforeSubmit`: throw to stop the save. Validation belongs here.
   - User Event `afterSubmit`: the record is already saved. A throw does not undo it. Log with the record id and decide whether to retry later.
   - Client script: return `false` from a `validate*` or `saveRecord` function after showing a message. Do not use `error.create`.
   - Scheduled: catch per record, log, count, throw at the end if any failed so the run is flagged.
   - Map/Reduce: let the failure surface in `map` or `reduce`, read it in `summarize`.
   - RESTlet: catch and return a stable error body, and set a status the caller can see (see below).
4. **Log the right thing at the right level** (next section). Log the error name, message, the record type and id, and the script parameters that matter. Never log secrets or whole customer records.
5. **Read it back.** Throw one deliberate error in sandbox per script type and look at three places: what the user sees, the Execution Log line, and the email to the Unhandled Errors list. Record what you see.

## Logging
- Methods: `log.debug`, `log.audit`, `log.error`, `log.emergency`. Each takes `{ title, details }`.
- Levels on the deployment: Debug shows all four. Audit shows audit, error and emergency. Error shows error and emergency. Emergency shows only emergency.
- `title` is limited to 99 characters, `Untitled` appears if it is empty. `details` is stringified when it is an object, and truncated over 3,999 characters.
- Volume: a company can make up to 100,000 N/log calls across all scripts in a 60-minute period. If a script logs too much, NetSuite emails the owner and raises the deployment's Log Level on its own, so your `log.debug` lines can stop appearing. Oracle's example moves a script from Debug to Audit.
- Retention: Script Execution Log page keeps logs for 30 days. Oracle's governance page also states 60 days for system error logs and 30 for user logs, and the two statements conflict. Treat 30 days as the safe figure and export what you need to keep.
- Execution Log subtab and Server Script Log search share a 5 million log limit per database instance, and when it is reached logs are purged for everyone on that database. Do not rely on old logs for audit.
- Client scripts attached to a form ignore `log.*`. Use `console.log`.
- Do not log inside a loop over thousands of records at Debug in production. Log once per batch and the errors.

## Rules
- Throwing a string or a plain `Error` works but loses `name`, so the Execution Log has no code to search on. Throw `error.create` in server scripts.
- A catch that logs and returns hides the failure. After logging, rethrow or return an explicit failure value, unless the failure is truly ignorable and you say why in a comment.
- Catch around the smallest unit of work (one record), not around the whole script.
- In `beforeSubmit`, throw only for expected rule violations, with `notifyOff: true` and a message written for the user. Let unexpected errors propagate so the owner is emailed.
- Do not send email from a catch inside a loop. Collect the failures and send one summary, see `netsuite-email-from-script`.
- A caught error in a RESTlet comes back as HTTP 200. An uncaught runtime error returns 400. The caller must check the body.
- In Map/Reduce, an uncaught error in `getInputData` goes straight to `summarize` and does not restart. In `map` or `reduce`, the current invocation ends and the job moves on to other keys unless `config.retryCount` (0 to 3) or `config.exitOnError: true` are set.
- Errors created by NetSuite have codes such as `SSS_MISSING_REQD_ARGUMENT`, `SSS_USAGE_LIMIT_EXCEEDED`. See `netsuite-script-log-triage` for reading them.
- No emails, account ids, or secrets in error messages. Messages appear in logs, in emails to the owner and sometimes to users.

## Map/Reduce and RESTlet summary
- Map/Reduce `summarize(summary)`: read `summary.inputSummary.error`, then iterate `summary.mapSummary.errors` and `summary.reduceSummary.errors`. Oracle's sample parses each stored error with `JSON.parse(value).message`. Fail the job on purpose (throw at the end of `summarize`) or send one email, otherwise a job with errors still looks successful.
- RESTlet: wrap the entry point, return `{ error: { code, message } }` for expected failures, and decide on a status code strategy with your callers. Oracle documents the error body format that NetSuite itself produces for JSON as `{ "error": { "code": ..., "message": ... } }`. See `restlet-api-designer` for the full envelope.
- Templates for both are in `templates/error-patterns.js`.

## Output
1. The throw points and the catch points, per script, with the reason for each.
2. The error codes (`name` values) and messages, and who sees each one.
3. The log plan: levels per deployment, what is logged at each, expected volume.
4. A test: one deliberate failure per script type with the three places to check.
5. A line for anything not verified.

## Example
Request: "A User Event checks the credit limit on save. Users see a generic error and I get an email for every rejected order."

Answer shape: the check lives in `beforeSubmit` and throws `error.create({ name: 'CREDIT_LIMIT_EXCEEDED', message: 'Order total 5,200 exceeds the available credit of 4,000.', notifyOff: true })`. `notifyOff: true` stops the email to the Unhandled Errors list for an expected rejection, the message is written for the user. Any other exception is not caught, so a real bug still emails the owner. A `log.audit` line with the customer and order ids is written before the throw. Test: save an order over the limit, save one under it, and force a different error (a bad field id) to confirm the owner email still arrives. Not verified: the exact wording the form shows in your account.
