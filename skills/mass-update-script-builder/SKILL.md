---
name: mass-update-script-builder
description: Writes and reviews SuiteScript 2.1 Mass Update scripts (the each entry point), budgets governance per record, wires the script to a mass update with criteria and Preview, and sets a safe production run plan with dry run, a small first batch and a rollback file. Use when someone asks to "mass update a field the standard mass update cannot reach", "write a mass update script", "each(params)", "Custom Updates", or a mass update runs out of units, fires User Event scripts unexpectedly or changed the wrong records.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Mass Update Script Builder

A mass update cannot be stopped once Perform Update is clicked, only one can run in an account at a time, and a bad `each` function edits every record in the preview. The usual failures are a script that loads and saves each record (30 units on a transaction) when a cheaper call would do, a deployment audience that does not match the mass update so the script never runs, and a production run nobody previewed on three records first. This skill builds the script and the run plan so those cases are covered.

## When to use
- A field, or a calculation across records, is not available in the standard Mass Update tool.
- A mass update script exists and it is slow, hits governance, triggers other scripts or touched unexpected records.
- The user wants to know whether a Mass Update script is the right tool or a Map/Reduce or scheduled script is.

## Workflow
1. **Pick the tool.** A Mass Update script runs on demand only. It runs on the server when a user clicks Perform Update on the Mass Update Preview Results page. It cannot be scheduled by the script, cannot be started from another script, and cannot read the status of a running mass update. For scheduled or high-volume work (tens of thousands of records, retries, per-record error reports) use a Map/Reduce script, see `suitescript-mapreduce-builder`.
2. **Fix the target.** One record type per deployment (Applies To on the deployment record). Confirm the users who will run it have Edit or Full permission on that record type, and that Server SuiteScript is enabled in the account.
3. **Write `each(params)`.** NetSuite calls it once per record. `params.type` is the record type (string), `params.id` is the internal id (number). Start from `templates/mass-update.js`. Rules for the body:
   - Read the new value from a script parameter, never hard-code it.
   - Make it idempotent: if the field already has the target value, return without writing.
   - Prefer `record.submitFields` for body-field changes. Use `record.load` plus `save` only when you need sublists or several dependent fields.
   - Wrap the body in try/catch, log `params.type`, `params.id` and the error, and decide per run whether to rethrow (see Rules).
4. **Budget units.** Oracle's limit for the script type is 1,000 units per record or execution (the wording is ambiguous, see `references/sources.md`). Costs from Oracle's governance table: `record.load` 10 (transaction), 5 (other standard), 2 (custom record); `Record.save` 20, 10, 4; `record.submitFields` 10, 5, 2. A transaction load plus save is 30 units, `submitFields` is 10. Add any `search.lookupFields` (1), `email.send` (20) or `https` call (10). Check with `runtime.getCurrentScript().getRemainingUsage()` in a test run.
5. **Create the records.** Upload the file, create the Mass Update script record, deploy it with Applies To set to the record type, status Testing while you test. Set the deployment audience and the mass update audience so they match, otherwise the script does not run on Perform Update.
6. **Build the mass update.** Lists > Mass Update > Mass Updates, expand the category for the record type, open the custom update. On the Criteria subtab add the filters. Use filters that cannot match more than you intend, for example a status, a date range and, for the first test, an internal id range.
7. **Preview.** Click Preview. If the list has fewer than 1,000 entries an Apply column appears, clear the box on any record that must not change. Read the count and spot-check ten rows against the data. Stop and show the user the count and criteria before Perform Update.
8. **Run safely.**
   - Sandbox first, on a copy of the data, with the dry-run parameter on, then off.
   - In production: ask the user for an explicit yes, first on 3 to 5 records, check the result on the record, then run the full set.
   - Before the full run, export a saved search with the current values of the field and the internal ids. There is no undo.
   - Processing more than 50 records can wait up to a minute before starting.
9. **Verify.** Read the Execution Log on the deployment: one entry per record, no errors. Re-run the saved search to confirm zero records remain in the old state. Open two or three records and check the field and the System Notes.

## Rules
- The only entry point is `each(params)`. Exports: `{ each }`. `@NScriptType MassUpdateScript`.
- `params.id` and `params.type` are the only inputs. There is no total count, no index and no previous record. Keep state out of the script, there is none between calls.
- A custom mass update can trigger User Event scripts on the records it updates. Oracle says those scripts receive only the fields the mass update changed, not the full record. Test the User Event scripts on that record type before the run, or disable them on the test deployment.
- Audience mismatch between the deployment and the mass update means the script does not run when users click Perform Update.
- Once the update is in progress it cannot be stopped or canceled. Only one mass update runs at a time in an account.
- A field is available to the standard Mass Update tool only if it supports inline editing and is on the preferred form. That limit does not apply inside your script, but your script still runs under the field and record rules enforced on save.
- Oracle does not document what happens to the rest of the run when `each` throws. Test with a deliberate failure on one record in sandbox before relying on either behaviour. The template logs and continues by default.
- `record.submitFields` does not source dependent fields unless you pass `options.enableSourcing`. Check that the field you change has no dependants (verify in your account).
- Do not email, call external services or write extra records inside `each` unless the unit math allows it at the full record count.
- Do not use a search inside `each` that returns many rows. If you need related data, look it up with `search.lookupFields` (1 unit) or load a small related record.
- No account ids, record ids or email addresses in the code. Use script parameters.

## Output
1. The `each` script based on the template, with the parameters named.
2. The parameter definitions: id, type, default, who sets it on the deployment.
3. The deployment settings: Applies To, status, audience, log level.
4. The criteria list for the mass update and the count the user should expect from Preview.
5. A units estimate per record and the call that dominates it.
6. The run plan: sandbox steps, production first batch, backup export, verification steps.
7. A line for anything not verified.

## Example
Request: "Set the Sales Rep on all open customer records in the East territory to the new rep. The standard mass update does not offer that field."

Answer shape: Mass Update script on the Customer record type. Parameter `custscript_example_mu_value` (List/Record, Employee) holds the new rep. `each` reads `params.id`, skips when the field already equals the target, and calls `record.submitFields` (5 units on a standard non-transaction record) with `salesrep`. Criteria: Territory is East, Status is open, Sales Rep is not the new rep. First production run: three customers by internal id range, check the Sales Rep and System Notes, then the full set after a yes. A saved search export of the current Sales Rep values is taken before the full run because there is no undo. Not verified: whether your Customer record fires a User Event script on edit that expects the full record.
