---
name: fixed-assets-management
description: Explains and troubleshoots NetSuite Fixed Assets Management (FAM), the SuiteApp that tracks assets and depreciation. Covers asset types, accounting and alternate (tax) depreciation methods, asset proposals from transactions, creating assets by hand or CSV, the depreciation run and its stages, disposals by sale or write-off, transfers, the Process Status page, and common problems such as assets skipped by depreciation, proposals that miss bills, stuck background processes and missing methods after install. Use when depreciation does not post, an asset is not proposed, a disposal or transfer needs planning, or someone asks how FAM is set up. Marks what is SuiteApp-specific.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Fixed Assets Management

A purchase bill for a laptop posts to a fixed asset account and nobody creates the asset. Depreciation runs and skips half the register. A disposal is clicked on the wrong asset and cannot be undone. FAM is a SuiteApp (a managed bundle), so its menus, scripts and records are not core NetSuite. This skill covers the flow from asset type to disposal, and how to read the Process Status page when something stalls.

Everything here is about the Fixed Assets Management SuiteApp, not core NetSuite. It is a configuration and process guide, not accounting or tax advice. Depreciation policy, useful lives and tax treatment belong to the user's accountant and tax adviser.

## When to use
- Depreciation did not run, did not post, or skipped assets.
- A capital purchase never appeared on the Asset Proposal page.
- An asset type, method or account is being set up or changed.
- An asset must be sold, written off, transferred or imported.
- A background process is stuck at In Progress, Queued or Failed.
- A bundle upgrade fails or depreciation methods are missing after install.

## Workflow
1. **Confirm FAM is installed and what version.** FAM is an optional paid module installed as a managed bundle that updates automatically. The Fixed Assets menu should exist. In a sandbox, if you see "You have not granted access to the bundle", the bundle is not shared to the sandbox and Customer Support must submit a Bundle Provisioning Request.
2. **Check the system setup.** Fixed Assets > Setup > System Setup. On the Asset Management subtab the preferences matter: Propose Approved Transactions Only, Restrict Ability to Reject Proposals, Use Lease Term as Asset Life, Summarize Journals By (Parent, Sub-Category, Asset Type), Allow Future-dated Depreciation, Use Accounting Period Dates for Depreciation, the three Post on Location, Class, Department Change boxes, Write-down using Depreciation Account, and Asset Disposal Invoice Form. See `references/setup-reference.md`.
3. **Check the accounts.** FAM account fields (Asset Account, Depreciation Account, Depreciation Charge Account, Write Off, Write Down, Disposal Cost) accept only specific account types. Asset and Depreciation Accounts must be Fixed Asset accounts. For transfers across subsidiaries you also need Asset Transfer Account records. Confirm with the user's accountant before assigning any of them.
4. **Set up asset types.** Fixed Assets > Setup > Asset Types > New. Every asset must have one. The type supplies defaults (Accounting Method, Residual Percentage, Asset Lifetime in multiples of the depreciation period, accounts, other methods) and groups assets in reports and processing. The Lifetimes subtab appears after the first save. Operating Lease is one-way: it cannot be reverted to a normal type.
5. **Choose depreciation methods.** Each asset needs a method. Preconfigured methods include Straight Line, Fixed Declining, Sum of Years Digits, Asset Usage, 150DB, 200DB, 250DB, Zero Depreciation and others. Methods can be linked so an asset changes method part way through its life. Book depreciation posts journals. Alternate (tax) methods are tracked separately and do not post to the GL. See `references/setup-reference.md`.
6. **Create assets.** Three routes: from transactions (proposal), by CSV import for migration, or by hand at Fixed Assets > Lists > Assets > New. Assets created by hand or by CSV are not posted to the fixed asset GL accounts automatically. Journals must be created manually. For FAM scripts to run on CSV-imported assets, enable Run Server Scripts on CSV Import in System Setup and Run Server SuiteScript and Trigger Workflows in CSV Import Preferences.
7. **Proposals.** Fixed Assets > Transactions > Asset Proposal. Set the date range, subsidiary (with Include Children if needed) and asset types, then Propose New Assets. This starts a scheduled script, so it queues. Review the Proposed Assets sublist, then Generate Assets. If a bill is missing, check the date range, subsidiary, asset type, whether it posted to a fixed asset GL account, the Propose Approved Transactions Only preference, and whether another script is still running (bills may not appear until other scheduled scripts finish).
8. **Depreciate.** Fixed Assets > Transactions > Asset Depreciation. Pick asset types, subsidiaries, a Depreciation Period date and an optional reference, then Depreciate Assets. Follow the Process Status page (Fixed Assets > Background Processing > Status). Oracle's seven stages are in `references/process-status.md`. The depreciation date must fall in an existing accounting period or no journal is created. Depreciation posts to the subsidiary where the asset sits. Stop and ask the user before a depreciation run in production: it posts journals.
9. **Dispose.** Fixed Assets > Transactions > Asset Disposal. Write-off sets book value to zero. Sale takes proceeds and posts the gain or loss and creates an invoice from a Disposal Item. Oracle warns you can no longer retrieve disposed assets. Confirm the asset, date and quantity with the user before clicking Dispose.
10. **Transfer.** Fixed Assets > Transactions > Asset Transfer. You change department, class, location, subsidiary or asset type, but not the asset type at the same time as the others. Catch-up depreciation is calculated, and it is not rolled back if the transfer fails. Inline edit and mass update do not transfer assets.
11. **Diagnose stuck work.** Read the Process Status page: one process runs at a time. Use `references/common-issues.md`.

