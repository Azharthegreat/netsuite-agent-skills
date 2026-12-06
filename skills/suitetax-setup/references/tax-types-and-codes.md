# Tax types and tax codes in SuiteTax

- A tax type is tied to a nexus and controls where the calculated tax lands on the balance sheet. It does not affect the calculation. Per nexus, set a Payables Account (sales) and a Receivables Account (purchases).
- Tax types use tax control accounts by default. The restriction can be removed to use another account in the chart.
- A tax code must reference a tax type. After the code is saved, its tax type cannot change.
- The engine assigned to a nexus needs corresponding tax codes carrying rates and applicability. Those are mapped to NetSuite tax codes and tax types.
- Tax types: Setup > Tax > Tax Types > New (only countries with a nexus are listed). Tax codes: Setup > Tax > Tax Codes > New.

## Special properties (one per tax type, cannot be changed after save)
| Property | Use |
|---|---|
| Does Not Add To Transaction Total | Withholding tax. Sales and purchases |
| Post To Item Cost | Non-deductible input tax. Purchases only |
| Tax Included In Net Amount | Tax included in the item price (for example Brazilian ICMS). Sales and purchases |
| Reverse Charge | Shifts VAT reporting to the buyer. Purchases only |
| Non-claimable reverse charge | Select both Reverse Charge and Post To Item Cost, only when the tax type is first created |

## From migration
- Legacy tax codes become inactive but stay on history. They cannot be picked on new transactions. Rate, effective dates, accounts, county, city, state, zip, EC code, reverse charge code, export, exempt and OSS fields are removed from the tax code form.
- If the legacy tax code and tax type had the same sales and purchase accounts, the tax type keeps them, and posting sources the account from the tax type. If they differed, SuiteTax creates a new tax type carrying the code's accounts and assigns it to the migrated code, so GL impact is unchanged.
- Subsidiary restrictions on sales tax payable accounts can conflict with some tax types. The legacy CA tax group becomes inaccessible once SuiteTax is on, so set matching subsidiaries on related codes.

## Entity records
Default Tax Reg. (`defaulttaxreg`) plus a Tax Registrations subtab with Country, Nexus, Address, Tax Reg. Number. Values from the legacy Tax Reg. Number (customer) or Tax ID (vendor) move to Default Tax Reg. and the new subtab on migration.
