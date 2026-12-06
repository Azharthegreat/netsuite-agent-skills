# Expense reports setup checklist

Do this in sandbox first. Tick each line only after you have looked at the screen.

## Features
- [ ] Setup > Company > Enable Features, Employees subtab: Expense Reports.
- [ ] Same subtab: Approval Routing (only if you want limit-based routing).
- [ ] Multiple Currencies, if employees file foreign currency reports.
- [ ] OneWorld only: Intercompany Time and Expense, and the Intercompany Expenses preference (Disallow, Allow, Allow and Adjust).

## System accounts
Enabling Expense Reports creates an Other Current Asset account for advances paid, a non-posting account for unapproved reports, and an Accounts Payable account for expense reports. Confirm they exist in the chart of accounts. Do not rename them without a reason.

## Preferences (Setup > Accounting > Preferences > Accounting Preferences, Time & Expenses subtab)
- [ ] Automatically Notify Supervisor.
- [ ] Default Payable Account for Expense Reports. Shown only with more than one payable account. In OneWorld set it per subsidiary on Setup > Company > Subsidiaries, Preferences subtab.
- [ ] Default Account for Corporate Card Expenses. Shown only with more than one credit card account.
- [ ] Default Advance to Apply Account for Expense Reports. Read Oracle's warning first. Leave it alone if you are unsure.
- [ ] Allow Non-Reimbursable Expenses.
- [ ] Combine Detail Items on Expense Reports. This can change line order.
- [ ] Foreign Amount Change (recalculate by exchange rate or by base currency).
- [ ] Show Warning Message for Taxable Expense Lines Without Receipt.

## Expense categories
Setup > Accounting > Expense Categories > New.

| Field | Note |
|---|---|
| Name | Shown to the employee on the line |
| Description | Appears in the category list |
| Expense Item | Only needed with Charge-Based Billing |
| Expense Account | Where the line posts. Create accounts at Lists > Accounting > Accounts > New |
| Personal Corporate Card Expense | Personal spend on a corporate card. Uses other asset accounts only. Disabled unless the expanded account list preference is on |
| Rate is Required | Amount is Quantity times Rate. A default rate is entered |
| Subsidiaries | OneWorld. Limited to subsidiaries the account or item allows |

Employees cannot create categories while entering a report. Inactive handling on the category form: verify in your account.

## Employees
- [ ] Supervisor set.
- [ ] Expense Limit set (or left empty on purpose).
- [ ] Expense Approver set where the supervisor should be skipped.
- [ ] Expense Approval Limit set on everyone who approves.
- [ ] Employee Center role given to every approver who approves from the Employee Center.
- [ ] Foreign currency: Lists > Employees, Edit, Human Resources, Expense Report Currencies: add each currency and set Default Currency.

## Roles
- [ ] Accounting approver role: Expense Report permission Edit or Full, Restrict Time and Expense preference False, in one of the supported centers.

## Test plan
1. Report under the Expense Limit: approved automatically.
2. Report over the limit, approver limit high enough: lands with the approver.
3. Report over every limit: alert shown.
4. Accounting approval: bill appears, GL Impact looks right, period is the one you expected.
5. Foreign currency report: lines in the chosen currency, payment currency offered from the employee record.
