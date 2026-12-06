# Work order statuses and build flows

From Oracle's Assembly Work Orders, Entering a Work Order, Using WIP on Work Orders and Manufacturing Work In Process topics.

## Statuses Oracle documents

| Status | Oracle's definition | Notes |
|---|---|---|
| Planned | No components are committed regardless of commit option settings. | Created by planning runs or entered manually. |
| Released | No transaction has posted and no activities recorded. Components can be committed based on commit option settings. | Default status on Enter Work Orders, firmed by default. WIP checkbox only available here. |
| In Process | A transaction has been posted. | Set automatically. |
| Built | Quantity built equals quantity planned. | Set automatically. |
| Closed | Accounting is finalised. | Closing zeroes component back orders. |
| Cancelled | Not documented for work orders on the pages used. | Verify in your account. |

Default Work Order Status in Manufacturing Preferences offers Firm Planned, Open Planned or Released. Firm Planned orders cannot be rescheduled and must be set to Released before components commit.

## Three flows

| Flow | Records | Where stock and GL move |
|---|---|---|
| Direct build | Assembly Build (Transactions > Manufacturing > Build Assemblies) | Assembly stock up, component stock down, at the build. |
| Non-WIP work order | Work order, then Assembly Build entered against it | Same as direct build. The build marks the order. |
| WIP work order | Work Order Issue, Work Order Completion, Work Order Close | Issue moves components to WIP, completion moves value to the assembly asset, close reconciles variances. |

## WIP GL shape (Oracle's table, simplified)

| Transaction | Debit | Credit |
|---|---|---|
| Issue (consumption) | WIP | Component asset |
| Completion | Assembly asset | WIP |
| Close | Variance handling against WIP (see Oracle's table) | WIP |

Oracle's WIP page lists the Close row in a way that is hard to read. Check a Close posting with a test order and the GL Impact of the transaction before relying on this table.

## Completion details

- A completion records finished quantity. It does not record material use unless entered with backflush.
- Backflush is for consumption that earlier issues did not record. Component quantities can be set only with backflush on.
- No routing: quantity is required and cannot exceed the work order quantity. Routing: start operation and end operation are required and quantity cannot be updated.
- The work order must use WIP and must not be closed, or the completion fails. Through web services, adding a completion without a created-from work order returns: "Transaction can only be created from a work order."
- Menu: Transactions > Manufacturing > Enter Completions, or the Enter Completions and Enter Completions With Backflush buttons on the work order.
- Oracle's search results state that from 2024.1 issues and completions are created separately. Verify in your release.

## Manufacturing preferences worth knowing

| Preference | Effect |
|---|---|
| Manufacturing Issue Based on Commitment | Limit to Committed, Allow Uncommitted, Ignore Commitment. |
| Allow Overage on Work Order Transactions | When cleared, entry is capped at quantity remaining. |
| Default Unbuild Variance Account | Receives unbuild variances, otherwise Cost of Goods Sold. |
| Default WIP Account, WIP Cost Variance, Scrap | Required if WIP is on for any location. |
| Average Cost Completion Unit Cost | Average Cost or Open WIP Amount. |
| Allow Purchase of Assembly Items | Lets assemblies appear on purchase transactions. |
| Check Completed Quantity in Prior Operations During Operation Completion | No Verification, Require Confirmation before Saving, or do not allow saving. |
| Show Planned Capacity on Work Orders | Shows the Planned Time subtab. |
| Automatically Fill Actual Production Start and End Dates | When cleared, enter the dates manually on each order. |
| Do Not Store Zero Quantity Components on Transaction Lines | New transactions only, per transaction type. |

Menu path (Oracle's Manufacturing Preferences page): Setup > Manufacturing > Manufacturing Preferences. Manufacturing Issue Based on Commitment sits in the Production Planning, Scheduling and Allocation section. Default Work Order Status and Allow Overage on Work Order Transactions sit in the Production Execution section.

## Manufacturing Routing setup order (Oracle)

1. Enable the feature. 2. Define cost categories. 3. Define charge items. 4. Create cost templates. 5. Define resources. 6. Create routings. 7. Set up standard costing if required.

Routing works with WIP work orders and standard or average costing assemblies only. Operation tasks are created from the routing when the work order is saved, and appear on the Operations subtab.
