---
name: reorder-points-demand-planning
description: Explains and troubleshoots NetSuite replenishment: reorder point and preferred stock level (manual and auto-calculated), lead time and safety stock settings and defaults, the weekly auto-calculation, the Order Items page and why an item does or does not appear, and the basics of Demand Planning (item demand plans and item supply plans) and its move to Supply Planning (MRP). Use when reorder points look wrong or do not update, Order Items suggests a surprising quantity or lists nothing, lead time is not what the vendor says, or someone asks how demand plans and supply plans fit together.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Reorder Points and Demand Planning

Most replenishment complaints are one of three: the reorder point is auto-calculated from six months of sales that include a one-off bulk order, the Order Items page hides an item because of a vendor filter, or the item uses a replenishment method that makes the reorder point field irrelevant. This skill finds which one before anyone edits item records.

## When to use
- The reorder point or preferred stock level changed, or never changes.
- The Order Items page is empty, or suggests a quantity nobody expects.
- Lead time or safety stock does not match what was entered.
- Someone asks how Demand Planning item demand plans and supply plans work, or whether to use Time Phased or Supply Planning (MRP).

## Workflow
1. **Find the replenishment method.** On the item, Replenishment Method: Reorder Point (Advanced Inventory Management settings), Time Phased (orders come from item demand plans), Material Requirements Planning, or Production Scheduling. Reorder Point, Safety Stock Level Days, Preferred Stock Level Days and Reorder Multiple are unavailable for the last two. Time Phased also hides Reorder Point and Preferred Stock Level. Say which method the item uses before discussing numbers.
2. **Read the item's replenishment fields.** Reorder Point and Preferred Stock Level each have an auto-calculate box. If checked, NetSuite calculates them from demand and the value you enter for preferred stock is in days. If cleared, the value is a quantity you type. Lead Time and Seasonal Demand have their own settings. With Multi-Location Inventory the values are per location on the Locations subtab, and lead time and safety stock per location need the Use Lead Time and Safety Stock per Location preference.
3. **Check the defaults.** Inventory Management Preferences defaults (Oracle): Default Lead Time 14 days, Default Safety Stock 7 days, Default Preferred Stock Level 30 days, Order Analysis Interval 6 months, Seasonal Analysis Interval 1 month, Estimated Demand Change 0%, calculation on Sunday at midnight Pacific time. Blank item values fall back to these.
4. **Reproduce the reorder point.** From Oracle's item page: with no safety stock, reorder point equals average lead time days times demand. With safety stock in days, (lead time days plus safety stock days) times demand. With safety stock as a quantity, (lead time days times demand) plus the quantity. Preferred stock level is daily demand times its days, never below the reorder point. Oracle's formula wording differs between pages (one adds Estimated Demand Change): confirm against one item before explaining a number. See `references/reorder-calculations.md`.
5. **Check what counts as demand.** Transactions to Consider is Orders or Actual Sales. Orders uses sales orders and work orders, excluding planned work orders, pending approval sales orders, cancelled orders and drop ship sales orders. Actual Sales uses cash sales, invoices and assembly builds. Demand counts only transactions that reduce stock, so an assembly build counts against components. If both sales orders and standalone cash sales or invoices are used, Oracle says choose Actual Sales.
6. **Check history sufficiency.** The full analysis interval is used only if the item had sales before the interval began. Otherwise half the interval is used. If there is still not enough data, reorder point and preferred stock level stay as they were. With Multi-Location Inventory, only history after it was enabled counts.
7. **Check lead time.** Auto-calculated lead time averages the days from order entry to receipt on the three most recent purchase orders (sum divided by 3). For several receipts on one order it uses the receipt that completes the order. POs with no receipts are ignored and it is not weighted by quantity. Work order lead time is not auto-calculated.
8. **Explain the Order Items page.** Transactions > Inventory > Order Items. An item is listed when quantity back ordered is above zero, or quantity available is below the reorder point. Suggested quantity for reorder point items: (preferred stock level plus quantity needed) less (quantity available plus quantity on order). Oracle's examples: reorder point 80, preferred 100, on hand 90, committed 20, available 70, so order 30. With 0 on hand and 25 back ordered, order 125. The display never shows negative available, but the calculation uses the real figure. See `references/order-items-page.md`.
9. **If an item is missing from Order Items.** Check, in order: available is not below the reorder point, no preferred vendor and Include Items with No Preferred Vendor is cleared, vendor not preferred and Include Items where Vendor is Not Preferred is cleared, Minimum Quantity filter, Location, Vendor or Parent Item filter, and for a OneWorld vendor the Location must belong to the vendor's subsidiary. The role also needs access to the standard purchase order form or order creation errors can occur.
10. **For Demand Planning.** Oracle states Supply Planning (MRP) replaces Time-Phased Planning, and new customers should use MRP. For existing Time Phased items: run Transactions > Demand Planning > Calculate Item Demand Plan (projection method, interval, duration, history duration, items), review Item Demand Plans, then Generate Item Supply Plan (start and end date, subsidiary, location), review the plan, and create orders. Assembly demand planning needs Advanced Inventory Management and Work Orders. See `references/demand-planning-basics.md`.
11. **Stop before mass writes.** Changing reorder points by Mass Update, creating purchase orders from Order Items, and releasing planned orders write records. Confirm with the user, sandbox first.

## Rules
- Auto-calculation runs weekly. To run once more, save the preference and click Submit & Calculate, which runs that night.
- Item records can be set to auto-calculate with Setup > Mass Updates > Mass Updates.
- Inventory Level Warnings (Home > Set Preferences) must be on to receive reorder reminders.
- Reorder Multiple rounds orders up to a multiple, in base units with Multiple Units of Measure.
- Matrix children can have their own Reorder Point. See `kits-and-matrix-items`.
- Safety stock for Demand Planning items can be entered only as a quantity, not days.
- Expected Demand Change applies in Demand Planning only when the forecast method is Seasonal Average.
- Seasonal Analysis Interval applies only to items with Seasonal Demand checked.
- Alternate Source Item must be the same item type and lends its sales history to a new item.
- Order Items makes one purchase order per vendor, and one per location unless Centralize Purchasing in a Single Location is on.
- Safety stock, lead time and preferred stock level are policy inputs. This skill explains the calculation and does not choose the policy numbers.

## Output
1. The replenishment method and the fields in force for the item.
2. A reproduced calculation: inputs, default fallbacks, result, and difference from the stored value.
3. For Order Items: the first filter or condition that excludes the item, or the quantity trace.
4. The recommended change as steps, sandbox first, with the user's approval point.
5. What is not verified.

## Example
Request: "Item EXAMPLE-ITEM has a reorder point of 140 but sells about 5 a day and the vendor ships in a week."

Answer shape: Replenishment Method is Reorder Point and Auto-Calculating is checked. Item lead time is blank so the 14 day default applies, safety stock blank so 7 days applies: (14 + 7) x 5 = 105, not 140. The extra 35 likely comes from a demand figure above 5 a day because of a large order inside the six month interval, or from a safety stock quantity on the item. Check Transactions to Consider (Orders or Actual Sales) and look for one-off large orders. Offer two options, cap the lead time on the item or clear auto-calculating and enter a quantity, and note the weekly run will change the value again if auto-calculating stays on.

See also `references/reorder-calculations.md`, `references/order-items-page.md`, `references/demand-planning-basics.md`, `purchase-order-approval` and `inventory-costing-methods`.
