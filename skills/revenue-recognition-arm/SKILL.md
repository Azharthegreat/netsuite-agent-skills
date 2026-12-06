---
name: revenue-recognition-arm
description: Sets up and troubleshoots NetSuite Advanced Revenue Management (ARM): revenue arrangements and revenue elements, revenue recognition rules, fair value and allocation, forecast and actual revenue plans, the Update Revenue Arrangements and Revenue Plans process, and recognition and reclassification journal entries. Use when a revenue plan is not created, a plan shows Plan Failed, an arrangement has no elements, a recognition journal entry skips a plan, or a new item needs a rule. Configuration and process guide, not accounting advice.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Revenue Recognition in Advanced Revenue Management

A sales order is saved and billed, and the revenue arrangement looks fine, but no revenue plan exists. Or the plan exists and the month-end recognition run skips it. Almost every case is one of a short list of setup mismatches: the item's Create Revenue Plans On value does not fit the rule's Amount Source, an element date is blank, or the update process has not run. This skill walks the chain from source transaction to journal entry and finds the broken link.

This is a configuration and process guide. It is not accounting advice. Confirm revenue treatment, allocation method and journal posting with your accountant or auditor.

## When to use
- A revenue arrangement exists but a revenue element has no plan, or the status says Plan Failed.
- Forecast plans exist but no actual plan, or the reverse.
- Month-end recognition leaves a plan out, or the amounts look wrong after allocation.
- You are designing rules and item settings for a new product, subscription or bundle.
- Someone asks what the Update Revenue Arrangements and Revenue Recognition Plans page actually does.

## Workflow
1. **Confirm the feature set.** Oracle names two features: Advanced Revenue Management (Essentials) and the Revenue Allocation add-on (fair value). Classic Revenue Recognition (schedules and templates) is a separate, older feature that Oracle says is not available to new implementations. Ask which one the account uses. Everything below is ARM. Do not mix classic templates into an ARM answer.
2. **Trace the chain.** Source transaction (sales order, invoice, cash sale and similar) creates a revenue arrangement. Each performance obligation is a revenue element on that arrangement. Each element gets plans built from a revenue recognition rule: at least one forecast plan and one or more actual plans. Revenue is recognised only when recognition journal entries are generated from actual plans. Find where in this chain the record stops.
3. **Read the arrangement first.** Open the arrangement, then the Revenue Elements subtab and the Revenue Arrangement Message subtab. Process status, error count and the Plan Failed status all surface there. Read before changing anything.
4. **Check the item.** On the item record, Accounting subtab and Revenue Recognition/Amortization subtab: Revenue Recognition Rule, Create Revenue Plans On, Direct Revenue Posting, Deferred Revenue Account, Income Account. See `references/rule-design.md` for the valid pairings.
5. **Check the rule.** Revenue > Non-Transaction Revenue Recognition Records > View Revenue Recognition Rules. Confirm recognition method, Amount Source, Rev Rec Start Date Source and End Date Source fit the item's Create Revenue Plans On value.
6. **Check dates and periods.** If a start or end date source is Revenue Element Start Date or End Date, the plan is not generated until someone enters the date on the element. Use `templates/missing-dates-search.md`. Accounting periods must exist for every period the rule spans, or plan creation errors.
7. **Run the update, in order.** Financial > Other Transactions > Update Revenue Arrangements and Revenue Recognition Plans. Run Update Revenue Arrangements first, then Update Revenue Plans. Refresh the Status subtab until Submission Status shows Complete. You cannot update a single arrangement from this page. Filters only narrow the set.
8. **Walk the diagnostic table** in `references/plan-not-created.md` if plans are still missing.
9. **Fair value and allocation (only if Revenue Allocation is enabled).** Allocation ratio is the element's calculated fair value divided by the total calculated fair value. Revenue amount is the ratio times the total discounted sales amount. Total revenue always equals the transaction total. Check Allocation Type on the item (Normal, Exclude, Software) before blaming the price list.
10. **Month-end order.** Revenue recognition first, then deferred revenue reclassification, then recalculate forecast plans if used, then run and save the Deferred Revenue Waterfall report. Both appear on the Period Close Checklist as Recognize Revenue and Reclassify Revenue.
11. **Stop and ask before writing.** Generating recognition or reclassification journal entries, deleting plans, editing arrangements and changing item settings all change the books. Sandbox first. Ask the user before any of it in production.

## Rules
- The arrangement is created from the source about 3 hours later when Revenue Arrangement Update Frequency is Automatic. If the source needs approval, it is created only after approval.
- Revenue Plan Update Frequency set to Automatic runs about every 3 hours using administrator permissions across all subsidiaries. A manual update is limited by the user's subsidiary restrictions and needs the Revenue Arrangement permission.
- Forecast plans never post. Only actual plans drive recognition. Forecast plans cannot be put on hold.
- The item's Create Revenue Plans On must match the rule: Billing and Revenue Arrangement Creation use Event-Percent based on amount, Fulfillment uses Event-Percent based on quantity, Project Progress uses Event-Percent Complete. A mismatch creates no plan and writes an error to the element's Revenue Arrangement Message subtab and the Revenue Recognition Errors portlet.
- Billing and Fulfillment need Rev Rec Start Date Source = Event Date. Fulfillment also needs Advanced Shipping and Can Be Fulfilled/Received on the item.
- Changing Create Revenue Plans On after an arrangement exists can create a duplicate arrangement if the source later changes. Treat it as a migration, not a quick edit.
- Direct Revenue Posting on an item switches ARM off for that item: no element, no arrangement. Oracle says it cannot be changed after the item is used in an ARM transaction.
- A plan with status On Hold is left out of recognition. Removing the hold sets a Catch Up Period from the Default Catch Up Period preference.
- Recognition entries cannot post to closed or locked periods directly. An approved entry posts to the next open period. An unapproved one goes to the period named in Default Posting Period When Transaction Date in Closed Period.
- Clearing Create and Maintain Revenue Element Upon Closed Order stops updates on closed sales orders and closed lines, including plan updates.
- Disable Creation of Forecast Plans turns off both automatic and manual forecast updates.
- Overlapping update runs (same filters and date range within the previous 7 days, before the first finishes) can error.
- If you added an accounting book and plan item account mappings, create the mappings before updating arrangements.
- Custom segments do not support sourcing or filtering for arrangement updates or recognition entries.

## Output
1. The broken link in the chain, named (item setting, rule setting, blank date, missing period, process not run, hold, closed period), with the record and field where it was seen.
2. The exact fix as menu path plus field plus value, marked as sandbox first.
3. The order to re-run: Update Revenue Arrangements, then Update Revenue Plans, then check the Message subtab.
4. If designing: a one-page rule and item matrix (see `references/rule-design.md`).
5. A line for anything that needs "verify in your account".
6. A reminder that treatment is for the user's accountant to confirm.

## Example
Request: "Invoices post but no revenue plan appears for our annual support item. The arrangement exists."

Answer shape: open the arrangement, read the Message subtab on the element. Likely causes in order: the item's Create Revenue Plans On is Billing but the rule's Amount Source is not Event-Percent based on amount, so no plan was built and the error sits in the Message subtab; or the rule's start date source is Revenue Element Start Date and the element date is blank (run the missing-dates search); or Revenue Plan Update Frequency is manual and nobody ran the update. Fix in sandbox, run Update Revenue Arrangements then Update Revenue Plans, confirm an actual plan appears under View Revenue Plans with Revenue Plan Type = Actual. Do not generate recognition journal entries until the user approves.
