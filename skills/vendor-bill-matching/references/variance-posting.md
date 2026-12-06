# Vendor bill variances: posting reference

## Example Oracle gives

| Document | Price | Quantity | Exchange rate | Journal |
|---|---|---|---|---|
| Purchase order | 5 | 100 | 0.50 | none |
| Item receipt | 4.5 | 98 | 0.52 | DR Inventory Asset 229.32, CR Accrued Purchases 229.32 |
| Vendor bill | 6 | 105 | 0.60 | DR Accrued Purchases 378.00, CR Accounts Payable 378.00 |

Remaining in Accrued Purchases: 378.00 minus 229.32 = 148.68. The variance journal clears it.

## Variance journal
- Debit Accrued Purchases.
- Credit Exchange Rate Variance, Bill Quantity Variances, Vendor Bill Price Variances (the accounts picked on the item record).

Formulas Oracle gives (VB = vendor bill, IR = item receipt, Val = value, Qty = quantity):
- Bill Price: VB Qty x ((VB Val / VB Qty) - (IR Val / IR Qty)) x ((VB Value x VB Average FX) / VB Val)
- Bill Quantity: (VB Qty - IR Qty) x (IR Val / IR Qty)
- Exchange Rate: VB Qty x (IR Val / IR Qty) x (((VB Val x VB Average FX) / VB Val) - ((IR Val x IR Average FX) / IR Val))

Without Match Bill to Receipt, receipt and bill figures are sums across all receipts and bills linked to the PO line. With it, receipts are summed per bill line.

## Two methods

| | Based on bill lines | Based on PO lines |
|---|---|---|
| PO line setting | Match Bill to Receipt ticked | Not ticked |
| Post Vendor Bill Variances, Transaction Type | Bill (optional Open or Paid in Full status, Include Bills Without Receipts) | Purchase Order |
| When | Purchase spans several periods | PO fully received and billed, or open lines closed |
| Receipts on bill | Chosen in the Receipts column | Not required |
| Receipt costing in the Oracle example | Any | Receipts at standard cost |

## Posting steps
1. Transactions > Payables > Post Vendor Bill Variances.
2. Posting period and date. OneWorld: subsidiary.
3. Transaction Type, Vendor, and for Bill: Transaction Status, Include Bills Without Receipts.
4. Select each transaction. Click Create Journal Entries.
5. Check the Results page and the Status page (same menu path) for percent complete.

## Preconditions
- Advanced Receiving on.
- Variance accounts on every item involved.
- Posting period open. A/P not locked.
- Receipts linked to the bill when using bill lines.

## After posting
- The PO, receipts and bills involved cannot be changed. Void or delete the variance journal to edit.
- Bill form: add the Bill Variance Status column (Customize Form, Items subtab, Show). Values: No Variances, Journal Not Posted, Journal Posted.

## Without Advanced Receiving
Receiving and billing are combined and the bill is created with the receipt. Oracle's variance topic requires Advanced Receiving for posting to variance accounts. Plan a different control for price differences, for example a PO price check at entry.
