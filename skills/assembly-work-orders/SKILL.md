---
name: assembly-work-orders
description: Explains and troubleshoots NetSuite manufacturing records: assembly items, bills of materials (Advanced Bill of Materials records and revisions versus legacy embedded member lists), assembly builds versus work orders, work order statuses, component issue and completion, closing, unbuild, WIP and Manufacturing Routing. Use when a work order will not build, components are not committed, an assembly build is rejected, a BOM revision picks the wrong members, WIP issue or completion fails, or someone asks how to reverse a build.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Assembly Items, BOMs and Work Orders

Manufacturing questions in NetSuite usually come down to three confusions: which record builds the assembly (a direct Assembly Build or a work order), which BOM members apply on a given date, and whether the work order is a WIP order. A wrong answer here shows up as components that were never committed, an assembly that cannot be built, or WIP balances that never clear. This skill gives an ordered way to find which of the three it is.

## When to use
- A work order will not release, will not build, or sits in the wrong status.
- The Components subtab shows the wrong members or quantities for a date.
- An Assembly Build, Work Order Issue, Work Order Completion or Close is rejected or posts unexpected amounts.
- Someone needs to reverse a build, or move from legacy BOMs to Advanced Bill of Materials.
- WIP or Manufacturing Routing is being switched on and the setup order is unclear.

## Workflow
1. **Identify the model in use.** Ask which of these the account uses: direct builds (Transactions > Manufacturing > Build Assemblies), non-WIP work orders (the build is an Assembly Build entered against the work order), or WIP work orders (separate Work Order Issue, Work Order Completion and Work Order Close). The Work Orders feature is required for work orders. WIP is a separate feature and the WIP checkbox on the order only appears while the status is Released.
2. **Identify the BOM model.** Oracle states that BOMs with components embedded in the assembly item are no longer supported from NetSuite 2023.1 and points to the free Advanced Bill of Materials feature, which migrates existing BOMs when enabled. With it, BOMs are records (Lists > Supply Chain > Bills of Materials) with revisions, linked to assemblies on the item's Manufacturing subtab, with a Master Default or Default for Location choice. Legacy BOMs stay as read-only copies unless the Allow Editing of Legacy BOMs preference is on (verify wording in your account).
3. **Check which members apply.** Members are included by effective and obsolete dates or revisions. The date used is the work order transaction date, or the production start date when Demand Planning is enabled (Oracle's BOM member control page). With Advanced BOM the work order picks the BOM revision from revision effective dates and the Production Start Date. On an Assembly Build, the BOM Revision defaults from the transaction date. Editing a revision date does not change transactions already saved.
4. **Check the work order status.** Planned: nothing committed whatever the commit settings. Released: nothing posted, components can commit per settings. In Process: a transaction has posted. Built: built equals planned quantity. Closed: finalised. Oracle's status page does not document a Cancelled work order status: verify in your account. See `references/statuses-and-flows.md`.
5. **Check commitment.** On the work order, components commit from the header Location when Multi-Location Inventory is on, but availability on a line is calculated across all locations. The Manufacturing Issue Based on Commitment preference (Setup > Manufacturing > Manufacturing Preferences) decides whether a build can exceed what is committed: Limit to Committed, Allow Uncommitted or Ignore Commitment. Allow Overage on Work Order Transactions caps entry at the quantity remaining when cleared.
6. **Check the build record.** Direct build or non-WIP build: Buildable Quantity shows the maximum, Quantity to Build and Date must fit an open Posting Period, serialized assemblies need serial numbers, lot assemblies need an Expiration Date, bin-managed locations need bins, and builds and unbuilds are done in base units of measure. Component quantities can be changed on the Components subtab for one build.
7. **For WIP orders check the accounts and location.** Default WIP Account, Default WIP Cost Variance Account and Default Scrap Account are required if WIP is checked for any location. The WIP line location must be the same on issue, completion and close. The assembly item must be set up as a WIP assembly. You cannot clear the WIP checkbox once a posting assembly transaction exists.
8. **For routing check the limits.** Manufacturing Routing works only on WIP work orders and only for assemblies on standard or average costing. A completion on a routed order needs a start operation and an end operation instead of a quantity.
9. **For reversals pick the right record.** Unbuild from the Assembly Build (Unbuild button) or enter one at Transactions > Manufacturing > Unbuild Assemblies. The unbuild quantity cannot exceed the built quantity. Closing a work order is not a reversal: it finalises accounting and zeroes the component back orders.
10. **Stop before writing.** Releasing, building, closing, unbuilding or editing a BOM changes inventory and the GL. Describe the change and ask the user to confirm, and do it in sandbox first.

## Rules
- A work order is the plan. The Assembly Build, or the issue and completion records for WIP, record production. After a build is attached the Assembly, Mark Sub-Assemblies Phantom and Quantity fields lock. To change the quantity, close the order and copy it or enter a new one.
- Entering a work order: Transactions > Manufacturing > Enter Work Orders. Entering builds directly against an assembly that uses work orders is the wrong path: complete the build through the work order.
- Closing a work order sets the component back order to zero and has no financial impact on the assembly created (Oracle's Entering a Work Order page). The mass route is Transactions > Manufacturing > Close Work Orders, which by default lists orders that are not In Process or Built unless Include In-Process Work Orders is checked.
- A closed non-WIP work order can be reopened only while built quantity is below the ordered quantity. A partly built order returns to In Process, any other goes to the default status in Manufacturing Preferences.
- Changing the Assembly field on a work order reloads the BOM. Clearing Mark Sub-Assemblies Phantom does not refresh the Items subtab.
- Commitment Confirmed on a component line stops reallocation of that committed quantity to another order.
- Component Yield and BOM Quantity differ: Quantity on the Items subtab is calculated from BOM Quantity and yield loss.
- Unbuild costing uses historical costs. A difference between assembly cost and unbuild cost posts to the Unbuild Variance account on the item, or Cost of Goods Sold if none is set.
- With WIP and routing, assets and expenses post to the WIP account during assembly, then move to the Asset for Assembly account when assembly finishes.
- Revision Control cannot be set on a matrix parent, but it can be set on matrix subitems. With Advanced BOM on a matrix, the BOM sublist is on the Manufacturing subtab and Update Matrix can copy the parent BOM to subitems.
- Where Oracle's pages do not give a menu path or a message text, say so. Manufacturing Preferences are at Setup > Manufacturing > Manufacturing Preferences (Oracle). Other preference paths in this skill come from Oracle's page text, check them in the account.

## Output
1. The model found: direct build, non-WIP work order or WIP work order, and legacy BOM or Advanced BOM.
2. The ordered findings: which step failed, with the record, field and preference involved.
3. The fix as steps for the user to run, marked sandbox first.
4. Anything not verified, such as work order Cancelled behaviour or exact error text.

## Example
Request: "Work order WO-1001 shows components but the build button throws an error and Buildable Quantity is zero."

Answer shape: confirm the status is Released or In Process, then check component commitment on the Items subtab. If the lines are uncommitted and Manufacturing Issue Based on Commitment is Limit to Committed, the build cannot proceed until stock is committed. Look at the commit settings (Planned status commits nothing), then at availability at the work order Location versus the line, then at the BOM revision date. If all three are fine, check lot, serial and bin requirements on the build. Report each check with its result. Do not change the preference to Ignore Commitment as a fix without telling the user it removes the guard on all builds.

See also `references/errors-and-diagnosis.md`, `lot-and-serial-numbers`, `bins-and-wms-basics`, `landed-cost` and `period-close-checklist`.
