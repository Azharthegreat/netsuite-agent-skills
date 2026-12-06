# Symptoms and ordered diagnosis

Oracle's manufacturing pages describe behaviour more than error text. Where this table gives a message, it is quoted from Oracle. Everything else is a symptom with a cause to check, not a message string.

| Symptom | Check in this order | Documented basis |
|---|---|---|
| Cannot build, Buildable Quantity is 0 | 1. Component stock at the build Location. 2. Commitment on the work order lines. 3. Manufacturing Issue Based on Commitment. 4. BOM revision date. | Building Assembly Items, Manufacturing Preferences |
| Components not committed on a new work order | 1. Status is Planned. 2. Default Commitment Options for Work Order is Do Not Commit. 3. Available quantity at the Location. | Assembly Work Orders, Inventory Allocation Preferences |
| Build quantity exceeds committed | Preference is Limit to Committed. Allow Uncommitted leaves items uncommitted after the build is saved. | Manufacturing Preferences |
| Cannot enter more than remaining | Allow Overage on Work Order Transactions is cleared. | Manufacturing Preferences |
| Wrong component on the order | 1. Which date applied: work order date or production start date. 2. Effective and obsolete revisions on the member. 3. Whether the BOM revision was chosen by the order. 4. Whether the order was created before the revision change. | BOM Member Control, Entering a Work Order |
| Cannot change quantity or assembly on a work order | A build is already attached. Close it and copy it. | Entering a Work Order |
| Posting period error on a build | The Posting Period is closed. | Building Assembly Items |
| Serial or expiration prompts on build | Serialized assemblies need serial numbers, lot assemblies need an Expiration Date, bin locations need bins. | Building Assembly Items |
| Cannot build in purchase units | Builds and unbuilds are in base units of measure only. | Unbuilding pages |
| Cannot unbuild the quantity | Quantity to Unbuild cannot exceed Quantity Built. | Unbuilding pages |
| WIP checkbox not available | Status is not Released, or WIP is not enabled. | Entering a Work Order |
| Cannot clear WIP | A posting assembly transaction exists. | Using WIP on Work Orders |
| Completion fails on a work order | Work order does not use WIP, is invalid or closed. For add without a created-from order: "Transaction can only be created from a work order." | Work Order Completion |
| WIP issue or close does not match | The WIP line location differs between issue, completion and close. | Manufacturing Work In Process |
| Routing option missing | Order is not WIP, or the assembly is not on standard or average costing. | Manufacturing Routing |
| Variance posts to Cost of Goods Sold on unbuild | Item has no Unbuild Variance account. Set it on the item or in Manufacturing Preferences. | Unbuild pages, Manufacturing Preferences |
| Standard cost assembly shows odd variance | Standard cost build posts assembly at standard, components relieved at standard, difference to Variances. | Standard Costing and Transactions |

## Before reversing anything

- Prefer an unbuild for a finished build over editing or deleting component transactions.
- Oracle's unbuild topic list includes "Entering an Inventory Adjustment Before the Unbuild" and "Assembly Unbuilds and the Adjust Inventory Worksheet". Read both before unbuilding items that have been shipped or adjusted since the build.
- Do not reopen a closed accounting period without the controller's approval. See `period-close-checklist`.

## Not verified here

- Whether a work order Cancelled status exists in your release.
- Exact UI error text for build rejections other than the quoted web services message.
