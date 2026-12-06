# Task dependencies and scope

From Oracle's Closing Tasks and Their Dependencies and Using the Period Close Checklist. Use it to explain why a task is unavailable.

## Order and within-period dependency

| # | Task | Within-period dependency | Cross-period dependency |
|---|---|---|---|
| 1 | Lock A/R | none | none |
| 2 | Lock A/P | none | none |
| 3 | Lock Payroll | none | none |
| 4 | Lock All | none | none |
| 5 | Resolve Date/Period Mismatches | Lock All | one book in previous period closed |
| 6 | Review Negative Inventory | 5 | same |
| 7 | Review Inventory Cost Accounting | 6 | same |
| 8 | Review Inventory Activity | 7 | same |
| 9 | Create Intercompany Adjustments | Lock All | one book in previous period closed |
| 10 | Revalue Open Foreign Currency Balances | 9 | primary book in previous period closed |
| 11 | Calculate Consolidated Exchange Rates | 10 | primary book of previous period closed |
| 12 | Eliminate Intercompany Transactions | 11 | primary book of previous period closed |
| 13 | Create Period End Journals | 12 | primary book of previous period closed |
| 14 | GL Audit Numbering | Lock All | primary book of previous period closed |
| 15 | Close Period | all prior tasks in the primary book | primary book of previous period closed |

Oracle's table does not list Review Custom GL Plug-ins Executions, Recognize Revenue or Reclassify Revenue. The Using the Period Close Checklist page places them in the order shown in SKILL.md, between inventory tasks and consolidated rates. Verify in your account whether they gate other tasks.

## Scope

- Book-generic (complete once, apply to all books): the four locks, Resolve Date/Period Mismatches, Review Negative Inventory, Review Inventory Cost Accounting, Review Inventory Activity, Create Intercompany Adjustments.
- Book-specific (per book): Revalue, Calculate Consolidated Exchange Rates, Eliminate, Create Period End Journals, GL Audit Numbering, Close.

## Why a task will not open or complete

| Symptom | Cause |
|---|---|
| Only lock icons work | A previous period is still open |
| Task cannot be marked complete | Its within-period dependency is not complete |
| Book-generic task stays open | Previous period not yet closed in at least one book, or the task has a dependency incomplete |
| Task completed in one book, In Progress elsewhere | All Books view needs every book complete |
| Revalue incomplete in OneWorld | One or more subsidiaries not yet revalued |
| GL Audit Numbering missing | Frequency preference (Base Accounting Period, Quarter, Year) puts it in a later month |
| Task for a feature missing on a reopened period | Tasks added by newly enabled features do not appear on reopened periods |
| Close greyed out | Any of the above in the primary book |

## Permissions per task (Oracle)

| Task | Permission |
|---|---|
| All checklist tasks | Manage Accounting Periods (Edit or Full) and Override Period Restrictions |
| Review Custom GL Plug-ins Executions | Review Custom GL Plug-ins Executions and Override Period Restrictions, accessible subsidiaries |
| Create Intercompany Adjustments | Journal Entry and Override Period Restrictions, accessible subsidiaries |
| Revalue Open Foreign Currency Balances | Currency Revaluation at Create, plus Full to delete earlier revaluation transactions |
| Calculate Consolidated Exchange Rates | Currency and Override Period Restrictions, accessible subsidiaries and books |
| Quick Close | Period Closing Management, plus the Allow Quick Close of Accounting Periods preference |

## System notes

The Notes link in the header shows system and user notes. A task's System Notes subtab shows its history. The first time a task is viewed, a Create entry is logged. The Modified By column shows the last user who changed a status, and in OneWorld it changes only when all subsidiaries are locked or released.
