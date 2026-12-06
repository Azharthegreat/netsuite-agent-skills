# Rule and item design

From Oracle's Revenue Recognition Rule Field Reference and Item Configuration for ARM. Rules live at Revenue > Non-Transaction Revenue Recognition Records > View Revenue Recognition Rules > New.

## Valid pairings

| Item: Create Revenue Plans On | Rule: Amount Source | Rule: Rev Rec Start Date Source | Other needs |
|---|---|---|---|
| Revenue Arrangement Creation (default) | Event-Percent based on amount | Arrangement Transaction Date (default) | Plans can also be created manually once the arrangement exists |
| Billing | Event-Percent based on amount | Event Date | A new actual plan can be created for each billing event |
| Fulfillment | Event-Percent based on quantity | Event Date | Advanced Shipping, and Can Be Fulfilled/Received on the item |
| Project Progress | Event-Percent Complete | n/a (other rule fields become read-only) | Projects feature |
| Project Revenue Event | per Oracle project pages | per Oracle project pages | Do not use with Custom method |
| Subscription Events | Event-Percent based on amount | Subscription Event Start Date, or Event Date | SuiteBilling. Plans have no start or end dates |

Combinations not listed are supported but may produce unexpected results (Oracle). Forecast plans always use the revenue element's Revenue Amount.

## Recognition methods

| Method | Behaviour |
|---|---|
| Straight-line, by even periods | Equal amounts, no day proration |
| Straight-line, prorate first and last period | Middle periods equal, first and last prorated by days |
| Straight-line, using exact days | Per-period amount by days in the period, so amounts differ |
| Straight-line, prorate first and last (period-rate) | Partial first and last each count as one period, others even |
| Custom | Lines define uneven periods and amounts. Percentages must total 100 |

## End date sources

- Rev Term in Months (default): needs Term in Months. A mid-month start ends mid-month.
- Rev Term in Days: needs Term in Days.
- Recognition Period: needs Recognition Period. Ends on the last day of the period.
- Revenue Element End Date: manual. No plan until a date exists.
- Arrangement Transaction Date, Event Date or Source Date matching the start source: recognises revenue immediately.

End Date Change Impact applies only when the end date alone changes: Update Remaining Periods Only (default) or Update All Periods (catch-up or claw-back lands in the current period).

## Offsets

- Period Offset shifts the whole schedule forward. Period count unchanged.
- Start Offset delays the start, shortens the schedule, keeps the same end date. Needs at least one more period than the offset.
- Initial Amount: percent or fixed amount in period one, remainder by the method. Example from Oracle: 25 percent of 1,200 over 12 periods gives 300 in period one, then 900 over 11 periods.

## Reforecast Method

Next Period, Remaining Periods, Last Period or Manual (Manual needs Recalculation Adjustment Period Offset, which cannot be negative). Without a method, forecast plans cannot be recalculated.

## Item settings checklist (template)

| Field | Where | Value to record |
|---|---|---|
| Revenue Recognition Rule | Revenue Recognition/Amortization subtab | rule name |
| Rev Rec Forecast Rule | same | rule name, not percent complete |
| Create Revenue Plans On | same | one option from the table above |
| Allocation Type | same (Revenue Allocation only) | Normal, Exclude or Software |
| Revenue Allocation Group | same (Revenue Allocation only) | group name |
| Permit Discount | same (Revenue Allocation only) | As Allowed or Never |
| Direct Revenue Posting | same | normally cleared |
| Deferred Revenue Account | Accounting subtab | type Deferred Revenue |
| Income Account | Accounting subtab | required for recognition |
| Intercompany Deferred Revenue Account | Accounting subtab | OneWorld with Automated Intercompany Management only. Account needs Eliminate Intercompany Transactions checked |

## Rule change hygiene

- Existing plans are not rewritten by editing a rule. Verify in your account which plans pick up a changed rule before editing one that is in use. Safer: create a new rule and assign it to the item for future sales.
- Test one item and one customer in sandbox, run both updates, read the plan, then roll out.
