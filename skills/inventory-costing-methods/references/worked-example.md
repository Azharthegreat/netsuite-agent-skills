# Worked example: one purchase history, four methods

From Oracle's Costing Methods page. Quantities and prices are Oracle's example, not real data.

| Day | Event |
|---|---|
| Monday | Receive 20 units at 10 |
| Tuesday | Receive 20 units at 15 |
| Wednesday | Sell 5 units |

| Method | Cost recorded for the 5 sold | Working |
|---|---|---|
| FIFO | 10 each, total 50 | First units bought are sold first |
| LIFO | 15 each, total 75 | Last units bought are sold first |
| Average | 12.50 each, total 62.50 | (20 x 10 + 20 x 15) / 40 |
| Standard (standard cost 11) | 11 each, total 55 | Fixed standard cost |

Standard costing receipts in the same example:

- Monday: receipt at 10 against standard 11. Purchase price variance of -1 per unit (Oracle's sign). Asset recorded at 11.
- Tuesday: receipt at 15 against standard 11. Variance of 4 per unit. Asset recorded at 11.
- Wednesday: sale posts at 11 each.

## Negative stock version (Oracle's Costing Preferences page)

Receive 100 units at 25 after 10 units shipped while on hand was negative. True cost of the 10 is 250.

| Use Cost Estimate for Negative Inventory | Estimate when shipped | Adjustment on receipt |
|---|---|---|
| Last Purchase Price (last price 5) | 50 | 200 |
| Zero | 0 | 250 |
| Average Cost (average 10) | 100 | 150 |

The adjustment posts with the receipt, so the shipment period and the receipt period are each misstated by the adjustment, and the two periods together are correct. This applies to FIFO, LIFO, Specific and Lot Numbered items only.

## A trace template

For any questioned amount, write out:

1. Item, location, saved costing method.
2. Each transaction that brought stock in: date, quantity, rate, which record carried the rate.
3. Each depletion: date, quantity, cost recorded.
4. Adjustments or revaluations in between.
5. Expected cost by method and the difference from what is posted.

If the trace does not match what NetSuite posted, check whether costing has run for the transaction yet (Inventory Costing Preferences), whether stock was negative at the time, and whether an inventory adjustment worksheet was used on a FIFO or LIFO item.
