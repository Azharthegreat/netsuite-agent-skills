# Formula fields, calculated measures and pivot summaries

## Formula field (dataset level)
- Created in the Dataset Builder with Formulas. Evaluates row by row. One value per row.
- You pick an output type (for example Boolean, which returns True, False or NULL). Oracle says each output type works only with certain fields and SQL functions. The Functions subtab of the Formula Field window describes each supported function.
- If a formula field is used as a measure in a pivot or chart, the pivot aggregates the row-level values (for example a sum).
- Per Oracle's Formula Fields help (as summarised from search, verify in your account): a custom formula field cannot be based on another formula field, and aggregate and non-aggregate SQL functions cannot be mixed in one formula.
- Currency conversion in the Data Grid needs a custom formula field (Oracle, from 20.1).
- Raw value of a field in a formula uses the `#raw` form. Oracle's System Note dataset page uses `{linetransactionid#raw}` as the example.

## Calculated measure (workbook level)
- Created in a pivot or chart from the Layout Panel or a measure's Field Menu. Marked with a calculator icon.
- Works on aggregated results using arithmetic on base measures, column values or other measures.
- Use for ratios and variances: profit divided by sales, year over year change.

## Why it matters
Formula field: `amount` per row. Pivot sums it. Total sales is correct.
Calculated measure: `sum(profit) / sum(sales)`. Correct.
Formula field `profit / sales` per row, then summed: wrong, because the sum of row ratios is not the ratio of sums.

## Summary types
Each date or numeric field in a pivot has a summary type chosen from its Field Menu. The options vary by field type. Pivot measure-based filters cannot be applied to date or text fields whose aggregation is Min or Max (Oracle known limitation).

## Conditional formatting
Not available on datasets. Available on workbook table views and pivot tables. Percentages in rules use decimals (0.2 not 20%). Measures in several currencies must be converted or consolidated first.
