# SuiteBilling setup and records

All from Oracle's Help Center (see `sources.md`). Menu paths are as Oracle states them. Confirm in your account, since menus change by release.

## Features and preferences

| Step | Where | Notes |
|---|---|---|
| Provisioning | Account representative | Oracle: contact sales or your account representative before enabling |
| Consolidate Projects on Sales Transactions | Setup > Accounting > Accounting Preferences > Items/Transactions | Needed when Projects and Project Management are enabled, before enabling SuiteBilling |
| Employee Commissions | Setup > Company > Enable Features > Employees | Must be off. Existing commission data becomes inaccessible while off |
| Billing features | Setup > Company > Enable Features > Transactions > Billing section | Bill Costs to Customers, Advanced Billing, Charge-Based Billing, Billing Accounts, Billing Operations, Subscription Billing, Advanced Subscription Billing |
| Optional features | Same section | Add-on Items, Time-Based Pricing, Invoice Groups, Commit Plus Overage, Uplift Pricing, Prepaid Usage with Drawdown |

Feature notes from Oracle:
- Charge-Based Billing is needed to see subscription line charge pricing details.
- Add-on Items is needed to create a subscription without a subscription plan or price book. Those two fields lock after save.
- Uplift Pricing requires Time-Based Pricing.
- With Multi-Subsidiary Customer enabled, the billing account field is not filled automatically on the subscription.
- Subscriptions active before Uplift Pricing was enabled cannot use percent uplift in a Modify Pricing change order. Renew them or create a new subscription.

## Setup chapter order (Oracle)
1. SuiteBilling preferences
2. SuiteBilling features
3. Optional preferences
4. Items for subscription plans
5. Revenue recognition configuration for subscription items
6. Subscription plans
7. Price books
8. Price plans
9. Billing accounts

## Records

| Record | What it is | Key rules |
|---|---|---|
| Subscription plan | Template of the items sold, with price book and renewal information | One plan can have several price books |
| Price book | Pricing for the items in a plan | Has a currency. Currency is locked once the first price plan is saved |
| Price plan | Item amounts, tiers, intervals | Every item in the plan needs one. Identical adjacent intervals are merged |
| Billing account | Customer or sub-customer billing details: schedule, addresses, currency | Lists > Relationships > Billing Accounts > New. Start date changes only when no active subscription uses it |
| Subscription | Items, price and quantity for one customer | Transactions > Subscriptions > Create Subscriptions |
| Subscription line | One item on a subscription | Has its own status and its own change orders |
| Charge | Amount created by rating for a line | Stage on the Related Records tab: Ready, Hold, Non-Billable (kept off invoices), Processed. Charge rules set the starting stage |
| Billing operation | Automates rating and invoicing of charges | Rating Run, Bill Run, Credit Memo Run, Group Invoices |

## Price plan fields (Oracle)
- Start interval: Week, Month or Year on the first interval only. First interval always starts at 1.
- Pricing Model: Tiered (incremental quantity, common for recurring) or Volume (aggregate quantity, common for usage).
- Charge Frequency and Repeat Every: annual maximum 10, monthly or weekly maximum 120.
- Prorate By: recurring lines, first interval only. Default Prorate by Day.
- Price tier: Above Quantity (required), Pricing Option (Rate or Fixed Amount), Value (required), Min Amount, Max Amount.
- Discount: percentage with a % sign, or a flat number. Range 0 to 100. No negatives.

## Billing account schedules
Two recurrence patterns: Fixed bill date and Anniversary bill date. A day missing from a month moves to the last day of that month. One recurring invoice per billing account per bill run period. Use separate billing accounts for different schedules, for example annual in advance and usage monthly.

## Limits Oracle states
- 200 lines on the subscription UI.
- Quantity above one billion errors.
- A billing operation may not process a charge created after it started, or more than 100,000 lines.
- Repeat Every and discount ranges as above.
