# Sales order status reference

From Oracle's "Viewing the Status of Sales Orders". Oracle states that the system sets statuses and users cannot change them manually.

## Without Advanced Shipping

| Status | Meaning (Oracle) |
|---|---|
| Pending Approval | The sales order has not been approved yet. |
| Pending Fulfillment | The order is waiting for an invoice or cash sale to be created. Without Advanced Shipping one transaction fulfills and bills the order at the same time, so the invoice or cash sale is the fulfillment step. |
| Partially Fulfilled | The order is partially shipped. |
| Fulfilled | Fully shipped and billed. |
| Closed | Closed. It will not be fulfilled or billed. |
| Canceled | Canceled. Terminal, cannot be undone. Copy or recreate the order. |

## With Advanced Shipping

| Status | Meaning (Oracle) |
|---|---|
| Pending Approval | Not approved yet. |
| Pending Fulfillment | Approved and waiting for the ordered items to ship. |
| Partially Fulfilled | Partially shipped, regardless of billing status. |
| Pending Billing | Waiting for an invoice or cash sale to be created, including partially billed orders. |
| Pending Billing/Partially Fulfilled | Approved and partially fulfilled. Oracle's sentence says billing occurs when "an invoice or sales order" is created, which reads like a typo for invoice or cash sale. |
| Billed | Completely shipped and an invoice has been created. |
| Closed | Closed. Will not be fulfilled or billed. |
| Canceled | Canceled with Cancel Order. Terminal. |

## SuiteQL status letters (transaction.status where type = 'SalesOrd')

No Oracle page lists these letters with their labels. Oracle's N/query SuiteQL example filters open sales orders on the codes SALESORD:B, SALESORD:D and SALESORD:E, which matches the table below. The labels come from public vendor guides. Verify in your account with the discovery query in `templates/orders-by-status.sql`.

| Letter | Label seen |
|---|---|
| B | Pending Fulfillment |
| D | Partially Fulfilled |
| E | Pending Billing/Partially Fulfilled |
| F | Pending Billing |
| G | Billed |
| H | Closed |

Pending Approval and Canceled letters were not confirmed from a source read for this skill. Do not hard-code them. Select `BUILTIN.DF(t.status)` and group on it.

## What moves a status

| Event | Effect |
|---|---|
| Order saved with Default Sales Order Status = Pending Approval | Pending Approval |
| Order saved with Default Sales Order Status = Pending Fulfillment | Pending Fulfillment |
| Approve Sales Orders page, Submit | Pending Fulfillment (Oracle implies this, does not name it) |
| Edit of an approved order with Require Re-approval on Edit on, by a role without approve permission | Back to Pending Approval. Not for partially fulfilled orders. |
| First item fulfillment | Partially Fulfilled (or the Advanced Shipping equivalent) |
| Invoice or cash sale created from the order | Moves toward Billed / Fulfilled |
| Close Order, or every line closed | Closed |
| Cancel Order | Canceled |
| Clear Closed on a line, or add a line, on a closed order that was never billed or fulfilled | Pending Fulfillment or Partially Fulfilled |
