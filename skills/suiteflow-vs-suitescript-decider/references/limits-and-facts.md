# Limits and facts per mechanism

From Oracle's Help Center. "Not found" means the pages read did not state it, not that no limit exists.

## Governance

| Mechanism | Limit | Notes |
|---|---|---|
| Workflow Action script (Custom Action) | 1,000 units | Total for all actions combined within one workflow state. Example from Oracle: a custom action that uses 990 units leaves almost nothing for the other actions in that state |
| User Event script | 1,000 units | Per execution. Keep run time under about 5 seconds, as they run on every save |
| Client script | 1,000 units | Per script. Each client script is metered on its own, not shared across a form |
| Scheduled script | 10,000 units | All actions combined. SuiteScript 2.1 has no yield or recovery point |
| Map/Reduce | per function call | getInputData 10,000, map 1,000, reduce 5,000, summarize 10,000. No cap on total duration |
| SuiteFlow workflow actions (built-in) | not found | Oracle's Workflow Administration page refers to Script Type Usage Unit Limits for workflow limits. No separate figures were found |

## SuiteFlow behaviour

- Workflows start on an event (create or update of a record) or on a schedule. A schedule runs against the results of a saved search.
- Server triggers run in this order: Before Record Load, Before Record Submit, After Record Submit. A workflow that starts on Before Record Submit never runs Before Record Load.
- Within a state, actions run before transitions for the same trigger. Client triggers do not run transitions.
- Many instances of one workflow can run at once on different records.
- A workflow must have at least one state.
- Filter by execution context and event type. Combine workflows that have the same logic and functions.
- Convert scheduled workflows on static data into event-based workflows.
- SuiteScript can start a workflow on demand against specific records. A workflow can also start another workflow with the Initiate Workflow action.
- Sublist Action Groups: available on workflows for transaction records (not opportunities), on all server triggers and no client triggers. Per sublist line they support Set Field Value, Create Record, Send Email and Return User Error (shown as a full-page message), each with conditions on sublist field values. The group has its own condition. Oracle's Workflow Action script page also recommends a Custom Action for sublist work that goes further.

## Custom Action (Workflow Action script)

- `@NScriptType WorkflowActionScript`, entry point `onAction(scriptContext)`.
- `onAction` can return nothing. A return value is needed only to use the result in the workflow: set the Return Type on the Parameters subtab of the script record, create a workflow or state field of the same type, and select it in Store Result In.
- The action appears for a workflow only when the script is deployed to the workflow's base record type, or to All Records.
- Oracle's sample checks item quantities and returns 0 or 1; its description and code disagree slightly, so test your own version.

## SuiteScript features Oracle lists as outside SuiteFlow

Custom server requests from the browser, redirect to a Suitelet, update related records, copy or print or delete or attach records, dynamic searches with filters or results added, web service calls, scripted portlets, new applications.

## Actions Oracle lists as available in both

Show messages, validate fields, set default values, change display characteristics, set fields required or optional, send email, create transactional and non-transactional records, redirect the user, approval routing, manipulate sublists. In a workflow, sublist work uses Sublist Action Groups (see above), limited to their four actions; a Custom Action covers the rest.

## Switches that affect both

- CSV import: "Run Server SuiteScript and Trigger Workflows" is a single checkbox. Off means no server scripts and no workflows for that import.
- SOAP web services: the Disable Server SuiteScript and Workflow Triggers preference applies to both.
- Execution contexts exist for scripts and for workflows. Workflows set them in the Event Definition section; scripts on the Context Filtering subtab.
- A User Event cannot be triggered by another User Event or by a workflow whose Context is User Event Script.

## Not found or not verified

- Per-workflow governance figures (units per instance, actions per state beyond the Custom Action limit).
- A throughput figure for scheduled workflows. Oracle's pages give none, so test with your volume.
- Whether a record saved by a workflow Custom Action fires User Events.
