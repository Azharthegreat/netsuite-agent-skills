# Bin tiers and setup

Sources: Oracle's Bin Management, Advanced Bin / Numbered Inventory Management, Enabling Bin Management Features, Creating Bin Records, Setting Up Item Records for Bins, Setting Bin Preferences, Bin Management by Location.

## Tier comparison

| | Bin Management (basic) | Advanced Bin / Numbered Inventory Management |
|---|---|---|
| Item must have the bin associated first | Yes. At least one bin on the Bin Numbers subtab | No. Any bin for any item. Association still optional, and shows an Associated bins list |
| Lot and serial items in bins | Not supported | Supported |
| With Multi-Location Inventory | Bins used in all locations or none | Use Bins set per location |
| Where detail is entered | Bin Numbers column, text such as `Bin101(50), Bin102(43)` or the Bins icon | Inventory Detail icon and popup |
| Putaway worksheet | Basic mode: preferred bin, edit quantities per bin | Advanced mode: Inventory Detail, serial and lot, bins |
| Scripting and SOAP | Basic scripts | Inventory Detail subrecord. Basic scripts stop working. SOAP needs 2011.2 or later and code updates |
| Setting needed before | Inventory | Inventory, Bin Management, and Lot Tracking or Serialized Inventory for numbered items |

## Setup order

1. Features: Setup > Company > Setup Tasks > Enable Features, Items & Inventory subtab. Inventory, Bin Management, optionally Advanced Bin/Numbered Inventory Management. Save.
2. Bin preferences (Setup > Accounting > Preferences > Accounting Preferences, Items/Transactions subtab):
   - Use Preferred Bin on Item Receipts: on, the Bin field on receipts defaults to the item's preferred bin. Off, it stays blank.
   - Require Bins on All Transactions Except Item Receipts: on, any transaction that changes inventory and has bin items needs a bin before saving. Sales orders and purchase orders have no bin field and are exempt. Off, only quantity-reducing transactions need bins (cash sales, item fulfillments, negative adjustments).
3. Locations: with Multi-Location Inventory on the advanced tier, tick Use Bins on each location that uses bins. Warehouses and stores yes, a head office no, for example.
4. Bins: Lists > Supply Chain > Bins > New. Fields: Bin Number (unique, required), Location (Multi-Location Inventory, fixed after first save), Memo, Inactive. No limit on the number of bins.
5. Items: Lists > Accounting > Items > Edit > Purchasing/Inventory subtab > Use Bins. Then the Bin Numbers subtab: Bin Number, Preferred (Per Location), Add.
6. Existing stock: Bin Putaway Worksheet.
7. Advanced tier only: review scripts and SOAP code, and run the bin management upgrade if both Lot Tracking and Serialized Inventory are on.

## Bin Putaway Worksheet (Transactions > Inventory > Bin Putaway Worksheet)

Fields: Date (defaults to today, change it to put away earlier days), Location (Multi-Location Inventory), Memo, Quantity (on hand at the location, editable), Units.

Basic mode: the Bin Numbers column shows the preferred bin. If everything is in it, no edit. Otherwise open the Bins icon or type `A101(50), A102(43)`, then Save.

Advanced mode: Inventory Detail icon, then for each bin: Serial/Lot Number (numbered items), Bin (preferred is default), Quantity, Add, OK, Save.

On save, bin quantities adjust and show on item records. It is meant for stock that existed before bins were enabled, or transactions such as adjustments or transfers that did not specify bins. The pages used do not say how the item list is built or whether it filters to items received but not put away. Verify in your account.

## Bin Transfer (Transactions > Inventory > Bin Transfer)

Within one location only. Items must already be in bins. Total in To Bins must equal Quantity. No financial impact, only bin quantities change. Basic tier: From Bins and To Bins, text such as `101 (5)` or the bin selector. Advanced tier: Inventory Detail with the source Bin, the To Bins destination, and serial or lot numbers. A Bin Transfer Import exists for bulk moves.

## Disabling bins (only with a plan)

Items: complete or close pending bin transactions, create an adjustment per location to clear bin quantities, remove each bin on the Bin Numbers subtab, clear Use Bins, Save. Locations: no transactions or bin records (active or inactive) tied to the location, then clear Use Bins. Bin features: disable Advanced Bin Management before Bin Management. Oracle also refers to a financial impact page for disabling Bin Management. Read it before you start.

## Reports and forms

- Bin Put-Away Worksheet: printable list of received items, their associated bins and bin on-hand quantity.
- Picking tickets: a Bin Number column appears only when the ticket has items with bins.
- Decimal precision: item records show five decimals, transactions eight.
