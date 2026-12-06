# "Not enough quantity" and stuck transfers

Oracle's pages do not list one error text for every case, and the wording differs by feature. Work through the causes in order. The first two are documented messages. The rest are documented behaviours that produce a short-quantity result.

## 1. Negative Inventory Validation blocks the save

Part of the Enhanced Validations and Defaulting SuiteApp. With the Prevent Negative Inventory preference on, a transaction whose quantity exceeds on hand cannot be saved. A popup shows requested and on-hand quantities in the form `Requested: 12 ; On Hand: 10`.

- Preference path: Setup > Company > General Preferences, Custom Preferences subtab, Enhanced Validations and Defaulting section, Prevent Negative Inventory.
- Posting transactions (cash sale, invoice, inventory adjustment): only the extra quantity is validated when the original was immediately fulfilled.
- Nonposting transactions (sales order, work order, transfer order): the total of original and added quantity is validated.
- With Multi-Location Inventory the check is per line location. Without it, across all locations.
- With the preference off the save goes through with a warning. This is a SuiteApp, so it may not be installed. Do not turn the preference off to push a transaction through without the owner's agreement. Ask first.
- Oracle's page does not describe exceptions for scripts or web services. Test before assuming.

## 2. Bins do not add up

Message documented in Oracle's bin overview: `The number of bins entered (0) is not equal to the item quantity (x)`. Bins are required on cash sales, invoices and negative adjustments for bin items. Enter bin quantities that total the line quantity, and use bins that hold the stock.

## 3. The location on the line has no stock

With Multi-Location Inventory the stock must be at the line's location. Check the Locations subtab on the item. Transfer stock in, or pick another location.

## 4. On hand is not the same as available

Available is stock not scheduled or reserved for an order. Committed quantities reduce it. Check committed quantities on the item's Locations subtab.

## 5. Inventory status

If the Inventory Status feature is on, a status can exclude stock from commitment (Make Inventory Available for Commitment off). Quantity stays in on hand but lowers available. Check the status on the lines and on the Inventory Detail.

## 6. Transfer order cannot fulfill

- Not approved: orders needing approval must be approved first.
- Items committed only partly: check the Fulfill Based on Commitment preference. Limit to Committed hides the Fulfill button until a line is fully committed.
- Only available stock can be committed to a transfer order. Items short of stock go on backorder.
- Fulfillment quantity cannot exceed the order quantity.
- Partial line quantities need Use Item Cost as Transfer Cost enabled on that order.
- No From Location: required to approve and fulfill.
- Lot or serial numbers missing: enter them on the item line of the fulfillment if they were not on the order.

## 7. Transfer order cannot receive

- Receipt quantity must equal the fulfillment quantity and cannot exceed the order.
- Receipt date cannot be earlier than the shipment date.
- Lot or serial fields are locked on the receipt. Fix them on the fulfillment.
- No access to the destination location for your role.

## 8. Numbered inventory counts disagree

Oracle describes sales order and fulfillment sequences where lots are not assigned at commitment, which leaves the lot level Available total different from Quantity Available at the location until the fulfillment is complete. Prevention: assign lot or serial numbers when the line is committed, and check Commitment Confirmed on the line. See the `lot-and-serial-numbers` skill.

## 9. Date effects

Quantity may be checked as of the transaction date, not today. A back-dated transaction can fail when stock arrived after that date. The pages used do not state this directly (they mention date-based computations only in the context of the Display Current Count preferences). Verify in your account before telling a user this is the cause.

## 10. Reading on hand versus in transit

Do not diagnose "missing" stock from one number. Compare On Hand, Available, On Order and Qty in Transit on the item's Locations subtab, and the transfer order status.

## Cost note

If stock goes negative and is later received, NetSuite posts adjustment entries once actual cost is known. The estimate used in the meantime follows the Use Cost Estimate for Negative Inventory preference (Last Purchase Price, Zero, or Average Cost) for FIFO, LIFO, Specific and lot-numbered items. Oracle's example for 10 units shipped at zero stock and later received at 25: Last Purchase Price at 5 estimates 50 then adjusts by 200, Zero estimates 0 then adjusts by 250, Average Cost at 10 estimates 100 then adjusts by 150.
