# Six worked scenarios

Scores use `scoring-rubric.md`. Columns: W, WA, UE, CS, B. Facts about limits come from Oracle's Help Center, listed in `sources.md`. Volumes in the scenarios are invented for the example.

## 1. Approval with reminders and a per-line check

Requirement: sales orders over a threshold go to a manager. Remind after two days. Reject the order if any line has a discount above 30 percent. Mixed team: admins own routing, a developer exists.

| Q | Answer | W | WA | UE | CS | B |
|---|---|---|---|---|---|---|
| Q1 | e. multi-day human routing | 3 | 3 | 0 | 0 | 0 |
| Q2 | a. simple condition per line, then an error | 3 | 2 | 1 | 1 | 0 |
| Q3 | a. one at a time | 0 | 0 | 0 | 0 | 0 |
| Q4 | c. mixed | 1 | 2 | 0 | 0 | 0 |
| Q5 | a. before save | 1 | 1 | 3 | 2 | 0 |
| **Total** | | **8** | **8** | 4 | 3 | 0 |

Q2 is scored as "a" because the line rule is one condition on a sublist field plus Return User Error, with no loop or total. Q2 "b" is for loops and totals across lines.

Choice: SuiteFlow alone. W and WA tie at 8, so take the option admins can change without a release. Approvals and reminders are workflow work (Oracle lists complex approval processing and approval reminders). The discount rule is a Sublist Action Group on a server trigger of the sales order: a condition on the line's discount field, then Return User Error (Sublist Action Groups work on transaction records, not opportunities). Limit: Return User Error shows as a full-page message. Add a Custom Action only if the line logic outgrows the four sublist actions; its 1,000 units are shared by all actions in one workflow state.

## 2. Defaults and field visibility

Requirement: new customers get default values by subsidiary, and some fields hide for certain roles. Admins maintain it. UI path only.

| Q | Answer | W | WA | UE | CS | B |
|---|---|---|---|---|---|---|
| Q1 | c. save, UI acceptable | 3 | 3 | 2 | 1 | 0 |
| Q2 | a. defaults, show or hide | 3 | 2 | 1 | 1 | 0 |
| Q3 | a | 0 | 0 | 0 | 0 | 0 |
| Q4 | a. admins | 3 | 1 | -2 | -2 | -2 |
| Q5 | c. before the form loads | 3 | 2 | 2 | 2 | 0 |
| **Total** | | **12** | 8 | 3 | 2 | -2 |

Choice: SuiteFlow. Oracle names basic field defaulting as a workflow use. Use the Before Record Load trigger, and filter by execution context so it does not run where it is not needed. Limit: a record created by import follows the CSV preference, so confirm the defaults are wanted there too.

## 3. Commission recalculation across lines, for every save path

Requirement: on save, recalculate commission on each item line. Must hold for CSV imports and integrations. Developers maintain it.

| Q | Answer | W | WA | UE | CS | B |
|---|---|---|---|---|---|---|
| Q1 | b. any save path | 2 | 2 | 3 | 0 | 0 |
| Q2 | b. totals across sublist lines | 0 | 2 | 3 | 2 | 1 |
| Q3 | a | 0 | 0 | 0 | 0 | 0 |
| Q4 | b. developers | 0 | 0 | 2 | 2 | 2 |
| Q5 | a. before save | 1 | 1 | 3 | 2 | 0 |
| **Total** | | 3 | 5 | **11** | 6 (gated out) | 3 |

Choice: User Event `beforeSubmit`. The Client script is gated out because imports and integrations never run it. Limits: 1,000 units, keep run time short, and check `context.type` so inline edits (`xedit`, which carries only the edited fields) do not break the calculation.

## 4. Nightly job over thousands of records

Requirement: close 20,000 stale quotes and tell an external system. Developers maintain it.

| Q | Answer | W | WA | UE | CS | B |
|---|---|---|---|---|---|---|
| Q1 | d. time, many records | 1 | 1 | 0 | 0 | 3 |
| Q2 | c. external call | 0 | 1 | 1 | 0 | 3 |
| Q3 | c. thousands | -3 | -3 | -3 | -3 | 3 |
| Q4 | b. developers | 0 | 0 | 2 | 2 | 2 |
| Q5 | d. not tied to a save | 0 | 0 | 0 | 0 | 2 |
| **Total** | | -2 (gated out) | -1 (gated out) | 0 | -1 | **13** |

Gates: the external call removes workflow-only (W), and the thousands of records remove both workflow options (W and WA). The scores are shown for reference only.

Choice: Map/Reduce. A SuiteScript 2.1 scheduled script cannot yield, and it has 10,000 units per run. Map/Reduce yields on its own and has no cap on total duration. See `suitescript-mapreduce-builder`.

## 5. Warn while typing, block on save, enforce for imports

Requirement: warn the user as they type if a line quantity exceeds stock across locations, block the save, and apply the same rule to imports. Developers maintain it.

Scored twice because it is two requirements.

UI feedback (Q1 a, Q2 b, Q3 a, Q4 b, Q5 a): W 2, WA 4, UE 8, **CS 9**, B 3.

Enforcement (Q1 b, same others): W 3, WA 5, **UE 11**, CS gated out, B 3.

Choice: both. A Client script (`validateField`, `saveRecord`) for instant feedback, and a User Event `beforeSubmit` that throws on the same rule. Put the rule in a shared module so the two cannot drift apart. Limit: the Client script runs only in edit mode in the browser.

## 6. Push a saved customer to an external system

Requirement: after a customer is saved, send it to an external billing system with credentials. Developers maintain it. A few hundred saves a day.

| Q | Answer | W | WA | UE | CS | B |
|---|---|---|---|---|---|---|
| Q1 | b. any save path | 2 | 2 | 3 | 0 | 0 |
| Q2 | c. external call | 0 | 1 | 1 | 0 | 3 |
| Q3 | a. one at a time | 0 | 0 | 0 | 0 | 0 |
| Q4 | b. developers | 0 | 0 | 2 | 2 | 2 |
| Q5 | b. after the save | 2 | 2 | 2 | 0 | 1 |
| **Total** | | 4 (gated out) | 5 | **8** | 2 (gated out) | 6 |

Gates: the external call removes workflow-only (W), and a Client script never runs for other save paths.

UE 8 and B 6 are within 2 points, so the answer is a hybrid. The User Event `afterSubmit` sets a "pending sync" flag. A scheduled script or Map/Reduce picks up flagged records, calls the service, clears the flag, and retries failures. The save stays fast (Oracle advises keeping User Event runs short), the credentials live in server code, and one slow response does not block a user. Limit: an uncaught error in the flagging step still surfaces on the save, so keep that step to a single field write.
