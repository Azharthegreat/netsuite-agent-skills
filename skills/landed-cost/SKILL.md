---
name: landed-cost
description: Sets up and troubleshoots NetSuite Landed Cost: enabling the feature, creating landed cost categories, marking items Track Landed Cost, allocating freight, duty and insurance on an item receipt or vendor bill by weight, quantity or value, sourcing the cost from another transaction such as a freight bill, and per-line allocation. Use when inventory cost does not include freight, the Landed Cost subtab is empty or missing a vendor bill, NetSuite shows an error about item weight, or an allocation went to the wrong items.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite Landed Cost

A container of stock arrives, the freight bill comes three days later from another vendor, and the unit cost on the item record still shows the supplier price. Landed Cost adds freight, duties and similar charges to the asset value of the items received. It only works when four things line up: the feature, a landed cost category, items flagged to track it, and a transaction that carries the amount. This skill checks those in order. It is a process guide, not accounting advice. Agree the accounts with your accountant.

## When to use
- Freight, duty, insurance or handling must be added to inventory cost.
- The Landed Cost subtab on an item receipt or vendor bill has no fields, or a freight bill is missing from the Source list.
- NetSuite shows an error after you pick Weight.
- Costs went to the wrong items or the allocated total looks wrong.
- Choosing between transaction-level allocation and Landed Cost Allocation per Line.

## Workflow
1. **Enable the feature.** Setup > Company > Enable Features, Items & Inventory subtab: Landed Costs. The Landed cost type for a category appears only after this is on.
2. **Create categories.** Setup > Accounting > Accounting Lists > New, then Cost Category. Set Cost Type to Landed and pick an Expense Account. Oracle describes that account as a holding (clearing) account for the item's landed cost. A category can be made inactive only if no items use it.
3. **Mark the items.** Lists > Accounting > Items, Edit, Purchasing/Inventory subtab, Track Landed Cost. Inventory and assembly items qualify, including lot and serialized ones. Items without it get no allocation. Use Mass Update or inline editing for many items.
4. **Pick the allocation style.** Transaction level uses the Landed Cost subtab and one allocation method. Per line uses the Landed Cost Allocation per Line preference (Setup > Accounting > Preferences > Accounting Preferences, Order Management subtab) and a Landed Cost icon on each line. Do not mix the two on the same transaction. See `references/allocation-methods.md`.
5. **Enter the cost.** On the item receipt or vendor bill, Landed Cost subtab: choose Cost Allocation Method (Weight, Quantity or Value), then for each category enter the amount and choose a Source. Source options: This Transaction, Other Transaction, Other Transaction (exclude tax).
6. **Source a separate freight bill.** Receive first, enter the freight vendor bill with a landed cost item and a category on each line, then edit the item receipt, set Source to Other Transaction and select the bill. The list shows only bills in the matching category that are not already allocated to another receipt.
7. **Save and check.** Open the receipt, look at the asset value and the posting (Actions > GL Impact). Run the Inventory Valuation report: landed cost rows show the same transaction id, the category name in Description, and quantity zero.
8. **Report.** Give the cause, the record to fix, and a sandbox test. Ask before editing posted receipts in production.

## Rules
- Allocation formulas from Oracle: Weight is item weight divided by total weight of eligible items times total landed cost. Quantity is total landed cost divided by number of eligible items times the line quantity. Value is item value divided by total value of eligible items times total landed cost.
- Only items with Track Landed Cost are eligible. Everything else on the transaction is left out.
- One allocation method per transaction.
- Weight with an item that has no weight shows an error. Fill in item weights first or pick another method.
- Source This Transaction sums the amounts of this transaction's lines in that category. It is not available with Advanced Receiving. With Advanced Receiving allocate on the item receipt.
- A vendor bill appears as a source only if it contains an item that tracks landed cost (or a landed cost item), and each line has a category. The category decides which source list the bill appears in.
- A bill can be sourced to one item receipt only, and the whole bill amount is applied, even if you receive only part of the purchase order. To spread one bill over several receipts, enter the amounts by hand (Oracle says to choose Manual as the source for that).
- At save, landed cost is added to the item's inventory asset account, balanced against the category account. The cost reaches cost of goods sold when the item is sold, so a category does not need its own COGS account.
- Standard cost items follow a separate page. Oracle's example shows landed cost allocated by quantity on standard cost items, and does not show the journal. Test it in sandbox before relying on it.
- Receiving a transfer order: Oracle notes that with the Cost method for landed cost allocation, if costing later recalculates lines on the receipt the landed cost on those lines is not updated.
- Per line: the data is a Landed Cost subrecord on the line. Scripts need the `landedcostperline` option on the parent transaction and Track Landed Cost on the item. Server scripts only, user events are not supported.
- In NetSuite WMS, landed cost can be set during receiving only when the Set Landed Cost During Receiving rule is on. That is SuiteApp behaviour.
- Estimated landed cost (templates assigned to lines) is part of the Supply Chain Management SuiteApp. Mark it as SuiteApp behaviour when you describe it.
- Do not edit or delete a posted landed cost allocation without checking the period lock and the affected costing. Ask first.

## Output
1. The setup status: feature, category, items, preference, in that order, each with a yes or no.
2. The allocation method recommended and why (freight by weight, insurance by value is Oracle's own pairing).
3. The exact click path for the transaction in question.
4. A worked allocation using `references/allocation-methods.md` with the user's numbers.
5. A sandbox test plan and any line marked "verify in your account".

## Example
Request: "Freight bill arrived after the receipt. How do I add it to the cost?"

Answer shape: check the freight bill has a landed cost item with a category on every line, and that the received items have Track Landed Cost. Edit the item receipt, open the Landed Cost subtab, pick the allocation method (Weight for freight), set Source to Other Transaction for that category, and choose the bill. Explain that the whole bill is applied to this one receipt and the bill cannot be used again. Save, check GL Impact and the Inventory Valuation report, and test in sandbox first.
