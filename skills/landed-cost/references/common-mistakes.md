# Landed cost: common mistakes

| Symptom | Likely cause | Fix |
|---|---|---|
| No Landed Cost subtab, or no Landed type for a category | Landed Costs feature off | Setup > Company > Enable Features, Items & Inventory subtab |
| Subtab shows no category fields | No landed cost categories exist, or categories are inactive | Create a Cost Category with Cost Type Landed |
| An item gets nothing | Track Landed Cost unchecked on the item | Edit the item, Purchasing/Inventory subtab. Effect on receipts already saved: verify in your account |
| Error after choosing Weight | An eligible item has no weight | Add the weights or choose Quantity or Value |
| Freight bill missing from the Source list | The bill has no landed cost item, or the line has no category, or the category differs from the one on the receipt line, or the bill is already allocated to another receipt | Edit the bill lines, then reopen the receipt |
| Want to split one freight bill across two receipts | A bill can be sourced to one receipt, and the whole amount is applied | Enter the split amounts by hand instead |
| Source This Transaction is not offered | Advanced Receiving is on | Allocate on the item receipt |
| Landed cost not showing on a script-created receipt | `landedcostperline` not set, or the item does not track landed cost | Set both. Server script only |
| Landed cost on a transfer order receipt not updated after costing recalculated | Documented behaviour with the Cost method for allocation | Review the receipt amounts by hand |
| The same category applied twice to one item in WMS receiving | WMS allows a category once per item per order | Enter the whole quantity in one entry |
| Cost sits in a clearing account and never moves | Category account is a holding account until the item is sold | Expected. It reaches COGS on sale |

## Questions to ask before touching posted data

1. Is the accounting period open?
2. Has the item already been sold? Cost may already have moved to cost of goods sold.
3. Does the costing method on the item (average, FIFO, LIFO, standard) change what you expect to see? Test in sandbox.
4. Is the freight bill already paid? Oracle's source list includes both Open and Paid bills.
