---
name: suiteflow-vs-suitescript-decider
description: Decision guide for choosing between a SuiteFlow workflow, a workflow Custom Action script, a User Event script, a Client script, and a scheduled or Map/Reduce script, with a scoring rubric, the documented limits of each, maintainability trade-offs and six worked scenarios. Use when someone asks "workflow or script?", "should this be a User Event or a workflow?", "can SuiteFlow do this?", or is about to build automation without picking the mechanism.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# SuiteFlow vs SuiteScript Decider

Teams pick the mechanism before they know the requirement. A workflow gets built for logic that needs line-by-line calculation, or a User Event for an approval chain an admin could have edited in ten minutes, or a scheduled script for a job that needed Map/Reduce. This skill picks the mechanism from the requirement, shows the score, and names the limit that would break it.

## When to use
- Before building any automation on a record.
- A workflow has grown into a tangle of states, or a script is doing what a workflow does better.
- A reviewer asks "why script and not workflow?" or the reverse.

## Workflow
1. **State the requirement in one sentence** and list the facts that decide it: trigger source, what the logic touches, volume per run, who will maintain it, whether it must run for imports and integrations. Ask for anything missing. Do not guess volume.
2. **Apply the gates** (below). A gate removes options before scoring.
3. **Score** using `references/scoring-rubric.md`. Add the points per option. Highest total wins.
4. **Check the winner against its limits** (`references/limits-and-facts.md`). If a limit is likely to be hit, change the choice or add a helper (for example a Custom Action inside a workflow).
5. **Decide the hybrid**, if any. Many good designs use two mechanisms: a workflow for routing plus a Custom Action for one calculation, or a client script for feedback plus a User Event for enforcement.
6. **Write the recommendation** with the score table, the reason in plain words, the limit to watch, and the maintenance owner.
7. **Stop before building.** Creating a workflow, deploying a script or changing a deployment is a write. Get the user's approval, build in sandbox first.

## Gates
- Must the rule hold for CSV imports, integrations, or other scripts? Then a Client script alone is out. It runs only in the browser, in edit mode.
- Is the volume in the thousands per run? Then a workflow and a scheduled script are out. Use Map/Reduce. Oracle: use Map/Reduce rather than a scheduled script when processing multiple records that split into light pieces. SuiteScript 2.1 scheduled scripts cannot yield or set recovery points.
- Does it call an external web service? Then it needs SuiteScript, and a workflow with no script (W) is out. Oracle lists web service calls as a SuiteScript feature, not a workflow action.
- Does the team have no JavaScript developers? Then prefer SuiteFlow wherever it can do the job (Oracle's own advice).
- Does the logic read or change sublist lines? SuiteFlow has Sublist Action Groups: transaction records only (not opportunities), server triggers only. Per line they support Set Field Value, Create Record, Send Email and Return User Error, each with conditions on sublist field values. Anything beyond that, on opportunities, or on client triggers, needs a script. A Custom Action can supply that logic inside a workflow.

## Rules
- Oracle's rule of thumb: SuiteFlow for process automation and common UI or workflow changes; SuiteScript for custom logic, integrations or behaviour beyond workflow capabilities. Most things SuiteFlow does can also be done in SuiteScript.
- SuiteFlow suits: field defaulting, approvals and approval reminders, drip marketing, automation based on changes to related records, and processing results of an existing saved search.
- Per Oracle, SuiteScript has these features SuiteFlow does not: custom server requests from the browser, redirect to a Suitelet, updating related records, copy, print, delete and attach records, dynamic searches, web service calls, scripted portlets, and building new applications.
- A Custom Action (Workflow Action script) has 1,000 units for all actions in one workflow state combined. `onAction` can return nothing. A return value is needed only when a Return Type is set on the script's Parameters subtab and the workflow stores it in a workflow field of the same type with Store Result In. It appears only for workflows on the record type it is deployed to, or on any record when deployed to All Records.
- Workflows and User Events are both blocked from running during CSV import if "Run Server SuiteScript and Trigger Workflows" is off, and during SOAP requests if the "Disable Server SuiteScript and Workflow Triggers" preference is on. Neither is safer for imports.
- A workflow initiated on Before Record Submit never runs Before Record Load. Actions run before transitions in the same trigger. Client triggers never run transitions.
- Filter workflows and User Events by execution context and event type. Oracle lists this as a best practice for both.
- A User Event cannot be triggered by another User Event or by a workflow whose Context is User Event Script. Do not plan chains.
- Keep User Event run time under about 5 seconds, as they run on every save.
- Convert scheduled workflows that act on static data into event-based workflows, so they do not run on records unnecessarily.
- Document who owns each automation. Admins can change a workflow without a deployment; scripts need a developer, a sandbox and a release.
- SuiteFlow workflow governance beyond the Custom Action limit has no figures in the Oracle pages found. Mark "verify in your account" rather than quoting a number.

## Output
1. **Recommendation** in one line, with the mechanism and any hybrid.
2. **Score table**: option by criterion, with totals.
3. **Why**: three sentences at most, naming the deciding fact.
4. **Limit to watch**: the number or behaviour most likely to bite.
5. **Maintenance**: who changes it and how.
6. **Not verified** items.

## Example
Request: "When a sales order over a threshold is saved, route to a manager for approval, remind them after two days, and reject any order where one line has a discount above 30 percent."

Answer shape: SuiteFlow for approval routing and reminder emails (admin-maintainable). The per-line discount check fits a Sublist Action Group on the server trigger: a condition on the line's discount field, then Return User Error. No script needed. Score for a mixed team: workflow alone 8, workflow with Custom Action 8, User Event 4. Within 2 points, so take the one admins can change: workflow alone. Limit to watch: Return User Error shows as a full-page message, so test the user experience. A Custom Action is only needed if the line logic outgrows the four sublist actions, and then it shares 1,000 units with every other action in its state. Maintenance: an admin edits routing and the line check. Not verified: whether the account's imports should also pass through the approval (check the CSV preference and the workflow's context filter).

See `references/worked-scenarios.md` for six scored scenarios.
