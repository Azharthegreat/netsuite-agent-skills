# Scoring rubric

Answer each question once. Add the points per option. Highest total wins. Within 2 points, choose the option that the actual maintainers can change, or use a hybrid.

Options: **W** = SuiteFlow workflow only. **WA** = workflow plus a Custom Action (Workflow Action script). **UE** = User Event script. **CS** = Client script. **B** = scheduled script or Map/Reduce (use Map/Reduce above a few hundred records).

Apply the gates in SKILL.md first. A gated option scores nothing and is removed.

## Q1. What starts it?

| Answer | W | WA | UE | CS | B |
|---|---|---|---|---|---|
| a. A user typing or clicking, feedback needed at once | 1 | 1 | 0 | 3 | 0 |
| b. A record save from any path (UI, import, integration, script) | 2 | 2 | 3 | 0 | 0 |
| c. A record save, and UI-only is acceptable | 3 | 3 | 2 | 1 | 0 |
| d. Time, over many records | 1 | 1 | 0 | 0 | 3 |
| e. Multi-day human routing (approve, remind, escalate) | 3 | 3 | 0 | 0 | 0 |

## Q2. What does the logic do?

| Answer | W | WA | UE | CS | B |
|---|---|---|---|---|---|
| a. Defaults, show or hide, set fields, simple conditions, send email | 3 | 2 | 1 | 1 | 0 |
| b. Loops or totals across sublist lines, or logic that compares lines (a simple condition and action on each line is answer a: Sublist Action Groups handle it on transactions) | 0 | 2 | 3 | 2 | 1 |
| c. Calls an external service or builds complex data | 0 | 1 | 1 | 0 | 3 |
| d. Updates other records, copies, deletes, attaches | 0 | 1 | 2 | 0 | 3 |

## Q3. How many records per run?

| Answer | W | WA | UE | CS | B |
|---|---|---|---|---|---|
| a. One at a time | 0 | 0 | 0 | 0 | 0 |
| b. Hundreds | 1 | 1 | 0 | 0 | 1 |
| c. Thousands or more | -3 | -3 | -3 | -3 | 3 |

## Q4. Who maintains it?

| Answer | W | WA | UE | CS | B |
|---|---|---|---|---|---|
| a. Admins, no JavaScript developers | 3 | 1 | -2 | -2 | -2 |
| b. Developers with source control and a sandbox | 0 | 0 | 2 | 2 | 2 |
| c. Mixed: admins own the flow, a developer owns the odd script | 1 | 2 | 0 | 0 | 0 |

## Q5. When in the lifecycle?

| Answer | W | WA | UE | CS | B |
|---|---|---|---|---|---|
| a. Must change or block the record before it is saved | 1 | 1 | 3 | 2 | 0 |
| b. After the save is enough | 2 | 2 | 2 | 0 | 1 |
| c. Before the form loads (defaults, display) | 3 | 2 | 2 | 2 | 0 |
| d. Not tied to a record save | 0 | 0 | 0 | 0 | 2 |

## Reading the result

- A difference of 3 or more is a clear choice.
- A difference of 0 to 2: prefer the option the maintainers can change without a release. If the logic is stable and the team is developers, prefer the script. If admins own it, prefer the workflow with a Custom Action for the odd calculation.
- A negative total is a warning, not a score to rank. Reconsider the requirement.

## Hybrids the rubric suggests

- Workflow routes, Custom Action calculates one value, workflow branches on it (stored in a workflow field of the same type).
- Client script gives instant feedback, User Event enforces the same rule on every save path.
- User Event records a pending flag on save, Map/Reduce processes the flagged records in bulk and retries failures.
- Scheduled workflow replaced by an event-based workflow when the data on the record rarely changes (Oracle best practice).

## Maintainability checklist

For the chosen option, answer each in one line:

1. Who edits it when the rule changes, and do they have access?
2. Where is it documented, and what is its script or workflow id?
3. How is it tested in sandbox, and how does it move to production?
4. How do you see that it ran (Execution Log, workflow history)?
5. What happens on failure: is the user blocked, is the error visible, is there a retry?
6. What is the unit budget left, and what else shares it?
