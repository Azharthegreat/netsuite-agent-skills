# Revenue plan not created, failed, or skipped

Work top to bottom. Each row is a documented behaviour in Oracle's Advanced Revenue Management pages. Where a row says "verify in your account", Oracle's page does not settle it.

## No plan at all

| Check | Symptom | Fix |
|---|---|---|
| Item has Direct Revenue Posting | No revenue element or arrangement exists | By design: ARM is off for that item. Cannot be changed once the item has been used in an ARM transaction |
| No Revenue Recognition Rule | Element has no rule, no plan | Set the rule on the item (Revenue Recognition/Amortization subtab) or on the element |
| Create Revenue Plans On blank | No plan | A value must be set on the item or on the revenue element |
| Amount Source and Create Revenue Plans On disagree | No plan. Error in the element's Revenue Arrangement Message subtab and the Revenue Recognition Errors portlet | Pair them (see `rule-design.md`) |
| Start or end date source is the element date and the date is blank | No plan until a date is entered | Enter Start Date (actual) or Forecast Start Date (forecast) on the element. Find them with `../templates/missing-dates-search.md` |
| Trigger event has not happened | Billing or fulfillment not yet done, so no actual plan yet | Not a fault. Forecast plan still exists |
| Fulfillment trigger with Can Be Fulfilled/Received cleared on the item | No plan | Check the box. Fulfillment also needs Advanced Shipping |
| Accounting periods missing for the rule's span | Plan creation errors | Create the periods (Set Up Full Year) for every period the rule needs |
| Update never ran | Arrangement or plans not refreshed | Run Update Revenue Arrangements, then Update Revenue Plans. Check Revenue Arrangement Update Frequency and Revenue Plan Update Frequency |
| Source needs approval | No arrangement yet | Arrangement is created only after approval |
| Memorized transaction | No arrangement | Not generated until posted or processed |
| Transaction has Project and Charge Type | No separate arrangement | Its obligations appear on the project's arrangement |
| Closed sales order and Create and Maintain Revenue Element Upon Closed Order clear | Updates stop for closed orders and lines | Set the preference deliberately. Do not flip it in production without a reason |
| Custom recognition method with Project Revenue Event or Subscription Event | Unsupported | Use a supported pairing |
| Charge-based billing, As Charged rule, Planned Work on, no planned time | No forecast charges, so no actual revenue can be recognised | Add planned time entries from project task assignments |

## Forecast plan missing

- Disable Creation of Forecast Plans is on.
- Percent complete rules are not allowed in Rev Rec Forecast Rule.
- Reforecast Method not set means forecast plans cannot be recalculated. Oracle recommends a default in accounting preferences.

## Status Plan Failed

1. Open the arrangement and the element. Read the Revenue Arrangement Message subtab.
2. On the Update page, Status subtab, follow the error count link in the Message column.
3. Fix the cause (usually a row above), then use the Update Revenue Plans button on the arrangement, or the Update page.

## Update process errors

- Overlap error: clicking update again with the same date range and filters before the first finishes. Oracle checks the previous 7 days. Wait for Complete, or change filters.
- You cannot target one arrangement. Narrow with Source Document Number (include prefix, for projects use the project name) or Customer:Project. Source Document Number is disabled when Source Type is All.
- Manual runs only touch subsidiaries the user can access.

## Plan exists but recognition skips it

| Check | Fix |
|---|---|
| Status is On Hold | Clear Hold Revenue Recognition, choose a Catch Up Period |
| Filters on the recognition page exclude it (subsidiary, book, item type, transaction date, deferral account) | Widen the filters. Subsidiary is required in OneWorld. Accounting Book is required with Multi-Book |
| Planned period is after the Posting Period selected | Select a later posting period, or tick Include Prior Periods for earlier ones |
| Period closed or locked | Entry cannot post there. See closed-period rules in SKILL.md |
| List shows 100 plans only | With Select Individual Schedules clear, the list caps at 100. Use Estimate to count all |
| Multiple pages | Mark All affects the current page. Click Create Journal Entries once per page |
| "Plans were updated during processing" error | Return to the page, keep the same criteria, run again |
| Voided or deleted journal | Plan becomes available again in the same period as the voided journal |

## Allocation looks wrong (Revenue Allocation enabled)

- Total of calculated fair values need not match anything. Total revenue must equal the transaction total.
- Allocation Type Exclude uses the discounted sales amount as revenue and skips allocation. Software uses the residual method if any fair value is an estimate.
- Rounding differences go to the element with the greatest absolute revenue amount.
- Fair value price list edits affect only new performance obligations, not existing arrangements.
- Reallocation is a separate action on the arrangement. Verify in your account before bulk use.

## Not verified here

- Exact wording of every error in the Message subtab. Copy it from the account, do not guess.
- Plan status transitions beyond Not Started, In Progress, On Hold and Complete.
