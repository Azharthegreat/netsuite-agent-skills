# Reconciliation and elimination reports

## Intercompany Reconciliation report

Reports > Financial > Intercompany Reconciliation. Run it before elimination, with the date range on the period being closed. Run it during the month too, not only at month end.

Set Report by Period to Financials Only or Never in your analytics preferences, because the report has no Period filter. Date comes from the purchase order's posting period or date for pairs, the sales order date for unmatched sales orders, and the invoice, bill or payment date for stand-alone items.

| Section | Meaning | Usual cause | Fix |
|---|---|---|---|
| Unlinked Orders and Returns | No counterpart in another subsidiary | Sales order never generated, order rejected, order pending approval | Generate or manually create the sales order from Manage Intercompany Sales Order |
| Mismatched Amount | Paired transactions with different amounts (also flags currency differences) | Edited one side after pairing, different currency | Align the amount or currency on the side that was edited |
| Mismatched Inventory Item Quantities | Paired quantities differ. Rates on paired inventory orders are always equal so only quantity is checked | Partial fulfilment or receipt on one side | Compare item fulfilment vs invoice, item receipt vs bill, item receipt vs item fulfilment |
| Mismatched Billing | Billed on the purchase order's bill differs from billed on the sales order's invoice | One side billed partially | Bill the other side to match |
| Standalone Transactions | Billing and payment transactions not tied to an order | Direct invoice or bill, intercompany payment | Pair with Paired Intercompany Transaction, or confirm they are meant to stand alone |

Sign convention: reversing transactions (return authorizations, credit memos, refunds on the purchasing side, vendor return authorizations and bill credits on the sales side) show as negative.

Columns pair a Purchasing side (Subsidiary, Vendor, Trans, Type, Date, Currency, Amount, Billed Amount) with a Sales side (Subsidiary, Customer, Trans, Type, Date, Currency, Amount, Amount Billed). The Trans columns drill down.

Scope per Oracle: purchase and sales orders, item fulfilments and receipts, vendor bills and invoices, vendor return authorizations and return authorizations, vendor credits and credit memos, customer and vendor payments. With Multi-Book Accounting you can run it for any book enabled for consolidation.

## Intercompany Elimination report

Reports > Financial > Intercompany Elimination (needs Automated Intercompany Management). Audit trail of source transactions marked for elimination and the elimination journals created. You can also open the Eliminate Intercompany Transactions task for the period, or use the Intercompany Elimination dataset in SuiteAnalytics.

## Elimination run

- Runs after Revalue Open Foreign Currency Balances and Calculate Consolidated Exchange Rates on the Period Close Checklist. It is not the last task: Create Period End Journals depends on it, and Close comes after all primary-book tasks (Oracle, Closing Tasks and Their Dependencies).
- Creates elimination journals for every intercompany journal line with Eliminate checked, and a reversing journal for intercompany lines that post to Intercompany Receivables and Payables.
- Exchange rate differences between the original journal and the elimination journal go to CTA-E.
- Book-specific with Multi-Book Accounting.
- Rerun behaviour and Key Points for Running Intercompany Elimination (bridgehead_N1498454.html) were not read. Verify in your account before rerunning for a period that has already been eliminated.

## Quick triage when a balance remains after elimination

1. Is the account flagged Eliminate Intercompany Transactions?
2. Was the transaction posted before the flag was set? (History is not marked.)
3. Does Due To/From Subsidiary match the entity's Represents Subsidiary?
4. Was the transaction an order that was never billed or invoiced? (Orders are non-posting.)
5. Was elimination run before revaluation or consolidated rate calculation?
6. Is the remaining balance a revaluation line? (See the inconsistency note in SKILL.md.)
7. Is the period locked or closed, blocking a corrected journal?
