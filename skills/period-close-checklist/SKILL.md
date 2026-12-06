---
name: period-close-checklist
description: Walks a NetSuite accounting period through the Period Close Checklist in dependency order: lock A/R, A/P, payroll and all, inventory reviews, intercompany adjustments, revalue open foreign currency balances, recognize and reclassify revenue, calculate consolidated exchange rates, eliminate intercompany transactions, period end journals, GL audit numbering, and Close. Also covers reopening a closed period and what it undoes, and gives a reusable checklist template. Use when a close task is greyed out, a period will not close, or a team needs a month-end runbook. Process guide, not accounting advice.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Period Close Checklist

The checklist is a dependency chain. Close is greyed out because one task above it is not marked complete, or because the previous period is still open. Rework follows when someone closes in the wrong order, because reopening a period also reopens every later closed period. This skill gives the order, the gates, and a runbook the team can copy.

This is a process guide. It is not accounting advice. Your accountant decides which tasks are mandatory for your company and what the review must prove.

## When to use
- A checklist task is greyed out, cannot be marked complete, or shows In Progress.
- Close Period fails or the Close icon is unavailable.
- You need a repeatable month-end runbook with owners and evidence.
- Someone wants to reopen a closed period and needs to know what it costs.
- Feature changes (Multi-Book, OneWorld, intercompany, ARM) added tasks and nobody knows the order.

## Workflow
1. **Open the checklist.** Setup > Accounting > Manage G/L > Manage Accounting Periods, then the Checklist icon on the period. With Multi-Book Accounting, pick the accounting book in Filters first. Tasks for features you have not enabled do not appear.
2. **Check the gate.** If any previous period is still open, you can complete only the lock tasks. Nothing else, including Close, can be completed until all previous periods are closed. For secondary books, the primary book of the previous period must be closed for book-specific tasks, and at least one book for book-generic ones.
3. **Lock.** Lock A/R, Lock A/P and Lock Payroll (if Payroll is on) one by one, or Lock All, which covers all three. In OneWorld, mark the Lock box per subsidiary on the Subsidiaries subtab and click Submit. Locks give accountants a stable period to review and adjust.
4. **Run the inventory reviews** (Inventory feature): Resolve Date/Period Mismatches, Review Negative Inventory, Review Inventory Cost Accounting, Review Inventory Activity (OneWorld). Each depends on the one before. If Custom GL Lines plug-ins run asynchronously, Review Custom GL Plug-ins Executions follows them on the checklist.
5. **Intercompany adjustments** (OneWorld with automated intercompany expense adjustments): Create Intercompany Adjustments. You can mark it complete without doing the work. Oracle strongly recommends doing it. With Job Costing in OneWorld it is required to resolve project time.
6. **Revalue Open Foreign Currency Balances** (multiple currencies). Each subsidiary separately in OneWorld. See `multi-currency-revaluation`.
7. **Recognize Revenue, then Reclassify Revenue** (Advanced Revenue Management). Always in that order. See `revenue-recognition-arm`.
8. **Calculate Consolidated Exchange Rates** (OneWorld with multiple currencies). Marking it complete freezes the period's rates.
9. **Eliminate Intercompany Transactions** (OneWorld with elimination on). Run the Intercompany Reconciliation report first. See `intercompany-transactions`.
10. **Create Period End Journals** (if Period End Journal Entries is on). Required once enabled.
11. **GL Audit Numbering** (if enabled, shown in the last month of its frequency). Assigns the sequence and verifies there are no gaps.
12. **Close.** Click Go To Task on Close, then Close Period. Afterwards the other task icons are inaccessible and nobody can post GL-impacting changes in the period.
13. **Ask before each write.** Locking, running revaluation, recognising revenue, eliminating and closing all change what other users can do or what is posted. Run the first cycle in sandbox. In production, confirm each step with the user, and with the controller for Close.

Copy `templates/period-close-checklist.md` for the runbook, with owner, evidence and date columns.

## Rules
- Tasks are listed in the order they should be done. Oracle's dependency table: the inventory chain follows Lock All, Create Intercompany Adjustments follows Lock All, Revalue follows Create Intercompany Adjustments, Calculate Consolidated Exchange Rates follows Revalue, Eliminate follows Calculate, Create Period End Journals follows Eliminate, GL Audit Numbering follows Lock All, Close follows all primary-book tasks.
- Book-generic tasks apply to every book: the four locks, the four inventory tasks, Create Intercompany Adjustments. Book-specific tasks apply per book: Revalue, Calculate Consolidated Exchange Rates, Eliminate, Create Period End Journals, GL Audit Numbering, Close.
- A period shows closed on the All Books view only when closed in every book. A task done in one book but not all shows In Progress there.
- Quick Close (Allow Quick Close of Accounting Periods preference, Period Closing Management permission) marks tasks complete without running them. Use only when you are certain nothing needs to run. More than 60 periods in one run can hang the system, so batch from the oldest.
- Several tasks can be marked complete without doing the work (intercompany adjustments, revalue, recognise, reclassify, consolidated rates). Complete means a person clicked, not that the work is right. Keep evidence.
- Standard permission for tasks is Manage Accounting Periods at Edit or Full plus Override Period Restrictions. Revalue also needs Currency Revaluation at Create (Full to delete earlier revaluations). Calculate Consolidated Exchange Rates needs Currency. Create Intercompany Adjustments needs Journal Entry. Review Custom GL Plug-ins Executions needs its own permission.
- GL Audit Numbering is required to close the last month of its period when enabled.
- Only controllers and administrators with period-close permission at the parent subsidiary level can select subsidiaries to lock in OneWorld.
- Reopening: Manage Accounting Periods permission. Checklist, arrow icon on Close, Reopen Period, enter a Justification (saved as a user note), Reopen Period again, OK on the warning. Every later closed period reopens automatically. You may have to redo checklist tasks for the reopened period and for those later periods. Tasks added by features enabled since do not appear on the checklist of a reopened period.
- If you reopen, post changes and rerun revaluation after later periods are closed, rerun it for each later period (Oracle, Generating Revaluations).
- Multi-Book Accounting: periods close and reopen per book without touching other books.
- Locking is not closing. Locking stops users without Override Period Restrictions posting. Closing stops everyone, for any date in the period. See `accounting-period-locking`.

## Output
1. The task list for this account in order, with status, what blocks each open task, and whether it is book-generic or book-specific.
2. The first unblocked task and the exact click path.
3. A filled runbook from the template, with owners left blank for the user.
4. For reopening: the periods that will reopen, the tasks to redo, who must approve, the justification text.
5. A line for anything that needs "verify in your account", and a reminder that the accountant sets what must be reviewed.

## Example
Request: "Close for May is greyed out and the checklist shows Calculate Consolidated Exchange Rates In Progress."

Answer shape: check April first, it must be closed for the primary book. Then read the dependency: Calculate needs Revalue Open Foreign Currency Balances complete, and Revalue needs Create Intercompany Adjustments complete. In OneWorld, Revalue must be run for each subsidiary, so one subsidiary left undone keeps it open. In multi-book, a task done in one book shows In Progress on the All Books view. Fix the earliest gap, mark the task complete, work down to Eliminate, Period End Journals, GL Audit Numbering, then Close. Ask the controller before clicking Close Period.
