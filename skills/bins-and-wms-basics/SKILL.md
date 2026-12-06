---
name: bins-and-wms-basics
description: Explains NetSuite bin management: enabling Bin Management or Advanced Bin / Numbered Inventory Management, creating bin records per location, Use Bins on items and locations, preferred bin, bin preferences, the Bin Putaway Worksheet, bin transfers, and where the NetSuite WMS SuiteApp takes over. Use when a transaction says the number of bins entered does not equal the item quantity, items sit received but not put away, lot or serial items need bins, a location should not use bins, or someone asks whether they need WMS.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite Bins and WMS Basics

Bin setup goes wrong in two ways. The feature is switched on without a plan for the stock already in the warehouse, so quantities sit at location level with no bin. Or the wrong tier is chosen: basic Bin Management cannot hold lot or serial items in bins, while Advanced Bin / Numbered Inventory Management can, but changes scripts and imports. This skill sets out the tiers, the setup order, the daily forms, and the line where the Warehouse Management SuiteApp starts. It is a process guide. Anything that needs the WMS SuiteApp is marked SuiteApp.

## When to use
- Turning on bins for the first time, or moving to the advanced tier.
- A transaction fails on bin quantities, or stock was received with no bin.
- Setting preferred bins, bin preferences, or per-location bins.
- Moving stock between bins, or putting received stock away.
- Deciding between bins in the base product and the WMS SuiteApp.

## Workflow
1. **Pick the tier.** Read `references/tiers-and-setup.md`. Basic Bin Management: bins must be associated with each item before use, no lot or serial items in bins, bins in all locations or none. Advanced Bin / Numbered Inventory Management: any bin for any item, lot and serial items in bins, bins per location.
2. **Enable.** Setup > Company > Setup Tasks > Enable Features, Items & Inventory subtab: Inventory, then Bin Management, then (for advanced) Advanced Bin/Numbered Inventory Management. To track bins for lot or serial items also enable Lot Tracking or Serialized Inventory. Ask before enabling in production, and test in sandbox first. Oracle does not state whether the change is reversible on that page, and disabling has its own steps.
3. **Set preferences.** Setup > Accounting > Preferences > Accounting Preferences, Items/Transactions subtab: Use Preferred Bin on Item Receipts and Require Bins on All Transactions Except Item Receipts. Decide them before go-live.
4. **Create bins.** Lists > Supply Chain > Bins > New. Bin Number must be unique. With Multi-Location Inventory choose the Location, and note it cannot be changed after the first save. Use Import Assistant (Setup > Import/Export > Import Tasks > Import CSV Records) for many bins.
5. **Set Use Bins.** Item: Lists > Accounting > Items, Edit, Purchasing/Inventory subtab, Use Bins. On the Bin Numbers subtab add bins and mark one Preferred (Per Location). Location (advanced tier with Multi-Location Inventory): Use Bins on the location record.
6. **Put away existing stock.** Items on hand before Use Bins was turned on need quantities assigned to bins. Use the Bin Putaway Worksheet (Transactions > Inventory > Bin Putaway Worksheet). After enabling the advanced tier, lot and serial items that use bins are not in any bin until you do this.
7. **Daily forms.** Receiving: bin on the item receipt, or put away later. Moving within a location: Transactions > Inventory > Bin Transfer. Between locations: an inventory transfer or transfer order, see `inventory-adjustments-transfers`.
8. **Decide on WMS.** Read `references/wms-boundary.md`. If the need is wave picking, zones, strategies, or mobile scanning, that is the SuiteApp, not base bin management.
9. **Report.** Give the tier, the setup order, the open gaps, and any "verify in your account" lines.

## Rules
- Bins belong to a location. A bin item on a transaction with a location needs at least one bin in that location.
- Only on-hand quantity is tracked per bin. Item cost, available, committed, backordered and ordered quantities are not.
- Bins are required on cash sales, invoices and negative inventory adjustments with bin items, whatever the preferences say.
- Positive adjustments and purchases do not require bins by default, since a putaway worksheet can assign them later. Require Bins on All Transactions Except Item Receipts changes that and still excludes item receipts.
- If bin quantities are missing the message reads: The number of bins entered (0) is not equal to the item quantity (x).
- One preferred bin per location per item. NetSuite assigns it by default on receiving, fulfilling and the putaway worksheet. Preferred bin logic applies only to items that are not serial or lot numbered.
- A bin transfer works within one location, has no financial impact, and moves only items already in bins. Between locations use an inventory transfer.
- Remove a bin from an item's Bin Numbers subtab only when it holds no quantity, otherwise location and bin quantities may not match.
- Disabling Use Bins does not move or clear quantities. Stock left in bins becomes unavailable for fulfillment. If Use Bins is checked again the quantities reappear with their old bin assignments.
- Do not switch Use Bins on and off repeatedly while transactions reference bins. Oracle warns of quantity discrepancies.
- With both tiers on, disable Advanced Bin Management before basic Bin Management.
- Enabling Advanced Bin / Numbered Inventory Management stops scripts written for basic Bin Management and needs SOAP code updates. Plan the script review before the switch.
- Bin management is not supported in SuiteCommerce InStore.
- WMS is SuiteApp behaviour. Without the SuiteApps, base bin management has no waves, no strategies, no zones.

## Output
1. The recommended tier with the reason.
2. The setup sequence for this account, each step with its path.
3. The putaway plan for stock already on hand.
4. A sandbox test: one receipt, one bin transfer, one fulfillment, one negative adjustment.
5. WMS: yes or no, with the feature that drives it, marked SuiteApp.
6. A line for anything marked "verify in your account".

## Example
Request: "We enabled Use Bins on 300 items last week. Receipts work but fulfillments fail asking for bins."

Answer shape: fulfillments reduce stock, so bins are required on them regardless of preferences, and the quantity was never put in a bin. Run the Bin Putaway Worksheet per location to assign existing quantities to bins, using the preferred bin where it applies. Check that each item has a bin on the Bin Numbers subtab if the account is on the basic tier. After putaway, test a fulfillment in sandbox. Do not toggle Use Bins to get around it.
