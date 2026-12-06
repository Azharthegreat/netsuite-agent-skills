# Subscription lifecycle, change orders, rating and billing

## Statuses Oracle names
Draft, Not Included, Pending Activation, Active. A suspended line has the Suspend change order applied. Terminated lines accept no further change orders after the termination date. A "closed subscription" topic exists in Oracle's chapter and is not summarised here (verify in your account).

## Activation sequence
1. Open the subscription. For optional lines in Not Included, check Include on the Lines subtab.
2. Move each line from Draft to Pending Activation and save.
3. Click Activate. On the Subscription Change Order - Activate page, check Apply for each line and save.

Charge behaviour around activation (Oracle):
- Lines with a First Bill Date: first service period charges are generated before activation, later ones sit on Hold until activation.
- Lines without a First Bill Date: no charges until activation.
- Usage lines: no charges before activation, and they cannot have a First Bill Date.
- First Bill Date must be before the subscription end date.
- Days prior to Subscription start date must be between 365 days before and 365 days after the line start date.

## Change order types

| Type | Purpose | Gotchas |
|---|---|---|
| Activation | Begins the subscription or lines | Date can be past or future. Delete allowed unless other change orders exist, and deleting it removes its charges |
| Modify Pricing | Tiers, rates, uplift, discounts, quantity on active lines | Effective date after activation date. Saving updates charges. Delete removes its changes to charges |
| Suspend | Pause until reactivated | Usage line needs its usage multiplier line suspended too. Cannot suspend an already suspended line. Charges go On Hold |
| Reactivate | Restore a suspended line to Active | Cannot reactivate an Active line |
| Renew | Restart at end of term | Cannot be deleted. Editable only before renewal start date |
| Terminate | End a line at end of day on the effective date | Only Active, Pending Activation or Suspended lines. Backdated Terminate is locked |

Shared rules:
- One change order of a given type per line per date.
- Change orders can be created in any order unless a later one conflicts with an earlier one. Examples Oracle gives of conflicts: Reactivate on an Active line, Modify Pricing on a Suspended line, Terminate on a line with a later Suspend or Modify.
- After a quantity change order, wait at least 24 hours before another on the same line (Oracle, rating runs topic).

## Rating and billing

Rating creates charges from quantity, price plan and price book, usage, the subscription effective date, and subscription and line status.

Ratable events: activating, reactivating, renewing, suspending or terminating a line, changing quantities or rates, saving a change order. Each starts a rating run automatically.

| Task | Path | Options |
|---|---|---|
| Run now | Transactions > Billing > Process Billing Operations | Rating Run, Credit Memo Run, Bill Run, Group Invoices, Do Not Apply Grouping for Bill Run |
| Schedule | Transactions > Billing > Schedule Billing Operations | Name, schedule, Bill Run, billables, accounting, communication |

Grouping: you cannot group invoices by PO number. To group without billing sales orders, clear Bill Run.

Oracle's manual rating-run use cases: a price change, an early cancel that needs a credit memo, a change order that needs manual charges.

## Usage
- Transactions > Subscriptions > Create Usage. Fields: Customer (optional), Item (optional), Subscription Plan (optional), Subscription, Subscription Line, Quantity, Usage Date.
- One-time, commitment and recurring charges bill in advance. Usage and overage bill in arrears.
- Commit plus overage: overage is created only after a rating run. Usage inside the commitment creates no charge.
- Void a usage charge after rating. You cannot delete it.

## Common failures

| Symptom | Likely cause (from Oracle's pages) | Check |
|---|---|---|
| No Activate button | A line is not Pending Activation, or an optional line is still Not Included | Lines subtab, status of each line |
| Cannot activate | No billing account, or it does not match customer, currency and subsidiary | Billing account on the subscription |
| Subscription plan list is empty | Plans shown depend on the billing account, and only price books matching the currency appear | Currency and subsidiary on billing account |
| Cannot save price book | Item without a price plan | Every item has a price plan |
| Wrong currency on price book | Locked after first price plan save | Copy the price book with Make Copy for another currency |
| No charges after activation | Line has no First Bill Date, or rating has not run | Related Records, charge stage. Run a rating run |
| Charges stay On Hold | Suspended line, or later charges before activation | Line status |
| Bill run creates no invoice | Bill Run box not checked, or the charge was created after the operation started | Re-run, check options |
| Change order rejected | Same type already on that line and date, or a conflict with an earlier change order | Change order list for the line |
| Revenue not recognised | No activation change order for the line | Line change orders |
| Billing account will not process | Charge created after billing started, or over 100,000 lines | Run again or schedule later |
