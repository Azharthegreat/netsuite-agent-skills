# Pick, pack, ship and fulfillment requests

From Oracle's Pick, Pack, and Ship, Fulfilling Orders Using Pick, Pack, and Ship, Fulfillment Request Statuses and Creating Fulfillment Requests pages.

## Item fulfillment statuses (Pick, Pack, and Ship on)

| Status | Meaning |
|---|---|
| Picked | Items picked from inventory, waiting to pack and ship. Non-posting. |
| Packed | Items packed. Non-posting. |
| Shipped | Items sent and fulfilled. Posting transaction. |

- One order can have several fulfillments in different statuses.
- Fulfill Orders path on Oracle's page: Shipping > Shipping > Fulfill Orders. Another path on the same page is Transactions > Sales > Fulfill Orders. Use the one that exists in your account.
- Unpick part: clear Fulfill on the line and save. Unpick all: Actions > Delete on the fulfillment.
- A Picked fulfillment cannot take data on the Shipping or Packages subtabs until it is Packed or Shipped.
- Mark Packed then Mark Shipped are buttons on the fulfillment record.

## Fulfillment request statuses

| Status | Meaning | Next |
|---|---|---|
| New | Created, location has not acknowledged | In Progress, Canceled, Rejected |
| In Progress | Acknowledged. Also when only some lines are picked, packed or shipped | Picked, Packed, Partially Fulfilled, Fulfilled, Fulfilled With Exceptions, Cancelled, Rejected |
| Picked | All items picked | Packed |
| Packed | All items packed (shipping orders only) | Fulfilled |
| Partially Fulfilled | Some items shipped | Fulfilled, Fulfilled With Exceptions |
| Fulfilled With Exceptions | Some fulfilled, others rejected. Final | none |
| Fulfilled | All shipped. Final | none |
| Rejected | All items rejected. Final | none |
| Cancelled | Final | none |

## Why a request is not created

- A line has no Location, or Inventory Location with Intercompany Cross-Subsidiary Fulfillment.
- No line location has a location type valid for fulfillment requests (Advanced Order Management setup page).
- Lines differ in location or shipping group. One request covers one of each.
- The lines already have a request. Add the rest in a new request.
- Quantity can be adjusted after creation but other changes cannot. Raising quantity needs a new request for the difference.
- Oracle's page does not name approval, payment hold or commitment as blockers. For automation, another Oracle page states the order must be approved, free of payment hold and have fulfillment locations. Verify in your account.

Fulfillment Request needs Pick, Pack, and Ship enabled. Create one manually at Transactions > Sales > Enter Sales Orders > List > View > Request Fulfillment.

## Reallocating picked or packed inventory

Inventory can be reallocated from an order that has a Picked or Packed fulfillment, but you cannot create a fulfillment for the other order with it. If the original fulfillment ships, the stock goes back to its original order. Commitment Confirmed stops reallocation unless the Reallocate Order Item exception tool is used.
