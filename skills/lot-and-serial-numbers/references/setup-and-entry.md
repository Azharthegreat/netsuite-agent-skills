# Setup and entry

## Enabling

Setup > Company > Enable Features, Items & Inventory subtab. Administrators do this.

| Need | Check |
|---|---|
| Lot numbered items | Lot Tracking |
| Serialized items | Serialized Inventory (and Inventory) |
| Bins on lot or serial items | Bin Management, Advanced Bin/Numbered Inventory Management, plus Lot Tracking or Serialized Inventory |
| Per-location lot and serial data | Multi-Location Inventory (Accounting subtab) |
| Warehouse Management | see the `bins-and-wms-basics` skill |

Advanced Inventory Management turns on Lot Tracking and Serialized Inventory automatically. It does not turn on Bin Management or Advanced Bin / Numbered Inventory Management.

Existing inventory items cannot be converted to serialized items. Create new items.

With basic Bin Management, serial and lot items cannot be associated with bins.

## After enabling Advanced Bin / Numbered Inventory Management

- Lot or serial items that use bins are not placed in a bin. Reassign them with a bin putaway worksheet. If both Lot Tracking and Serialized Inventory are on, perform a bin management upgrade right after enabling.
- Scripts and SOAP code written for basic Bin Management need updating.
- The Inventory Detail subrecord appears on lot and serial items.

## Entering numbers without the Inventory Detail popup

- Serial numbers: separate by space, comma or Enter. One per unit of quantity.
- Lot numbers: `LOT#(Quantity)`, for example `ABC1234(100)`. Several lots: `Lot101(10), Lot102(20)`.

## Entering numbers with the Inventory Detail popup

1. Open the transaction in Edit mode. The Inventory Detail icon is a blue arrow when detail is not yet set, and a green check mark when it is.
2. Click the icon on the item line.
3. For each number: pick or enter the serial or lot number, the bin (if used), the status (if Inventory Status is on) and the quantity. The bin total must match the line quantity.
4. Inbound only: Autogenerate Numbers (Prefix, Minimal Digits, Starting Number, Quantity) or Express Entry, which pastes a list of numbers into a text box.
5. OK.

Lot expiration dates are entered in the same popup when the transaction increases stock (Oracle's adjustment page lists numbers, quantities, expiration dates and bins). The exact column label can vary, verify in your account.

## Where each transaction takes numbers

| Transaction | Direction | Field behaviour |
|---|---|---|
| Item Receipt, positive Inventory Adjustment, Assembly Build | Inbound | Create numbers (receipt inventory number) |
| Item Fulfillment, Invoice, Cash Sale, negative Inventory Adjustment | Outbound | Select existing numbers (issue inventory number) |
| Inventory Transfer | Both | Serial and lot entered on the line |
| Transfer Order | Out then in | Numbers on the order or on the fulfillment. Locked on the receipt |
| Inventory Status Change | Outbound then inbound | Select existing numbers |
| Bin Transfer | Within a location | Select numbers in the Inventory Detail popup |

The Inventory Detail icon is available on these transactions with the advanced feature: Assembly Build, Assembly Unbuild, Work Order, Bin Transfer, Bin Putaway, Inventory Adjustment, Inventory Count, Inventory Distribution, Inventory Transfer, Inventory Worksheet, Transfer Order, Cash Refund, Cash Sale, Credit Card Charge, Credit Card Refund, Credit Memo, Invoice, Item Fulfillment, Return Authorization, Sales Order, Check, Item Receipt, Purchase Order, Vendor Bill, Vendor Credit, Vendor Return Authorization.

Note that the worksheet appears in that list but its item list excludes lot and serial items (Oracle's worksheet page).

## Viewing and expiry

- Item record: Lot Numbers subtab shows quantity on hand per location. With the advanced feature, the Inventory Detail subtab shows quantities per lot, serial and bin. Choose Inventory Numbers on Hand in the View field.
- Lot number record: On Hand, On Order and Available per location, expiration date, memos. Search Transactions shows where a lot was received, moved and sold, useful for a recall.
- Warning: Setup > Accounting > Preferences > Accounting Preferences, Items/Transactions subtab, Days Before Lot Expiration Warning.
- Labels with lot numbers and expiration dates: Transactions > Management > Print Checks and Forms.

## Costing and statuses

- Lot numbered costing method and serial costing details are not in the pages used. Verify in your account.
- Inventory Status (a separate feature): statuses with Make Inventory Available for Commitment off keep stock in on hand but reduce available. The Status field also appears in the Inventory Detail popup.
- Item records show on-hand and available quantities to five decimals. Transactions show eight. For eight decimals in scripts, searches or formulas use the Inventory Balance Search.
