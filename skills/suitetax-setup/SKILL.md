---
name: suitetax-setup
description: Sets up and troubleshoots NetSuite SuiteTax and explains how it differs from legacy tax. Covers the tax engine, nexuses and subsidiary tax registrations, tax types and tax codes, entity tax registrations, item taxability, the Tax Details subtab and overrides, nexus determination, migration from legacy tax, and the common setup mistakes and error messages. Use when SuiteTax is being enabled or migrated, a transaction will not save because of tax setup, the nexus or tax code is not what you expected, or someone asks whether to use SuiteTax or legacy tax. Configuration guide only; confirm rules with a tax adviser.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# SuiteTax Setup

A subsidiary has two nexuses, one engine and no tax registration number on the invoice. The invoice picks the wrong nexus, or refuses to save with a message about a tax calculation plugin. Legacy tax put the rate in the tax code. SuiteTax puts the calculation in a tax engine and leaves the tax code as a placeholder for what the engine returns. Most problems come from treating one as the other. This skill sets the pieces up in order and reads the errors.

This is a configuration guide. It is not tax advice. Tax rules differ by country, state and product, and change. Tell the user to confirm nexus, registrations, exemptions, rates and reporting with a qualified tax adviser before go-live.

## When to use
- A decision between SuiteTax and legacy tax, or a migration plan between them.
- A new SuiteTax setup: nexuses, engine, registrations, tax types, tax codes.
- A transaction fails to save or shows the wrong nexus, tax code or amount.
- Customers or vendors need tax registration numbers or default tax codes.
- Someone needs to override tax details on a transaction.

## Workflow
1. **Decide legacy or SuiteTax, and stop on the irreversible step.** SuiteTax is account-level (not per subsidiary) and cannot be disabled once enabled. Test in a sandbox first. Check incompatible features, SuiteApps and bundles (Oracle's Known Limitations page), and ask third-party integration vendors about compatibility. See `references/suitetax-vs-legacy.md`. Stop and ask the user before enabling it in production.
2. **Enable.** Setup > Company > Enable Features, Tax subtab, check SuiteTax. Only administrators can. Incompatible features and bundles must be removed first. After enabling, taxable transactions are locked for creation and editing until you set up the tax engine for subsidiary tax registrations and confirm the setup is complete.
3. **Create nexuses.** Setup > Tax > Nexuses. Fields include country, state, description, Tax Agency, Parent Nexus (a hierarchy within one country), and Inactive. Tax Point Date is switched on at nexus level where used. One nexus per jurisdiction.
4. **Add the tax engine.** Free engines named in Oracle's migration FAQ: SuiteTax Engine, India Localization SuiteTax Engine, SuiteTax LATAM engine. Partner engines are listed in Oracle's Partner Tax Engines topic. Only engines added and activated in the account appear in the Tax Engine list.
5. **Assign tax registrations to each subsidiary.** Setup > Company > Subsidiaries (the menu path wording varies by release), Edit, Tax Registrations subtab: country, nexus, Tax Registration Number (max 30 characters), Tax Engine, Effective From, Valid Until. Every registration needs either a tax engine or the Tax-Exempt box. The Tax Agency fills from the nexus. You need the Subsidiaries and Subsidiary - Tax Engine Selection permissions at Edit or higher. Do not delete a registration that has transactions: set Valid Until.
6. **Provision and check tax types and tax codes.** The engine provisions tax codes for new transactions. A tax type belongs to a nexus and sets where tax posts (Payables Account for sales, Receivables Account for purchases). Setup > Tax > Tax Types > New and Setup > Tax > Tax Codes > New. A tax code must reference a tax type and its type cannot change after save. Special tax types, one per record: Does Not Add To Transaction Total, Post To Item Cost, Tax Included in Net Amount, Reverse Charge. See `references/tax-types-and-codes.md`.
7. **Set up entities.** With SuiteTax, entity records get a Default Tax Reg. field and a Tax Registrations subtab (country, nexus, address, tax registration number, default tax code or group per nexus). The legacy tax fields leave the Financial subtab. A transaction counts as tax registered only if the registration number is on the transaction, not merely on the customer.
8. **Set up item taxability.** Legacy item fields (Tax Schedule, Taxable, Tax Code and others) are removed from item records. Item taxability is configured in the engine. For the US SuiteTax Engine: Non-taxability Rules for items, exemption certificates, entity default tax codes and groups, tax rate types, and nexus preferences, all under the SuiteTax Engine setup. Other engines have their own setup. Oracle's US pages used here did not give the full lookup order: read "Tax Code Lookup Logic for United States" before explaining any result.
9. **Test transactions in sandbox.** Create a sale and a purchase for each nexus, open the Tax Details subtab, and read nexus, tax type, tax code, basis, rate and amount. The Summary box shows Tax Total and tax by type. Compare with a tax adviser's expected result.
10. **Overrides.** Tax Details Override on a transaction lets a user with at least Edit on the Tax Details Tab permission change type, code, basis, rate and amount. All fields are required, preview is off, and clearing the box deletes calculated amounts. Without saved tax details you must tick Nexus Override and pick a nexus first. SuiteQL or ODBC access to tax details needs the Transaction Tax Details permission.
11. **Migration (legacy to SuiteTax).** Legacy tax codes become inactive but stay on history. Transactions from the last three years migrate in the background and older ones migrate when opened. Historical GL impact stays unchanged. Select a tax engine, or Tax-Exempt, on every migrated subsidiary registration. Track progress at Setup > Taxes > SuiteTax Migration. Test editing migrated transactions in sandbox first.

## Rules
- Nexus on a sales transaction is determined from the subsidiary and ship-from and ship-to addresses and the registrations valid on the transaction date. If no single nexus can be found, or more than one, an error is returned. See `references/common-mistakes.md` for the lookup order and messages.
- One nexus per transaction. Multiple shipping routes that reach different nexuses need separate transactions.
- Valid Until cannot be before the last transaction on that registration, and Effective From cannot be after the first. Find the date with a Transaction saved search by subsidiary and nexus.
- With "Allow Free-Form States in Addresses" on, enter the two-letter state or province code. A full name can break nexus determination.
- A nexus marked Tax-Exempt has no engine, so no tax calculation runs on it.
- Default tax codes are set per nexus on the entity's Tax Registrations subtab and must match the transaction nexus.
- Tax reporting basis in SuiteTax is accruals, using a tax point date. Cash basis tax reporting is listed as not yet supported by the SuiteTax Engine. Tax Periods are not supported: the Tax Point Date field is used.
- REST web services do not support legacy tax features. Taxes through REST need SuiteTax.
- Never put real registration numbers or tax ids in shared files. Use placeholders.

## Output
1. A decision note (legacy or SuiteTax) with the limitations that matter, or a migration plan.
2. A setup checklist for the user's nexuses: engine, registration, tax type, entity and item settings, who owns each.
3. For a failing transaction: the message, the cause, the record to open and the field to fix.
4. A sandbox test table of transaction, expected nexus, expected code, observed values.
5. A "confirm with your tax adviser" line and a line for anything not verified.

## Example
Request: "The UK invoice errors with 'The tax registrations setup for the subsidiary associated with the transaction is incomplete'."

Answer shape: open the subsidiary, Tax Registrations subtab. One nexus has neither a tax engine nor Tax-Exempt checked, typically after migration or a new nexus. Select the engine, or tick Tax-Exempt only if the tax adviser says that nexus needs no tax calculation. Save, retry the invoice in sandbox, then confirm Tax Details shows the right nexus and code. State that nothing was changed in production, and that nexus and exemption decisions are the adviser's.
