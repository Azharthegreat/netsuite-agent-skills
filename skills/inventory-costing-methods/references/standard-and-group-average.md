# Standard costing and Group Average costing

## Standard costing

From Oracle's Standard Costing and Transactions, Revalue Standard Cost Inventory and Standard Costing FAQ pages.

| Transaction | Asset recorded at | Difference goes to |
|---|---|---|
| Purchase order receipt | Standard cost | Purchase Price Variance. Actual cost is credited to Accrued Purchases. |
| Receipt with landed cost | Standard cost | Purchase Price Variance, not split into cost categories |
| Transfer order receipt | Standard cost | Gain/Loss from transfer price versus source standard, plus variance between origin and destination standard costs. In Transit is cleared by the loss on the fulfillment. |
| Inventory transfer | Each location's standard | Variance for the difference in standard costs between locations |
| Assembly build | Standard cost | Variances, split by cost category and variance type |
| Assembly unbuild | Standard cost | Unbuild Variances, account set on item records |

Valuation granularity: non-lot, non-serial items per cost category. Lot items per cost category and lot. Serial items per cost category and serial number.

### Changing standard cost

- Editing Standard Cost on the item does not change the planned standard cost and does not revalue. Edit the planned standard cost record or run a cost rollup, then enter an inventory cost revaluation.
- Revaluation sets the standard cost from an effective date and recalculates on-hand value: standard cost times quantity on hand. For assemblies it is calculated per cost component.
- Manual entry: Oracle's Inventory Cost Revaluation record page gives Transactions > Inventory > Revalue Inventory Cost, while the manual entry page gives Transactions > Accounting > Revalue Inventory Cost. Use the one your menu shows. Bulk: Lists > Accounting > Revalue Standard Cost Inventory (from a search summary, verify in your account). The record appears only with the Standard Costing feature enabled.
- Backdating is allowed unless the date is in a closed period.
- One revaluation per item, location and date.
- Components using Average costing can still be included in the cost rollup.
- Multi-Book Accounting has its own revaluation page. See Oracle's Revaluation and Multi-Book Accounting.
- Fulfillments, adjustments and returns under standard costing were not covered by the pages used. Verify in your account.

## Group Average costing

From Oracle's Group Average Costing page.

- Requires Multi-Location Inventory.
- Applies to inventory and assembly items.
- Locations are put in a location costing group. Items are not assigned to groups.
- Group average cost = total group inventory value divided by total group quantity. Recalculated after each transaction that affects costing at a member location, then synced to every location in the group.
- Item fulfillment uses the group cost, so the average does not change.
- Item receipt or inventory adjustment at a different rate changes the group average.
- If a Group Average item sits at a location not in a group, its method is Average.
- Inventory Adjustment Worksheets cannot be used.
- The method cannot be changed after the item is saved.
- OneWorld: all subsidiaries in a group need the same base currency. With Multi-Book and Multiple Currencies, same secondary books and identical currencies.
- Preference: Include In-Transit Value in Group Average Cost Calculations (needs the Set Up Accounting permission), under Items/Transactions Accounting Preferences.
- A fulfillment at a second location that goes underwater can still receive the group average cost.
- Each location's book value can drift from quantity times group cost. The Balance Location Costing Group Accounts page posts GL adjustments to bring them back in line. Oracle's help recommends running it at the end of each period. Its menu path was not found on the pages used: verify in your account.
- Enabling steps are on Oracle's Enabling Group Average Costing page. Whether Group Average is shown to every account depends on features and edition: verify in your account.

## Specific and Lot Numbered

Listed by Oracle: Specific uses the exact cost of the serial number entered. Lot Numbered tracks purchase, stock and sale of a quantity assigned a lot number. Details are on the Lot Numbered Items page. See `lot-and-serial-numbers`.
