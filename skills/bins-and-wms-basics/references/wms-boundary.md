# Where bins end and WMS starts

Everything in this file about NetSuite WMS is SuiteApp behaviour. Sources: Oracle's NetSuite WMS Setup, Enabling Features for NetSuite WMS, Installing the NetSuite WMS SuiteApps, Warehouse Management Strategies, Creating Wave Transactions.

## Base product (no SuiteApp)

- Bin records, Use Bins on items and locations, preferred bins.
- Bin Putaway Worksheet, Bin Transfer, bin selection on receipts, fulfillments and adjustments.
- Inventory Detail for lot, serial and bin on advanced tier.
- Picking tickets showing bins.
- Pick, Pack and Ship, Multi-Location Inventory, Inventory Count and similar base features.

## SuiteApp: NetSuite WMS

Oracle describes the Warehouse Management feature as providing wave transactions to release orders to the warehouse. The setup pages and search results add:

- Strategies (putaway and picking) with a sequence number that sets which strategy wins, zone priority and bin sorting.
- Zones, item aliases, order types, item process groups or families, templates for order filtering, wave forms and pick tickets.
- Waves: created from a search for committed items. Pick tasks are generated on save. Single order picking and bulk or multiple order picking exist. Waves can be created for sales orders and transfer orders only.
- Mobile apps for receiving, picking, putaway, bin transfer and replenishment (the last three are named in Oracle's no-bin note). Item fulfillments are created automatically once committed quantities are fully picked.
- Bin blocking for order picking, wave release schedules, consigned inventory processing, system rules.
- Landed cost entry during receiving, when the Set Landed Cost During Receiving rule is active (see the `landed-cost` skill).

## What WMS needs

Features that must be on first (Oracle's list): Multiple Units of Measure, Advanced Shipping, Pick, Pack and Ship, Basic Inventory Management, Multi-Location Inventory, Bin Management, Advanced Bin / Numbered Inventory Management, Advanced Inventory Management, Custom Records, Advanced PDF/HTML Templates, Client SuiteScript, Server SuiteScript. Bin Management and Advanced Bin / Numbered Inventory Management are required even if you only run warehouse locations with no bins.

Then:
1. Install the SuiteApps in order: the SCM Mobile bundle first, then the Oracle NetSuite WMS bundle. Oracle warns that a wrong order causes problems in the rest of the setup. Search results from the install page give bundle ids 705882 (SCM Mobile) and 705198 (Oracle NetSuite WMS) and a Customization > SuiteBundler > Search & Install Bundles path. Confirm the current ids and path on the live page before installing.
2. Enable Warehouse Management: Setup > Company > Enable Features, Items & Inventory subtab, under Inventory. If it is missing, Oracle says to contact NetSuite Customer Support to provision it.
3. Activate the Enable Warehouse Management system rule. Enabling the feature alone does not show the warehouse menus.
4. Set Warehouse Management roles and permissions.

If the WMS SuiteApp is later removed, inactivate the Enable Warehouse Management rule or other SCM mobile apps may have problems processing orders.

## Locations without bins under WMS

WMS reads Use Bins on both location and item:

| Flow | Location Use Bins | Item Use Bins |
|---|---|---|
| Nonbin | cleared | checked or cleared |
| Bin | checked | checked |

Under the nonbin flow, waves show no recommended bins, picking skips bin selection and staging, and bin transfers, putaway and replenishment are unavailable. Items that do not use bins must be received or fulfilled from the order transactions or the NetSuite UI, and a mobile device may give an error.

## Do you need it

You can stay on base bin management if you need bins, preferred bins, putaway sheets and bin transfers done on screens, and your pick lists come from picking tickets. Look at WMS when you need wave release, rule-based putaway and picking, or scanning on a mobile device. Licensing and cost are outside these pages. Ask your NetSuite account manager.

Ship Central: finish Warehouse Management setup first, and do not use WMS packing and Ship Central packing at the same time.
