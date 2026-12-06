# Customer deposits: GL effect and balances

## GL effect

Oracle's Customer Transaction GL Impact page shows:

| Record | Debit | Credit |
|---|---|---|
| Customer deposit | Undeposited Funds (or the bank account chosen) | Customer Deposits (liability) |
| Sales order | none | none |

Oracle's pages read do not describe the posting of the Deposit Application or of a customer refund that refunds a deposit. A third-party walkthrough lists a debit to Customer Deposits against a credit to Accounts Receivable for the application, and a debit to Accounts Receivable against a credit to cash for the refund. Treat that as unconfirmed and read the GL Impact on your own records (open the record and use its GL Impact view).

Process guide only. Confirm treatment with the accounting owner.

## Where a deposit appears

| Place | What it shows |
|---|---|
| Customer record > Financial subtab | Customer Deposit Balance, the total of unapplied deposits |
| Deposit record > Applied To subtab | Dates and amounts applied |
| Customer payment > Apply > Deposits subtab | Open deposits available to apply |
| Make Deposits > Payments subtab | The deposit, if it was posted to Undeposited Funds |
| Customers > Accounts Receivable > Record Customer Deposits > List | All deposits |

## Balance by sales order (Oracle's use case)

Oracle's "Track Customer Deposit Balances" uses:

- Two transaction body fields on sales orders: Amount Deposited and Balance Remaining (Currency, Store Value on, Applies To Sale, Display Type Inline Text).
- A saved search over deposits, deposit applications and the order, with formulas such as `case when {type}='Customer Deposit' then {appliedtotransaction} when {type}='Deposit Application' then {createdfrom.salesorder} when {type}='Sales Order' then 'Sales Order #'||{number} end`.
- User Event scripts (afterSubmit on sales order, customer deposit, customer refund, deposit application) that recompute the two fields.

The page's own sample code contains inconsistencies (different filter names in different scripts, double `run()` calls). Review before deploying. Deploy in Testing status in a sandbox first.

A lighter route: a saved search or SuiteQL query that sums deposits by customer, as in `templates/deposit-balance.sql`, with no scripts.

## Reconciliation checks

1. Sum of unapplied deposits should equal the balance on the Customer Deposits liability account for the same date range, subject to currency and period filters.
2. Deposits recorded to Undeposited Funds that never reach a Make Deposits record keep the Undeposited Funds balance high.
3. A refunded deposit shows a Deposit Application linked to a Customer Refund. A deposit with a refund but no application, or the reverse, points to a deleted record.
4. Order-linked deposits on a Closed or Canceled order are free to apply elsewhere. Check they were.

## Common pitfalls

| Pitfall | Why |
|---|---|
| Sales order balance unchanged after deposit | Standard order does not net deposits. Use custom fields or a search |
| Deposit cannot go to another invoice | It was created with Create Deposit and is linked to that order |
| Deposit missing on payment Deposits subtab | Currency mismatch, already applied, or the order is not Billed, Canceled or Closed |
| Customer changed on deposit | Not possible after save. Delete and recreate only after checking applications |
| Refund edit blocked | Refund with a deposit application cannot change the application |
| Deposit status Unapproved payment | Card or payment failed. Do not apply it |
| Integration rejects deposit | Both a payment method and a deposit mapped to one order |
