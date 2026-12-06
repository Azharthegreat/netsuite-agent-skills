# Paying expense reports, advances and corporate cards

## Where the money goes

1. Entry: the total sits in the unapproved non-posting account. No accounting impact.
2. Accounting approval: a bill is created and the expense reaches the books. The report posts to the earliest open period, so a report dated in a closed period lands in the first open one.
3. Payment: pay the bill, or pay through payroll.

Oracle does not publish the status names after accounting approval on the pages used here. Brazil Hub documentation shows Approved by accounting and Paid in full for its own flow. Do not assume the same labels everywhere. Verify in your account.

## Paying through accounts payable

- Transactions > Payables > Pay Bills. Oracle's payroll page writes it as Transactions > Pay Bills. The Payables level is the path given on Oracle's Paying Bills to Multiple Vendors page.
- Needed for partial payments, or for paying on a date other than the regular pay date.
- When you create a bill payment for an expense report, the Currency field offers only the currencies on the employee's record.
- With several payable accounts and no default, the report needs its Account set before accounting approval can finish.

## Paying through payroll (SuitePeople U.S. Payroll)

- Set Pay Expenses on Paychecks at Setup > Payroll > Set Up Payroll.
- Create a payroll item at Lists > Employees > Payroll Items with Item Type Earning:Expense and Pay Code Nontaxable Reimbursement. Add it to each employee under Payroll > Earnings.
- Pays the full report. No partial payment.
- Works only if the reimbursement currency is United States Dollars.
- Earning:Expense items do not change gross pay. They are added to net pay.
- Posting: the default payable account for expense reports is debited and the payroll funding account is credited.

## Advances

- Expense Reports creates an Other Current Asset account for advances paid.
- On the report, the employee enters any advance that should be applied against reimbursement. The SuiteTax form labels the field Advance To Apply.
- Preference: Default Advance to Apply Account for Expense Reports (Time & Expenses subtab). Oracle warns that unapplied advances paid before the change stay debited from Advances Paid, later reports credit the new account, and the ledger can go out of balance. Manual journal entries then correct it. Talk to your accountant first.
- How an advance is first paid to the employee (check, payroll or bill): not covered by the pages used. Verify in your account.

## Multi-currency

- Needs the Multiple Currencies feature.
- Employee record: Lists > Employees, Edit, Human Resources, Expense Report Currencies. Add currencies, then set Default Currency.
- On the report, Use Multi Currency adds Foreign Amount, Currency and Exchange Rate to the Expenses sublist.
- The Currency on the report sets the reimbursement currency.
- Rates shown while entering are estimates. Reimbursement uses rates at the time of reimbursement.
- Foreign Amount Change preference: recalculate by exchange rate or by base currency.
- Limit checks happen in the employee's currency.

## Corporate cards

- Import path: Transactions > Bank > Banking Import History, upload with profile type Corporate Card Expenses and connectivity method Manual Import. A financial institution record and a format profile must exist first.
- Cardholders are matched to employees by cardholder name or employee ID, as the profile defines. Unmatched charges: an administrator edits the imported transaction on Transactions > Employees > Imported Employee Expenses and picks the Employee.
- Employees: Imported Employee Expenses, check Select, Add to New Expense Report. Only status Ready can be added to a new report. Ignore selected hides a charge from the add list.
- Oracle advises against a single import over 10,000 corporate card transactions.
- Automatic daily import exists for American Express through a SuiteApp. Other cards import manually.
- Whether charges from different cards can share one report: not stated on the page used. Verify in your account.
- Imported employee expenses are not supported in the NetSuite for Mobile app.
- Default Account for Corporate Card Expenses preference picks the default account for card expenses when more than one credit card account exists.
