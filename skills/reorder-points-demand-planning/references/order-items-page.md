# Order Items page

From Oracle's Ordering Items and Bulk Orders topics.

Path: Transactions > Inventory > Order Items. Status of a submitted run: Transactions > Inventory > Order Items > Status.

## Subtabs

- Time Phased Items: needs the Demand Planning feature.
- Reorder Point Items: Advanced Inventory Management settings.
- Blanket PO Items: needs the Blanket Purchase Orders feature.

## Filters

| Filter | Effect |
|---|---|
| Location | Items at or below reorder point at that location, or All. With Centralize Purchasing in a Single Location on, items are not filtered by location and the chosen location goes on the purchase orders |
| Department | Limits by department |
| Vendor | Items whose Preferred Vendor is that vendor, or All |
| Include Items with No Preferred Vendor | Adds those items |
| Include Items where Vendor is Not Preferred | Adds those items |
| Parent Item | Sub-items of a matrix parent at or below reorder point |
| Minimum Quantity | Only items with Quantity To Order at or above the number |

## When an item is listed

Either quantity back ordered is above zero, or quantity available is below the reorder point. Oracle also notes an item no longer appears when on-order quantity is equal to or greater than back ordered quantity. The wording is unclear, so verify in your account.

## Quantity

Reorder point items: (preferred stock level + quantity needed) less (quantity available + quantity on order). Oracle's examples:

| Reorder point | Preferred | On hand | Committed | Back ordered | Order |
|---|---|---|---|---|---|
| 80 | 100 | 90 | 20 | 0 | 30 |
| 80 | 100 | 0 | 0 | 25 | 125 |

Display: Available shows 0 or more on the item and the page. The calculation uses the true value, which can be negative. Example: on hand -17 with 0 committed displays 0 available, calculates with -17.

Auto-calculated reorder quantity: daily demand 2.77 times 10 days = 27.7, rounded to 28. With Multiple Units of Measure, rounded to the nearest whole purchase unit.

## Creating the orders

1. Apply filters.
2. Optionally check print, email or fax.
3. On each subtab check Order per item or Mark All.
4. Submit.

One purchase order per vendor. One per location unless Centralize Purchasing in a Single Location is on. The Vendor field per line can be changed. If a qualified purchase contract exists the lowest base rate contract shows. With OneWorld the location must belong to the vendor's subsidiary. With Multiple Currencies each vendor's primary currency is used.

The page does not describe creating work orders or transfer orders from Order Items. Replenish Location and Transfer Inventory are the paths Oracle names for distributing received stock when purchasing is centralized. For assemblies, see Mass Create Work Orders in Oracle's item page.

## Safety checks before Submit

- Confirm the vendor on each line, since Preferred Vendor drives the default.
- Look at items with a very large suggested quantity: usually a back order or an inflated demand figure.
- Confirm the Standard Purchase Order form is available to the role.
- If purchase orders need approval, see `purchase-order-approval`.
