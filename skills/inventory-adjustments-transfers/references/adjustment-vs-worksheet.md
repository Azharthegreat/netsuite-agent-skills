# Inventory Adjustment versus Adjustment Worksheet

Sources: Oracle's Inventory Adjustments overview, Entering an Inventory Adjustment, Creating an Inventory Worksheet.

| | Adjust Inventory | Adjust Inventory Worksheet |
|---|---|---|
| Path | Transactions > Inventory > Adjust Inventory | Transactions > Inventory > Adjust Inventory Worksheet |
| What you enter | Adjust Qty By (positive or negative) | New Qty (the total it should be) |
| Relation to current stock | Inclusive: a change on top of the existing total | Exclusive: sets the count as of the worksheet date |
| Lot and serial items | Supported | Not shown in the list |
| Unit cost on increase | Est. Unit Cost (average cost items default to the location average) | New Value, calculated and editable |
| Cost on decrease | Calculated by the system, not entered | Part of New Value |
| LIFO or FIFO items | Keeps costing history | Averages cost, history lost |
| Average cost items | No restriction | No loss |
| Line limit | Avoid more than 1,000 lines | Up to 1,000 lines |
| Bin items | Bin Numbers, or Inventory Detail with Advanced Bin / Numbered Inventory Management | Same |
| Transaction order | n/a | First in Day or Last in Day |
| Assemblies | n/a | Changes the assembly quantity only, not its member items |

## Adjust Inventory fields

Primary: Reference # (optional), Customer (if job related), Adjustment Account, Date, Posting Period, Memo. Classification: Department, Class, Adjustment Location. Each line: Item, Location, Units (with Multiple Units of Measure), Adjust Qty By, Est. Unit Cost, serial/lot or bin detail, Memo. Add each line, then Save.

Serial and lot entry on the form: numbers separated by comma or space, lots with quantity in brackets such as `Lot101(10), Lot102(20)`. With Advanced Bin / Numbered Inventory Management use the Inventory Detail icon, which also takes expiration dates and bins.

## Worksheet date effect

The worksheet holds its quantity as of its date. Oracle's example: a worksheet dated 10-25-08 showing 10 of an item still shows 10 on that date even if an invoice dated the day before sold two. Later transactions then move the total from there.

## Large documents

Oracle suggests the Display Current Count on Adjustments preference for large adjustments. It skips date-based computations for each line, which avoids slow loading. Check the effect on displayed counts in your account before turning it on.

## Choosing

- Fixing a handful of variances, or any lot or serial item: Adjust Inventory.
- A full count with the new totals already known, average costing, no lots: worksheet.
- FIFO or LIFO and history matters: Adjust Inventory, even if it takes more lines.
- Cycle counts: NetSuite also has an Inventory Count record. It is not covered by the pages used here. Verify in your account.
