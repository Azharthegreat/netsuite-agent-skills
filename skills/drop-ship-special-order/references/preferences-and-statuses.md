# Drop ship and special order: preferences, receiving paths, statuses

## Drop ship versus special order

| Function | Drop ship | Special order |
|---|---|---|
| PO form | Drop Ship PO form | Preferred PO form |
| PO links to the sale | Yes | Yes (Created From link opens the sales order) |
| Vendor ships to | Customer address | Your company address |
| Inventory impact | None unless received into inventory | Asset and COGS impact on receipt and fulfilment |
| Commitment | Does not commit | Commits on receipt of the linked PO, not from stock |
| Fulfilment timing | Before or after PO receipt | Only after the linked PO is received (inventory items) |
| Item types | Inventory, non-inventory for resale | Same |
| Item default | Yes | Yes |

## Preferences (Setup > Accounting > Accounting Preferences, Order Management subtab)

| Preference | Behaviour (Oracle) |
|---|---|
| Drop Ship P.O. Form | Default form for drop ship POs |
| Automatically Email Drop Ship P.O.s | Needs vendor email. Sent only when the PO itself is updated |
| Queue Drop Ship P.O.s for Printing | Print from Transactions > Management > Print Checks and Forms > Purchase Orders |
| Automatically Fax Drop Ship P.O.s | Needs preferred vendor on the item and fax number on the vendor |
| Limit Vendor List on Items | Filters the Vendor list on sales orders and the order items page |
| Include Committed Quantities | Off: PO for the backordered quantity only. On: PO for the whole ordered quantity |
| Default Sales Order Status | Pending Fulfillment skips approval. Then the status field is unavailable and sales orders cannot be edited the usual way |
| Update Drop Ship Order Quantities Automatically Prior to Shipment | Default off. On: quantity and price on linked forms follow each other, only before any fulfilment or receipt and only if neither line is closed. Off with mismatched quantities: the item is no longer treated as a drop shipment and inventory can be affected |
| Drop Ship Fulfillment Quantity Validation | Needs Advanced Receiving and Advanced Shipping, inventory and assembly items. Allow, Warn only (default), or Do not allow unequal quantities |
| Allow Both Mark Shipped Fulfillments and Receipts on a Drop Shipment Line | Same requirements. Allow, Warn only (default) or Do not allow. Governs mixing Mark Shipped and Receive on one line |

If an order is received first after the PO is created, Mark Shipped is not available. After receipt the quantity can change, but the line cannot be marked shipped.

## Receiving and shipping paths

Oracle's two pages differ on the PO button for three of the four paths (Receive on one, Mark Shipped on the other). The sales order side agrees. Check the button name in your account.

| Advanced Shipping | Advanced Receiving | PO action | Sales order action |
|---|---|---|---|
| On | On | Mark Shipped, opens the sales order fulfilment page | Submit fulfilment. PO and sales order go to Pending Billing. Bill them manually |
| On | Off | Mark Shipped or Receive (verify) | Fulfill, creates invoice or cash sale |
| Off | On | Mark Shipped or Receive (verify) | Process, creates invoice or cash sale |
| Off | Off | Mark Shipped or Receive (verify) | Process, creates invoice or cash sale |

With both features on, receiving on the Receive Purchase Order page does not update the sales order. Open the sales order and click Fulfill. Then both show Pending Billing.

## Statuses

Purchase order statuses (Oracle, Viewing the Status of a Purchase Order):
- Advanced Receiving off: Pending Supervisor Approval, Rejected By Supervisor, Pending Receipt, Partially Received, Received, Closed.
- Advanced Receiving on: Pending Supervisor Approval, Rejected By Supervisor, Pending Receipt, Partially Received, Pending Bill, Pending Billing/Partially Received, Fully Billed, Closed.
- If an approval workflow uses the Approval Status field, values are Pending Approval, Approved, Rejected.

Sales order: Pending Fulfillment skips approval. Pending Billing follows fulfilment on the both-features-on path.

Oracle documents no special status list for special orders. The sales order waits for the linked PO receipt, then reaches the picking ticket queue.

## Common breakages

| Symptom | Likely cause | Check |
|---|---|---|
| No PO created | Item not marked, no preferred vendor, order not saved or approved, subsidiary mismatch | Item record, Create PO column, vendor subsidiary |
| PO has wrong address | Special order vs drop ship, or ship-to changed after PO creation | Shipping subtab on the sales order |
| PO stuck Pending Approval | SuiteFlow PO approval makes every PO Pending Approval | Approval workflow, Next Approver |
| Item appears in inventory | Receive used instead of Mark Shipped | Receipt on the PO, inventory asset entry |
| Cannot Mark Shipped | PO already received | Receipts on the PO |
| Quantities differ between sales order and PO | Auto-update preference off | Preference, and whether fulfilment has started |
| Special order will not fulfil | Linked PO not received | PO receipt status |
| Wrong price on invoice | Base price changed on a special order item | Item price history and linked documents |
| No email to vendor | Email only fires on direct PO edits, vendor email missing | Vendor record, how the PO was changed |
| Rounding errors on quantity | Different units of measure on PO and sales order | Units on both lines |
