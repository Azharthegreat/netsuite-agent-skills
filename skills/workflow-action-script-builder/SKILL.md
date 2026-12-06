---
name: workflow-action-script-builder
description: Writes and reviews SuiteScript 2.1 Workflow Action scripts (onAction): what scriptContext holds (newRecord, oldRecord, workflowId, type), script parameters, the Return Type and Store Result In wiring, why record.save is not allowed, the 1,000 unit budget shared by all actions in a state, and how to test in a sandbox. Use when someone asks for a "custom action", "workflow action script", "onAction", "Store Result In", "script in SuiteFlow", or a workflow action returns nothing, fails on oldRecord or runs out of units.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Workflow Action Script Builder

SuiteFlow cannot read or write sublist lines and cannot run arbitrary logic. A Workflow Action script (a custom action) fills that gap, and it fails in predictable ways: the workflow field type does not match the Return Type so the result is never stored, `Record.save()` is called on `newRecord` where it is not allowed, `oldRecord` is read on a create, or the action spends 990 of the 1,000 units a state shares between all its actions. This skill sets up the script, the parameters and the workflow wiring together.

## When to use
- A workflow needs logic on sublist lines, a lookup, a calculation or an API call that built-in actions cannot do.
- A custom action runs but its result is empty, the wrong type, or never reaches a workflow field.
- Someone wants one custom action reused in many workflows (Applies To: All Records).
- Choosing between a workflow action, a User Event script and a built-in action: see `suiteflow-vs-suitescript-decider`.

## Workflow
1. **Define the job in one sentence and its output.** Does the action only change the record, or does it return a value the workflow branches on? A returned value needs a Return Type and a workflow field of the same type.
2. **Write `onAction(scriptContext)`.** Start from `templates/workflow-action.js`. `@NScriptType WorkflowActionScript`, export `{ onAction }`.
3. **Read the context, do not assume it.** `scriptContext.newRecord` and `scriptContext.oldRecord` are `record.Record` objects. `scriptContext.workflowId` (integer, the calling workflow), `scriptContext.type` (event type such as create, edit, view, delete) are optional. `scriptContext.form` is only available in `beforeLoad` contexts. Guard `oldRecord` and `type` before you use them.
4. **Define parameters.** Script parameters are created on the script record and read with `runtime.getCurrentScript().getParameter({ name })`. A generic action can take a different value in each workflow because the workflow sets the parameter. Workflow definition parameters live in the workflow, not on the script record.
5. **Set the return.** If the script returns a value, open the script record, Parameters subtab, and choose the Return Type. Return a value that matches it.
6. **Create the script record and deployment.** Create the script under Customization > Scripting > Scripts > New. On the deployment choose Applies To: a specific record type, or All Records to get a generic custom action in every workflow. Do not choose All Records and then pick a second record type, that causes an error.
7. **Wire it into the workflow.** In SuiteFlow: create a workflow field of the same type as the Return Type, add the custom action to a state, and select the field in Store Result In. Branch on the field with a transition condition.
8. **Budget units.** All actions in one workflow state together cannot exceed 1,000 usage units. If your action uses 990, the other actions in that state get 10. Keep heavy work (many record loads, `https` calls, email) out of the action or move it to a Map/Reduce triggered from the workflow, see `suitescript-governance-guard`.
9. **Test in sandbox.** Set the log level to Debug on the deployment. Trigger the workflow on a test record for each event you configured (create, edit, view) and on a record that should fail the check. Read the Execution Log on the deployment. Check the workflow field value and which transition fired. Release only after every event type passes.

Ask the user before testing against production records. A custom action that sets fields on a live record changes live data.

## Rules
- Entry point: `onAction(scriptContext)`. Oracle lists it as returning void, yet the sample returns a number to a workflow field. The Return Type setting on the script record is what makes the return value count.
- You cannot call `Record.save()` on `newRecord` or `oldRecord` here. Oracle says so on the entry point page. The workflow saves the record. Setting a value on `newRecord` with `setValue` appears in Oracle's own sample, but whether the change is kept depends on the state's trigger, so test it (verify in your account).
- To change a different record, use `record.submitFields` or `record.load` and `save` on that other record. Each costs units.
- The workflow field type must equal the script's Return Type. A mismatch is the usual cause of "Store Result In stays empty".
- Oracle's list of supported Return Type values is not in the pages used. Read the options on the Parameters subtab of your script record.
- `runtime.executionContext` is `WORKFLOW` while the script runs.
- The record type and record id are still sent to the script but are not needed, `scriptContext` has the current record.
- Governance: 1,000 usage units per workflow state, shared by every action in the state.
- Sublist line numbers are 0-based in 2.1: loop `for (let i = 0; i < count; i += 1)`.
- Compare numbers as numbers. Oracle's sample checks `quantity === 0`, which misses negative values. Use `Number(quantity) < 1` when the rule is "at least 1".
- `oldRecord` can be missing or null in some triggers and on create. Community reports show a TypeError when it is read unguarded in View triggers. Guard it, and treat the exact cases as verify in your account.
- No hard-coded internal ids, emails or account values. Use parameters.

## Output
1. The script file, from the template, with the parameters named.
2. The script record settings: Return Type, parameters (id, type, default).
3. The deployment settings: Applies To, status, log level.
4. The workflow wiring: field name and type, state, action, Store Result In, the transition conditions.
5. A units estimate for the action and the other actions in its state.
6. A test plan with the events to trigger, the records to use and the log lines to read.
7. A line for anything not verified.

## Example
Request: "Block approval of a sales order when any item line has a quantity below 1. Show it as a workflow condition."

Answer shape: Workflow Action script on Sales Order that loops `scriptContext.newRecord` item lines (0-based), converts each quantity with `Number()` and returns 0 as soon as one is below 1, otherwise 1. a numeric Return Type on the script record (pick the matching option from the list in your account). A workflow field "Lines OK" of the same type, the custom action added to the entry state with Store Result In = Lines OK, and a transition condition `Lines OK = 1`. Units: a loop over a record already in memory costs none, so the 1,000 per state is not a concern. Test with a good order, an order with quantity 0, an order with quantity -1 and an order with no lines, on create and edit. Not verified: the Return Type list in your account.
