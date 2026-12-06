# Reorder point and preferred stock level calculations

From Oracle's Entering Inventory Management Details on Item Records, Inventory Management Preferences and Bulk Orders pages. Requires Advanced Inventory Management.

## Formulas

Daily demand comes from the analysis interval and the Transactions to Consider setting.

| Value | Formula (Oracle's item page) |
|---|---|
| Safety stock from days | daily demand x safety stock days |
| Reorder point, no safety stock | average lead time days x demand |
| Reorder point, safety stock in days | (average lead time days + safety stock days) x demand |
| Reorder point, safety stock quantity | (average lead time days x demand) + safety stock quantity |
| Preferred stock level (auto) | daily demand x preferred stock level days |
| Reorder quantity (auto, Order Items) | average daily demand x days of preferred stock, rounded |

A search summary of Oracle's Inventory Management Preferences page shows a form with Estimated Demand Change inside the reorder point formula. The item page above does not. Check one item in your account with Estimated Demand Change set to 0 first.

Worked example, all inputs invented:

- Demand 5 a day, lead time 10 days, safety stock 7 days: reorder point = (10 + 7) x 5 = 85.
- Preferred stock level days 30: 5 x 30 = 150. Preferred is the greater of 150 and the reorder point 85, so 150.
- Safety stock as 20 units instead of days: (10 x 5) + 20 = 70.

## Defaults when item values are blank

| Setting | Default |
|---|---|
| Default Lead Time | 14 days |
| Default Safety Stock | 7 days |
| Default Preferred Stock Level | 30 days |
| Order Analysis Interval | 6 months |
| Seasonal Analysis Interval | 1 month |
| Estimated Demand Change | 0% |
| Day and time of weekly calculation | Sunday, midnight Pacific time |
| Use Lead Time and Safety Stock per Location | Off |

Lead times are combined across all vendors for an item, not per vendor.

## Lead time auto-calculation

Average of days from order entry to receipt on the three most recent purchase orders. Oracle's example: (14 + 5 + 9) / 3 = 9.3 days. POs without receipts are ignored. Not weighted by quantity. Not available for work order lead time.

## Demand inputs

| Transactions to Consider | Used | Excluded |
|---|---|---|
| Orders | Sales orders and work orders. Closed status included. Special order sales orders included | Planned work orders, pending approval sales orders, cancelled sales and work orders, drop ship sales orders |
| Actual Sales | Cash sales, invoices, assembly builds, work order issue and completion | Sales orders and work orders themselves |

With WIP on, WIP and Scrap lines on work orders are excluded in both options.

## Reasons the number is not what you expect

1. Replenishment method is not Reorder Point.
2. Auto-calculating is cleared so the typed value stays.
3. Item lead time or safety stock is blank, so defaults apply.
4. A one-off large order sits inside the analysis interval.
5. New item or location with little history: half interval, or no change.
6. Transactions to Consider is Orders but most sales are cash sales and invoices.
7. Seasonal Demand is on for the item.
8. Multi-Location Inventory was enabled recently: only later history counts.
9. The weekly calculation has not run since the change.
10. Alternate Source Item supplies the history.
