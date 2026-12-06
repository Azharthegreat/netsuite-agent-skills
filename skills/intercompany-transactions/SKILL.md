---
name: intercompany-transactions
description: Sets up and troubleshoots NetSuite OneWorld intercompany: intercompany customers and vendors (Represents Subsidiary), intercompany accounts, paired intercompany purchase and sales orders, standard and advanced intercompany journal entries, Automated Intercompany Management, the Eliminate Intercompany Transactions close task, and the Intercompany Reconciliation report. Use when an intercompany order will not pair, a journal will not balance by subsidiary, elimination leaves a balance, or the Eliminate box and Due To/From Subsidiary disagree. Configuration and process guide, not accounting advice.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Intercompany Transactions in OneWorld

Subsidiary A buys from subsidiary B. Two orders, two invoices, two sides of the books, and at consolidation the amounts should vanish. They do not, because one side has no pair, the entity represents the wrong subsidiary, the account was never flagged for elimination, or the journal was entered with the wrong Due To/From Subsidiary. This skill sets the plumbing up in the right order and reads the reports that show where it leaks.

This is a configuration and process guide. It is not accounting or tax advice. Confirm intercompany pricing, transfer pricing, elimination treatment and consolidation with your accountant.

## When to use
- An intercompany purchase order stays Pending or Rejected and no sales order pairs with it.
- An intercompany journal will not save, or warns that it does not balance between subsidiaries.
- The Eliminate Intercompany Transactions task runs but the intercompany accounts still carry a balance on the consolidated trial balance.
- Setting up intercompany customers, vendors and accounts for a new subsidiary.
- Deciding between a standard journal, an advanced journal and a pair of orders for an intercompany event.

## Workflow
1. **Confirm the set-up level.** OneWorld is required. Check whether Automated Intercompany Management is enabled (Setup > Company > Enable Features, Accounting subtab, Advanced Features). If it is not, elimination is manual. Enabling it cannot be reversed, and elimination subsidiaries must exist under the root before it is enabled. Ask the user before enabling, and do it in sandbox first.
2. **Pick the mechanism for the event.**
   - Goods or services sold between subsidiaries: intercompany purchase order paired with an intercompany sales order, then bill and invoice.
   - One-off charge, allocation, loan or reclass: advanced intercompany journal entry.
   - Invoice in one subsidiary matched to a bill in another with no order: stand-alone invoice and bill, linked with Paired Intercompany Transaction.
3. **Check intercompany accounts.** Each account used must have Eliminate Intercompany Transactions checked. Create new intercompany A/R and A/P accounts rather than reusing ones that hold non-intercompany balances. Item income and expense accounts used on intercompany items need the box checked too. Editing an account does not mark history: old transactions must be edited to be included.
4. **Check intercompany entities.** Each non-elimination subsidiary needs an intercompany customer and vendor with Represents Subsidiary set. One entity can represent one subsidiary only, so a subsidiary trading with three others needs separate records. Default Receivables Account on the customer must be an intercompany receivable account, Default Payables Account on the vendor an intercompany payable. Since 2020.2, NetSuite can generate and maintain these when Multi Subsidiary Customer (and Multi-Currency Customer and Vendor for multiple currencies) are on. Otherwise create them by hand.
5. **Orders.** Create the intercompany purchase order in the buying subsidiary. Generate the sales order from the Manage Intercompany Sales Order page so the pair links and Intercompany Status becomes Linked. For arm's length inventory transfers the sales order must be generated, not created by hand. Rejected means the pair could not be formed, usually a subsidiary, currency or amount mismatch.
6. **Journals.** For advanced intercompany journals: first line subsidiary equals the header subsidiary. Debits and credits must balance by subsidiary. Amounts between subsidiaries may differ (a warning, click OK to save). Auto Balance adds the offsetting lines using the default ICJE receivables and payables accounts from accounting preferences. Details in `references/journal-rules.md`.
7. **Eliminate flag.** With Automated Intercompany Management, an intercompany account on a line sets Eliminate. Due To/From Subsidiary must match the subsidiary the entity in Name represents, or elimination cannot run.
8. **Reconcile before elimination.** Run Reports > Financial > Intercompany Reconciliation for the period. Fix unlinked orders, mismatched amounts, mismatched quantities and mismatched billing first. See `references/reconciliation-guide.md`.
9. **Eliminate in the right slot.** On the Period Close Checklist, run Revalue Open Foreign Currency Balances and Calculate Consolidated Exchange Rates first, then Eliminate Intercompany Transactions. Create Period End Journals (if enabled) and Close come after it. It is book-specific with Multi-Book. See `period-close-checklist`.
10. **Review the result.** Reports > Financial > Intercompany Elimination lists source transactions and the generated elimination entries. Ask the user before running elimination in production.

## Rules
- Pairing a stand-alone invoice with a bill uses the Paired Intercompany Transaction field. It is not for the order workflow. Orders are checked by the Intercompany Reconciliation report.
- On a form, pick subsidiary first, then entity, then currency, or the pairing list shows the wrong set. Pending-approval and voided transactions never appear.
- You cannot delete a paired transaction. Clear the pairing first.
- A sales order is non-posting. Its lines are identified for elimination only when it is invoiced. Same for purchase orders and bills.
- An entity on a line using an intercompany receivable or payable account is mandatory.
- Scripts and workflows written for regular intercompany journals do not run on advanced intercompany journals. Write separate ones.
- Elimination journals post exchange rate differences to the Cumulative Translation Adjustment-Elimination (CTA-E) account, which appears only after a qualifying transaction is eliminated.
- The Intercompany Reconciliation report has no period filter. Set Report by Period to Financials Only or Never to run it.
- Viewing another subsidiary's purchase order needs Allow Cross-Subsidiary Record Viewing and view access to Purchase Order. Generating a sales order needs create or full on Sales Order.
- With intercompany journals across subsidiaries with different base currencies, the GL impact can differ per subsidiary because of revaluation.
- Oracle's pages are inconsistent on revaluation gains and losses on intercompany A/R and A/P: the revaluation page says gains and losses on transactions and accounts marked for elimination are not eliminated, the elimination overview says revaluation lines linked to an intercompany transaction are marked for elimination. Test one case in sandbox and read the Intercompany Elimination report.

## Output
1. The intercompany setup state: feature on or off, accounts flagged, entities present per subsidiary pair, form fields added (Represents Subsidiary, Paired Intercompany Transaction, Eliminate).
2. For a failing item: the cause (unpaired order, wrong represents-subsidiary, unflagged account, journal imbalance, wrong Due To/From) with the record and field.
3. The fix as a menu path and field, sandbox first.
4. The reconciliation and elimination order for the period.
5. A line for anything that needs "verify in your account".

## Example
Request: "Elimination ran for March but Intercompany Receivable still shows 45,000 in the consolidated trial balance."

Answer shape: run the Intercompany Reconciliation report for March. Check, in this order: the receivable account has Eliminate Intercompany Transactions checked now, but the 45,000 was posted before it was ticked (history is not marked, edit those transactions); a journal line has Due To/From Subsidiary that differs from the subsidiary the entity represents; an unlinked sales order was invoiced in one subsidiary only; the elimination task ran before the March revaluation or consolidated rates were completed. Read the Intercompany Elimination report to see which lines were picked up. Fix in sandbox, ask before rerunning elimination in production, and have the accountant confirm the treatment.
