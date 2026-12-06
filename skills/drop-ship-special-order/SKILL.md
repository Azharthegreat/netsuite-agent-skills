---
name: drop-ship-special-order
description: Explains how NetSuite drop ship and special order items work end to end. Covers the Drop Shipments & Special Orders feature, item setup with a preferred vendor, how the purchase order is created and linked from the sales order, Mark Shipped versus Receive, billing the vendor and the customer, statuses, and the common breakages. Use when a drop ship PO was not created, a special order will not fulfil, a sales order and PO quantities disagree, a drop ship item got received into inventory, or a PO sits in Pending Approval.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Drop Ship and Special Order

A sales order line that should create a purchase order does not. Or the PO exists but the vendor ships and nobody can mark the sale fulfilled. Or someone clicks Receive on a drop ship line and the item lands in inventory. Both methods depend on the item record, the sales order line, a few preferences, and the shipping and receiving features, and each breaks in its own way.

## When to use
- The sales order saved but no purchase order was created.
- A PO was created with the wrong vendor, address or form.
- A special order sales order will not fulfil.
- Sales order and PO quantities no longer match.
- A drop ship item shows in inventory after a receipt.
- Drop ship POs sit in Pending Approval.

## Workflow
1. **Classify the line.** Drop ship: vendor ships to the customer and the item never enters inventory. Special order: vendor ships to you, the item is received into inventory, and the sale fulfils only after the linked PO is received. An item can be one or the other, not both.
2. **Check the feature.** Setup > Company > Enable Features, Items and Inventory subtab, Drop Shipments & Special Orders. Check also whether Advanced Shipping and Advanced Receiving are on, because they change the receiving steps.
3. **Check the item record.** Lists > Accounting > Items. Inventory and non-inventory for resale items only. Needs a Preferred Vendor (on the Vendors subtab with Multiple Vendors, tick Preferred). Tick Drop Ship Item, or Special Order. Special order also needs a purchase price on the item.
4. **Check the sales order line.** The Create PO column shows Drop Ship or Special Order. It defaults from the item. If the item is not marked, the column is greyed out on drop ship. Staff can set it per line.
5. **Check when the PO is created.** The PO is created when the sales order is saved or approved. Set the sales order status to Pending Fulfillment to skip approval. Drop ship POs show the preferred vendor and the customer's ship-to address. Special order POs show the preferred vendor and your address.
6. **Check the preferences** (Setup > Accounting > Accounting Preferences, Order Management subtab): Drop Ship P.O. Form, automatic email, fax and print queue for drop ship POs, Update Drop Ship Order Quantities Automatically Prior to Shipment, Drop Ship Fulfillment Quantity Validation, Allow Both Mark Shipped Fulfillments and Receipts on a Drop Shipment Line, Include Committed Quantities. Detail in `references/preferences-and-statuses.md`.
7. **Choose the receiving path** from the table in `references/preferences-and-statuses.md`. With Advanced Shipping and Advanced Receiving, Mark Shipped on the PO opens the sales order fulfilment page. Do not receive a drop ship line on the Receive page unless you mean to bring it into inventory.
8. **Bill both sides.** Vendor bill: Transactions > Payables > Bill Purchase Orders, or the Bill button on the PO. Customer invoice: from the sales order after fulfilment, or via Process for the no-advanced-feature path.
9. **Test in sandbox.** One drop ship line, one special order line, one mixed order. Check the PO, the status of both documents after each step, and the GL impact. Ask before testing in production, since saving a sales order creates real POs.

## Rules
- A PO is created automatically only when the sales order is saved or approved with a marked line. Adding a drop ship item to an existing order needs the item or whole-order Drop Ship action.
- Only unfulfilled lines can be added to drop ship on an existing order. One vendor per PO. Use the action again for a second vendor.
- If the sales order subsidiary is not the preferred vendor's subsidiary (OneWorld with shared vendors), create the PO manually at Transactions > Inventory > Order Items.
- Drop ships and special orders use the preferred vendor's primary currency.
- Drop ship lines do not show as committed on the sales order. Receiving the PO instead of Mark Shipped makes the item inventory and it is no longer a drop shipment. Receiving a drop ship PO creates an inventory asset transaction.
- A special order inventory item always commits on receipt of the linked PO, never from stock on hand. To commit stock, use a separate line not marked special order.
- Special order non-inventory items are not committed and can fulfil without receiving the PO.
- Changing the base price on a special order item record updates the sales order and linked PO, which can put the wrong price on invoices.
- Kit members: a new sales order with a special order member makes the PO. Adding such a kit to an existing order does not.
- Do not delete a PO that holds serial or lot numbered items. Oracle warns inventory can go invalid.
- With a unit of measure mismatch between PO and sales order, the quantity auto-update can cause rounding errors beyond five decimals.
- Do not tick Match Bill to Receipt on drop ship lines (Oracle, vendor bill variances topic).
- If PO approval runs through SuiteFlow, every PO is created Pending Approval, drop ship and special order POs included. Someone has to approve before the vendor gets it.
- Orders from the web store, or users without PO permission, create the PO under the Administrator permission, with the administrator role's preferred form.
- The automatic drop ship email is sent only when the PO is edited directly, not when it changes because the sales order changed.
- Oracle's pages disagree on button names for some paths. One page says Receive, another says Mark Shipped. Test the button in your account.

## Output
1. The diagnosis in one line: item, line, preference or feature that caused it.
2. The state of the sales order, PO, fulfilment and bill, with the status each should show now.
3. The fix as steps in the UI, with a note when a step changes inventory or GL.
4. A sandbox test script.
5. A line for anything left as "verify in your account".

## Example
Request: "We marked an item as drop ship, saved the sales order, and no PO appeared."

Answer shape: check, in order, the item has Drop Ship Item ticked and a Preferred Vendor, the line's Create PO column says Drop Ship, the order was saved or approved (not left pending approval), the sales order subsidiary matches the preferred vendor's subsidiary, and the user or web store role can create POs. If the order existed before the item was marked, use the Drop Ship action on the unfulfilled line. If all of that holds, look in Transactions > Purchases > Enter Purchase Orders > List for a PO sitting in Pending Approval from a SuiteFlow approval workflow.
