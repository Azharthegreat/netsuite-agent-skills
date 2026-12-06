# Allocation methods and worked numbers

Formulas are from Oracle's "Entering Landed Cost on a Transaction". Eligible items are those with Track Landed Cost checked.

| Method | Cost allocated to one line |
|---|---|
| Weight | (Weight of item / Total weight of eligible items) x Total landed cost |
| Quantity | (Total landed cost / Number of eligible items) x Line item quantity |
| Value | (Value of the item / Total value of eligible items) x Total landed cost |

Oracle's own pairing: freight by weight, insurance by value. A transaction can use one method.

## Worked example (invented numbers)

Receipt of three eligible lines and one line that does not track landed cost. Landed cost for the Shipping category is 300.00.

| Line | Qty | Unit weight | Line weight | Line value | Tracks landed cost |
|---|---|---|---|---|---|
| Item A | 10 | 2 | 20 | 100.00 | yes |
| Item B | 5 | 4 | 20 | 400.00 | yes |
| Item C | 5 | 1 | 5 | 500.00 | yes |
| Item D | 8 | 3 | 24 | 200.00 | no |

Item D is left out of every calculation.

**By weight.** Eligible weight is 20 + 20 + 5 = 45.
- A: 20 / 45 x 300 = 133.33
- B: 20 / 45 x 300 = 133.33
- C: 5 / 45 x 300 = 33.33
- Sum 300.00 (rounding may leave a cent, check the posting)

**By quantity.** The Oracle formula divides the total by the number of eligible items and multiplies by line quantity. Read "number of eligible items" as total eligible quantity, 10 + 5 + 5 = 20, so each unit carries 15.00. Oracle's standard cost example agrees: a 5.00 cost across total quantity 2 gives 2.50 per item.
- A: 10 x 15.00 = 150.00
- B: 5 x 15.00 = 75.00
- C: 5 x 15.00 = 75.00

**By value.** Eligible value is 100 + 400 + 500 = 1,000.
- A: 100 / 1,000 x 300 = 30.00
- B: 400 / 1,000 x 300 = 120.00
- C: 500 / 1,000 x 300 = 150.00

## Sourcing options for the amount

| Source | Amount used |
|---|---|
| This Transaction | Sum of this transaction's line amounts in the category. Not available with Advanced Receiving |
| Other Transaction | Sum of the sourced transaction's lines in the category |
| Other Transaction (exclude tax) | Same, without tax. Tax treatment depends on Legacy Tax or SuiteTax |

## Per line instead

With Landed Cost Allocation per Line, each line gets its own Landed Cost subrecord with one or more categories and amounts. There is no transaction-level allocation method. Use it when each line has a known charge (a duty rate per product) rather than a shared freight total.

## Checks after saving

- Open the item receipt, Actions > GL Impact. The landed cost posts to the item's asset account and the category's account.
- Inventory Valuation report: landed cost rows carry the transaction id, the category name in Description and a zero quantity.
- Item record: the cost used for the item depends on its costing method. Check the item's cost after the next costing run. How each costing method shows the change is not covered in the pages used. Verify in your account.
