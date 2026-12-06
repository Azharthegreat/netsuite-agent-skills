# Common SuiteTax mistakes and errors

## Setup mistakes
1. Enabling in production without a sandbox rehearsal. It cannot be undone.
2. No tax engine or Tax-Exempt on a subsidiary registration. Taxable transactions stay blocked or error.
3. A nexus on the subsidiary missing for a country the transaction ships to or from.
4. Registration number only on the customer record. The transaction must carry it for the customer to count as tax registered.
5. Overlapping Effective From and Valid Until dates for the same nexus on one subsidiary.
6. Expecting item tax fields and legacy tax codes to still drive calculation.
7. Free-form state text in addresses with "Allow Free-Form States in Addresses" on.
8. Leaving old tax and localization bundles installed, or not asking integration vendors about compatibility.
9. Forgetting the permissions: Tax Details Tab (override), Subsidiary - Tax Engine Selection, Transaction Tax Details (SuiteQL and ODBC access).
10. Using Tax Details Override as the normal way to get a number. It turns off preview and the engine.

## Nexus lookup order (Oracle)
Sales, subsidiary country: subsidiary shipping address registration (country and state, then country only), then subsidiary main address, then the single valid registration on the transaction date. If none or several, an error is returned.
Ship from: line location, header location, subsidiary shipping address, subsidiary main address.
Ship to: line ship-to (Multiple Shipping Routes), transaction shipping address, transaction billing address, customer default billing address, subsidiary main address.
Purchases: subsidiary main address then the single valid registration. Ship to starts at the transaction shipping address (drop ship only), then line and header location, then subsidiary addresses. Ship from starts at the vendor default shipping address.

## Errors (Oracle's troubleshooting guide)
| Message (start) | Cause | Fix |
|---|---|---|
| Nexus is not what you expected | Addresses or locations on the transaction | Compare with the lookup logic above |
| Tax codes from the wrong country | Tax code list is limited to the transaction nexus country | Check nexus on Tax Details |
| Customer default tax code not used | Default is per nexus and must match the transaction nexus | Fill the entity's registration for that nexus |
| The tax registration ... can't be saved because there are existing transactions later than the Valid Until date | Transactions after the date | Saved search on Transaction by subsidiary, nexus and date, set Valid Until after the last one |
| There are existing transactions before the date you entered | Effective From is too late | Set it before the first transaction |
| The tax registrations setup for the subsidiary associated with the transaction is incomplete | A registration has neither a tax engine nor Tax-Exempt | Fix the subsidiary's Tax Registrations subtab |
| Unable to save the transaction due to an error being reported by the tax calculation engine ... not able to estimate the correct Nexus | Ship from, ship to and subsidiary countries match no registration | Add a matching nexus with an engine, or mark it Tax-Exempt on the advice of the tax adviser |
| NetSuite doesn't support multiple nexuses within one transaction | A new line resolves to a different nexus than the first line | Align addresses or create a separate transaction |

## Migration notes
- Taxable transactions are locked until the engine is set and the setup is confirmed complete.
- Migration assigns the subsidiary and entity tax registrations and generates tax details for legacy transactions. Journal nexus is set from tax codes: none gives empty, one country gives that country, several countries keep the legacy value.
- The Tax Basis field is new and stays empty on migrated transactions unless edited.
- The engine is not called when viewing migrated transactions or on approval.
- After migration the general tax report may be missing from the menu. Oracle's FAQ gives the fix at Customization > Centers and Tabs > Center Categories.
