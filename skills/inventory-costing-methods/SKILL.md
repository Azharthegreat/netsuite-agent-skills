---
name: inventory-costing-methods
description: Explains NetSuite inventory costing methods (Average, FIFO, LIFO, Standard, Group Average, Specific, Lot Numbered), how cost moves on item receipts, fulfillments, adjustments and transfers, standard cost revaluation and variances, why the costing method cannot be changed on a saved item, and what negative (underwater) inventory does to cost of goods sold. Use when COGS looks wrong, cost changed after a bill was edited, someone wants to switch costing method, a revaluation is rejected, or inventory goes negative.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Inventory Costing Methods

Costing questions arrive as "why is COGS different from what I expected" or "can we switch this item to FIFO". The answers depend on the item's saved method, where the cost entered the system (the receipt, not the bill), and whether stock ever went below zero. This skill is a process guide to those three, not accounting advice. Policy choices belong to the controller and the auditors.

## When to use
- COGS or inventory value looks wrong for an item or a period.
- Someone wants to change an item's costing method, or the account default.
- A standard cost change, revaluation or variance needs explaining.
- Stock went negative and cost adjustments appeared later.
- Group Average costing is being considered for multi-location items.

## Workflow
1. **Read the item's saved method.** On the item record, Costing Method. Do not rely on the account default, which only applies to new items. Oracle states the method cannot be changed after the item record is saved. Methods available: Average (default, moving average), FIFO, LIFO (not available in the Australian edition), Standard, Group Average, Specific (exact cost of an entered serial number) and Lot Numbered.
2. **Find where the cost came from.** For any method, cost is taken from the transaction that brings stock in, usually the item receipt. Changing the cost on a vendor bill does not change item costing. To correct costing, correct the item receipt. A receipt and bill difference goes to Accrued Purchases. If closed periods sit between the receipt and today, Oracle suggests a current-period inventory adjustment through an inventory adjustment worksheet posted to Accrued Purchases, instead of reopening the periods. Reopening and editing an old receipt changes past records and can trigger recalculation of costs from that point.
3. **Work the numbers with a small example.** See `references/worked-example.md`. Oracle's example: 20 units at 10, then 20 at 15, then sell 5. FIFO costs the 5 at 10, LIFO at 15, Average at 12.50, Standard at the fixed standard (11 in the example).
4. **Check timing.** Costing runs after a transaction saves. Inventory Costing Preferences (Setup > Accounting > Inventory Costing Preferences) can schedule costing: based on a custom schedule or every hour. Until it runs, a transaction can show an interim cost. Verify what your account shows.
5. **Check for negative stock.** Underwater means a sale was recorded when on hand was zero or below. Cost is estimated until stock arrives, then a COGS adjustment posts with the receipt, not the original sale, so periods can be off by the adjustment. For FIFO, LIFO, Specific and Lot Numbered items the Use Cost Estimate for Negative Inventory preference chooses Last Purchase Price, Zero or Average Cost. Average items use the most recent above-water average. Standard items always use standard cost. Review Negative Inventory is the page for finding such items.
6. **Standard cost items.** Receipts post the asset at standard cost and the difference to Purchase Price Variance. Builds and unbuilds post variances too. Changing the Standard Cost field on an item does not update the planned standard cost or revalue anything. Either edit the planned standard cost record and run an Inventory Cost Revaluation, or run a cost rollup and then the revaluation. See `references/standard-and-group-average.md`.
7. **Group Average.** Needs Multi-Location Inventory. Locations (not items) go into a location costing group. One average cost across group locations: total group value divided by total group quantity. Items at locations outside a group fall back to Average. Inventory Adjustment Worksheets cannot be used for these items. See `references/standard-and-group-average.md`.
8. **Adjustments.** Under FIFO and LIFO, an inventory adjustment worksheet recalculates the item with average costing, so FIFO and LIFO history is lost. Oracle recommends the Adjust Inventory transaction itself for such items, or Inventory Count. See `inventory-adjustments-transfers`.
9. **If the method is wrong for an item.** Oracle's process: adjust the item to zero, make the item inactive, and recreate it with the correct opening balance under the new default method. Oracle states you cannot automatically apply FIFO or LIFO to current inventory. Treat this as a project with finance sign-off, not a quick fix, and run it in sandbox first.
10. **Stop before writing.** Revaluations, adjustments, period reopening and recreating items change the ledger. Ask before running any of them.

## Rules
- The default method is set in Accounting Preferences and applies to new items only. Changing the default does not change saved items.
- Average is the default. FIFO and LIFO are assumptions about order of sale.
- Standard Cost cannot be changed with Mass Update. It is available through CSV Import and SOAP web services only (Oracle's Standard Costing FAQ).
- The Standard Cost field is not on assembly item records. It is generated by the cost rollup.
- One inventory cost revaluation per item, location and date. A second attempt shows: "An inventory cost revaluation already exists for this item, location, and date." Running a revaluation on a date that has one updates that record.
- Revaluations can be backdated unless the date is in a closed period.
- When a standard cost changes during a build, Oracle's pages say a separate revaluation is created for each partially built work order.
- Receive purchase orders before fulfilling the item, set item receipts to default to the purchase order cost, and enter a purchase price on each item. These are Oracle's own prevention steps for underwater inventory.
- Set Fulfill Based on Commitment to Limit to Committed and avoid standalone cash sales and invoices if you want to prevent underwater stock. See `item-fulfillment-troubleshooting`.
- Landed cost allocates to the receipt cost. Under standard costing the variance is not split into cost categories. See `landed-cost`.
- Subsidiaries in one costing group must share a base currency (OneWorld).

## Output
1. The saved costing method of the item, and where the questioned cost came from (receipt, adjustment, build).
2. A numeric trace of the questioned amount using the worked example format.
3. Whether negative stock or a closed period is involved.
4. The corrective options with their effect on the ledger, and who must approve. Never present an option as a recommendation on policy.
5. What is not verified.

## Example
Request: "We edited the vendor bill price from 12 to 14 last month but item cost did not change."

Answer shape: cost comes from the item receipt, not the bill, so editing the bill does not touch item costing. The 2 per unit difference sits in Accrued Purchases. Options: edit the item receipt rate (if the period is open and finance agrees), or make a current-period inventory adjustment through an inventory adjustment worksheet posting to Accrued Purchases when periods in between are closed. If the item uses FIFO or LIFO, warn that the worksheet recalculates the item with average costing and loses layer history, so use the Adjust Inventory transaction instead.

See also `references/worked-example.md`, `references/standard-and-group-average.md`, `gl-impact-troubleshooting`, `period-close-checklist` and `lot-and-serial-numbers`.
