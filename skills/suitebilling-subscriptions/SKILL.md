---
name: suitebilling-subscriptions
description: Explains NetSuite SuiteBilling for consultants and admins. Covers the features and preferences to enable, subscription plans, price books and price plans, subscriptions and subscription lines, change orders, billing accounts, charges, rating runs, billing operations and usage records, and the setup mistakes that block activation or invoicing. Use when a subscription will not activate, charges are missing or on hold, a billing operation creates no invoice, a change order is rejected, or someone asks how SuiteBilling fits together.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# SuiteBilling Subscriptions

SuiteBilling is a stack of records that must exist in a set order: items, a subscription plan, a price book with a price plan for every item, a billing account, then the subscription. People skip a step, the subscription saves as Draft and never activates, or it activates and no invoice appears because nobody ran a rating run and a bill run. This skill gives the order, the lifecycle, and the checks for each failure.

SuiteBilling is for services and non-inventory items sold over time. Oracle says it is not for physical inventory items.

## When to use
- A subscription stays in Draft or Pending Activation and the Activate button is missing.
- Charges are missing, on Hold, or negative.
- A billing operation runs and creates no invoice, or only some.
- A change order will not save (suspend, modify pricing, terminate, renew).
- Someone needs the setup order, the features to enable, or how usage is billed.

## Workflow
1. **Confirm the feature is provisioned.** Oracle says to contact your NetSuite account representative to provision SuiteBilling before you enable it. Do not assume the checkboxes exist.
2. **Check the pre-enable preferences.** If Projects is enabled, set Consolidate Projects on Sales Transactions (Setup > Accounting > Accounting Preferences, Items/Transactions subtab) before enabling the features. Employee Commissions must be disabled (Setup > Company > Enable Features, Employees subtab). Disabling it hides existing commission data, so ask before changing it.
3. **Check the features** (Setup > Company > Enable Features, Transactions subtab, Billing section): Bill Costs to Customers, Advanced Billing, Charge-Based Billing, Billing Accounts, Billing Operations, Subscription Billing, Advanced Subscription Billing. Optional ones that change behaviour: Add-on Items, Time-Based Pricing, Invoice Groups, Commit Plus Overage, Uplift Pricing, Prepaid Usage with Drawdown. Full notes in `references/setup-and-records.md`.
4. **Walk the build order.** Items for subscription plans, revenue recognition setup for those items, subscription plan, price book, price plan for every item, billing account. Oracle's Setup chapter lists exactly this order.
5. **Check the price book.** Every item in the plan needs a price plan. The price book currency cannot change after the first price plan is saved. Pricing model is Tiered or Volume. Repeat Every maxes at 10 for annual and 120 for monthly or weekly.
6. **Check the billing account.** It must match the subscription's customer, currency and subsidiary, and it is required to activate. Subsidiary and currency become read-only once it is chosen.
7. **Create and activate the subscription** (Transactions > Subscriptions > Create Subscriptions). Every line must be Pending Activation before the Activate button appears. Optional lines in Not Included must be set to Include first. Then apply the activation change order.
8. **Make later changes with change orders**, never by editing an active subscription. See `references/lifecycle-and-change-orders.md`.
9. **Rate and bill.** Saving a change order starts a rating run automatically. Otherwise run Transactions > Billing > Process Billing Operations with Rating Run, then Bill Run for invoices, or schedule it under Schedule Billing Operations.
10. **Usage.** Enter usage at Transactions > Subscriptions > Create Usage. Usage and overage bill in arrears, so they invoice only after the usage exists and a rating run has processed it.
11. **Stop before writing.** Creating subscriptions, running billing operations, voiding usage and saving change orders all post charges or invoices. Run them in a sandbox first and ask before doing any of them in production.

## Rules
- A new subscription starts as Draft or Not Included. Draft subscriptions do not affect revenue or charges.
- After the first save, customer, currency and subsidiary on a subscription cannot be changed. Create a new subscription instead.
- Discounts are applied directly only in Draft or Pending Activation. On an Active subscription use a Modify Pricing change order.
- One change order of a given type per subscription line per date. Terminate takes effect at the end of the day, the others at the start.
- Modify Pricing needs an effective date after the activation date. Suspended lines cannot be modified until reactivated.
- Renew change orders cannot be deleted and are editable only before the renewal start date.
- A backdated Terminate change order cannot be edited or deleted.
- Rating is asynchronous. A draft subscription synchronised with a sales order may show stale totals until you resynchronise.
- Suspend places affected charges On Hold. If earlier charges were already invoiced, negative charges can result.
- A usage charge cannot be deleted after a rating run. Void it.
- Usage records do not support user event scripts.
- A billing operation can miss work: a charge created after it started, or more than 100,000 lines. Run it again or schedule it later.
- The Subscription UI has a 200-line limit. Over it, create, edit and save slow down. Quantity values above one billion cause an error.
- Revenue for a subscription line cannot be recognised until its activation change order exists.
- Billing accounts cannot be deleted after save, and the subsidiary cannot be removed from the customer.
- Role access: only a System Administrator can create custom SuiteBilling records and templates, per Oracle. Check role permissions before blaming data.

## Output
1. The setup order with a tick or gap against each step for the account in question.
2. For a failure: the status of the subscription and each line, the missing prerequisite, and the page in the Help Center that states the rule.
3. For a build: the plan, price book and price plan layout in a table, and the billing account settings.
4. A sandbox test plan: one subscription, one change order, one rating run, one bill run, with what to look at after each.
5. A line for anything left as "verify in your account".

## Example
Request: "The subscription saved but there is no Activate button."

Answer shape: open the subscription and read each line's status. The Activate button shows only when every line is Pending Activation. Lines in Draft need to be moved to Pending Activation one at a time and saved, and optional lines in Not Included need the Include box checked first. If all lines are Pending Activation and the button is still missing, check that a billing account is set and matches the customer, currency and subsidiary, because Oracle states it is required to activate. Then activate on the Subscription Change Order - Activate page by ticking Apply on each line. Do it in sandbox first, since activation generates charges.
