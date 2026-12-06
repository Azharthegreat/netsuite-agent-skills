---
name: inventory-adjustments-transfers
description: Explains how to correct and move stock in NetSuite: inventory adjustment versus adjustment worksheet, basic inventory transfer versus transfer order (approval, fulfillment, in transit, receipt), what each does to quantity and cost, and why a save fails with a not-enough-quantity or negative inventory message. Use when a count must be corrected, stock must move between locations, a transfer order is stuck at Pending Fulfillment or Pending Receipt, on hand and available disagree, or an adjustment changed costing history.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite Inventory Adjustments and Transfers

Two forms both change a quantity and look alike: Adjust Inventory adds or removes a number, the worksheet sets the total. Two forms both move stock between locations: Transfer Inventory does it in one step, a transfer order does it in stages with a stretch in transit. Picking the wrong one loses costing history or hides stock for days. This skill picks the right form, lists the cost effect, and walks the "not enough quantity" failures. It is a process guide, not accounting advice. Agree the adjustment account with your accountant.

## When to use
- A physical count disagrees with NetSuite and the difference must be booked.
- Stock moves between locations, with or without a shipping delay.
- A transfer order will not fulfill, or sits in transit.
- A save fails because the quantity requested is higher than on hand.
- Someone asks why an adjustment changed the cost of FIFO or LIFO items.

## Workflow
1. **Decide the form.** Read `references/adjustment-vs-worksheet.md`. In short: Adjust Inventory (Transactions > Inventory > Adjust Inventory) is a change on top of the current total. Adjust Inventory Worksheet (Transactions > Inventory > Adjust Inventory Worksheet) sets the total as of its date. Lot and serial numbered items: use Adjust Inventory only, they do not appear on the worksheet.
2. **Decide the move.** Read `references/transfers.md`. Same location, different bins: Bin Transfer. Different locations, no delay to track: Transactions > Inventory > Transfer Inventory. Delay, approval, or in-transit visibility needed: transfer order (Transactions > Inventory > Enter Transfer Orders), which needs Multi-Location Inventory.
3. **Look at the numbers before entering anything.** Item record Locations subtab: On Hand, Available, Qty in Transit per location. On Hand minus quantity reserved for orders is what can be committed. Oracle defines Available as stock not scheduled or reserved for an order.
4. **Enter it.** For an adjustment set Adjustment Account (usually an expense account), Location, and Adjust Qty By. A positive adjustment takes an Est. Unit Cost. A negative one does not: the system calculates the cost removed. Add lot, serial or bin detail where the item needs it.
5. **Save and read the result.** Open Actions > GL Impact. Check the item's quantity at each location. For a transfer order, check the status: Pending Approval, Pending Fulfillment, Pending Receipt, Received, or Rejected.
6. **If the save failed or the transfer is stuck,** go to `references/quantity-errors.md`.
7. **Report.** Give the form used, the quantity and cost effect, and any step you could not confirm. Ask before posting adjustments or deleting transactions in production. Never delete or edit inventory transactions dated before an inventory distribution, Oracle warns this breaks inventory data.

## Rules
- Adjust Inventory is relative to the current total. The worksheet is absolute as of its date. Oracle's example: entering 10 adds 10 on the form, but sets the count to 10 on the worksheet date regardless of the prior count.
- With LIFO or FIFO costing the worksheet averages the cost of the items it adjusts and costing history is lost. Use Adjust Inventory when history matters. Average costing has no such loss.
- A worksheet handles up to 1,000 item lines. Oracle also advises against more than 1,000 lines on an adjustment or a transfer.
- Prefer fixing a transfer order error on the transfer order itself. Oracle guidance seen on inventory pages warns against using adjustments for that (verify the page in your account), but the receiving page allows an inventory adjustment to change numbers on orders already received, or deleting the item receipts before editing the originating transactions. Verify which applies in your account.
- Basic Transfer Inventory: From Location is reduced, To Location is increased on save. Enter no more than Qty On Hand at the From location.
- Transfer order: approval commits stock at the source and raises On Order at the destination. Fulfillment removes stock from the source On Hand and moves value from the inventory asset account to Inventory in Transit. Receipt adds quantity and value at the destination. Transfer orders do not post to cost of goods sold.
- Oracle's overview says in-transit quantity leaves the source On Hand. Its receiving page says in-transit items still count toward the source location's inventory. The two pages describe different things (on hand versus the inventory total). Check what your item record shows before explaining it to a user.
- Line rules on a transfer order: lines cannot be partially fulfilled unless Use Item Cost as Transfer Cost is enabled for that order. Receipt quantity must match the fulfillment quantity. The receipt date cannot be earlier than the shipment date.
- Use Item Cost as Transfer Cost defaults from accounting preferences and can be changed only before approval. Transfer Price is a declared value and does not affect inventory costing unless the setting says otherwise. Read the field on the order before promising a cost result.
- Serial or lot numbers entered on a transfer order must cover every item on it. Once entered, the Serial/Lot Numbers field is locked on the fulfillment. It is always locked on the receipt. Change numbers on the fulfillment before receiving.
- A bin transfer has no financial impact and works within one location only.
- Intercompany transfer orders (OneWorld only): Transactions > Inventory > Enter Intercompany Transfer Orders.
- Negative inventory costing: Setup > Accounting > Inventory Costing Preferences, Use Cost Estimate for Negative Inventory (Last Purchase Price, Zero, Average Cost). It applies to FIFO, LIFO, Specific and lot-numbered costing, not to Average or Standard.

## Output
1. The form recommended and why, in two sentences.
2. The click path and the fields to fill.
3. The expected quantity and cost effect, with the GL check to run.
4. For a failure: the cause list ranked by likelihood, with the check for each.
5. A line for anything marked "verify in your account".

## Example
Request: "Count says 40 but NetSuite says 52 for one FIFO item. Which form?"

Answer shape: use Adjust Inventory with Adjust Qty By -12 at that location, not the worksheet, because the worksheet would average FIFO cost and lose history. Pick the Adjustment Account with the accountant. The cost of the removed units is calculated by the system, so no unit cost field is offered. Add bin detail if the item uses bins. Save, open GL Impact, then confirm the location quantity reads 40. If the save is blocked, check Prevent Negative Inventory and the location on the line.
