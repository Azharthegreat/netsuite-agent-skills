# Matrix item CSV import

From Oracle's Setting Up Your CSV File for Matrix Items Import, Mapping Fields for Matrix Items Import and Tips for Matrix Items Import. The Import Assistant is at Setup > Import/Export > Import Tasks > Import CSV Records.

## Columns

| Column | Parent row | Child row |
|---|---|---|
| External ID | Unique value (Oracle prefers it for all CSV imports) | Unique value |
| Item Name/Number | Parent name | Child name |
| Display Name/Code | Optional | Optional |
| One column per option list (for example Color, Size) | Blank | Values from the custom list |
| Matrix Type | Parent Matrix Item | Child Matrix Item |
| Subitem of | Blank | Parent's Item Name/Number |
| Asset Account, Cost of Goods Sold account, Income Account | Set | Set again on every child |
| Units Type (if Multiple Units of Measure) | Set | Set again on every child |

Oracle's sample puts the parent row first but does not state that the order is required. Keep the parent first anyway.

## Behaviour to plan for

- In the UI, selecting options creates all children. In an import, every parent and every child needs its own row.
- A child limit of 2000 applies per parent.
- Matrix option fields are mapped by hand. In the NetSuite Fields pane they are named Matrix Option followed by the custom list name.
- Values in option columns must match the custom list values exactly.
- Each child can carry its own pricing data.
- You can add children to an existing parent by importing child rows with Subitem of.
- You cannot change option values, the parent, or the matrix type of an existing child, and you cannot delete options with an import.
- An import cannot update children as a group from the parent record. Each child is updated by its own row. Use Update Matrix in the UI for group changes.
- Facet fields that are not matrix options must have identical values on all children.

## Test plan

1. Create the custom lists and custom item fields first. Do not import options that do not exist.
2. Import one parent and two children in sandbox.
3. Open the parent and each child: check name, accounts, Units Type, price and the Matrix subtab.
4. Check the Matrix Item Name Template result on the children.
5. Only then import the full file.
6. Keep the import job's CSV Response file with the change record.

## Not verified

- Whether a mixed CSV with parent rows after child rows works in your release.
- Whether child price levels copy from the parent on import.
