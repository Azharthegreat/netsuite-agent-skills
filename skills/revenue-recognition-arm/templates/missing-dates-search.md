# Saved search: revenue elements with missing dates

Oracle's "Searching for Revenue Elements with Missing Dates" recommends a saved search. Rules that take their start or end date from the revenue element produce no plan until the date is entered.

## Build (Lists > Search > Saved Searches > New > Revenue Element)

Criteria:
- Revenue Recognition Rule (or Forecast Rule): is any of the rules whose date source is Revenue Element Start Date or Revenue Element End Date.
- Start Date: is empty (for actual plans).
- End Date: is empty (when the end source is Revenue Element End Date).
- Forecast Start Date: is empty (for forecast plans).
- Forecast End Date: is empty.

Use one criteria group per case with OR between them, or build four searches.

Results columns:
- Revenue Arrangement (so you can open and edit it)
- Item
- Customer
- Source Date
- Revenue Recognition Rule
- Start Date, End Date, Forecast Start Date, Forecast End Date

Field names above follow Oracle's Revenue Element Field Reference. Confirm the exact labels in the Criteria and Results subtabs of your account.

## Fix

1. Open the arrangement from the result.
2. Revenue Elements subtab: enter the start date (actual rule) or Forecast Start Date (forecast rule), and the end date if needed.
3. Save, then run Update Revenue Plans.

## Caution

If revenue is already recognised on a plan, changing the element date does not update that plan's Rev Rec Start Date or Planned Periods (Oracle). Ask the user before editing dates on elements that have recognised revenue. Do it in sandbox first.