## Rules
- FAM depends on scheduled scripts and background process records. Only one process may be In Progress. Others queue. Check Script Deployment Status for running scripts before starting another run.
- Depreciation starts from the In-Service Date (the depreciation start date). When an asset is created from a transaction, the transaction date becomes both the purchase date and the depreciation start date.
- FAM does not support the Multiple Calendar feature and uses the standard calendar. A custom fiscal calendar can give wrong data.
- Depreciation expense posts to the same subsidiary where the asset resides. Cross-subsidiary depreciation posting is not supported.
- FAM does not generate a parallel set of books. Multi-Book Accounting has its own topic: Multi-Book Accounting for Fixed Assets Management.
- With Require Approvals on Journal Entries on, depreciation, disposal and transfer journals may need an administrator to approve them before they post. With Custom Transactions and Use Custom Journals on, FAM creates its own journal type and you set its status to Approved.
- If the period for an adjustment-period setup is closed, depreciation posts to the next open period.
- Changing Summarize Journals By deletes existing forecasts. The depreciation script recreates them.
- A disposed asset cannot be retrieved. Plan and check the asset, date and quantity, then run. Test in sandbox first.
- SuiteApp-specific: the Fixed Asset Error Recovery Script and its deployments, Process Status, FAM saved searches and the FAM - Asset custom form. None of these exist without the bundle.
- Never publish real asset tags or serial numbers in a shared file. Use placeholders.

## Output
1. The setup checklist with each preference and account type, and what is missing.
2. For a failed run: the Process Status page stage, the status and error, and the cause with evidence.
3. For a disposal or transfer: a plan with asset, date, type, expected journal effect, approvals, and a stop for confirmation.
4. A SuiteApp-specific marker on anything that applies only to FAM.
5. A line for anything not verified.

## Example
Request: "Last month's depreciation shows Completed but three assets have no journal."

Answer shape: open the Process Status page and read the stages. Stage 1 creates schedule values for assets without a schedule, stage 2 creates the journal. Check the three assets: Depreciation Active, depreciation start date, asset type and subsidiary selected on the run, and whether the depreciation date fell in an existing period. Zero depreciation creates a zero-value history record and no journal. Rerun only for the missing asset type after the user agrees. Note that nothing was changed.
