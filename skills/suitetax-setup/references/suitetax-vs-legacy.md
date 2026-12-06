# SuiteTax versus legacy tax

From Oracle's "Differences between SuiteTax and Legacy Tax" and "Known Limitations of SuiteTax". SuiteTax is account-level and non-reversible.

| Area | SuiteTax | Legacy tax |
|---|---|---|
| Tax registrations on a subsidiary | Multiple | Single |
| Tax registrations on customer or vendor | Multiple | Single |
| Nexus effective dates | Yes | No |
| Nexus-level tax exemption | Yes | No |
| Tax rate change history | Yes | No |
| Nexus determination | Ship to, location, billing, or subsidiary addresses | Ship to address only |
| Nexus and tax detail overrides | Yes | No |
| Reporting basis | Accruals only, using tax point date and accounting periods | Cash or accruals at nexus level, transaction date, tax periods |
| Rate updates | Monthly for 180 countries | US only, each state manually |
| Tax code content | Placeholder for the engine's response | Rate, accounts and jurisdiction |
| Provisioning | Codes, groups, rates and agencies for 180 countries (not Brazil, Colombia, India rates) | 40 countries at setup |
| Item tax fields | Removed from item records | Tax Schedule, Taxable, Tax Code |
| Site Builder | Only if sites are inactive or scope is Information and Catalog or Information Only | Supported |
| SuiteCommerce, SCA | Supported for US and Canada from 2019.1. Not compatible with VAT countries | Supported |
| Withholding tax | Special tax type Does Not Add To Transaction Total (not on payments) | Yes |

## Incompatibilities (Oracle's limitations page)
- Products: NetSuite CRM, CRM+ and JCurve (Oracle: no plans to support them).
- Features: Advanced Promotions (migrate to SuitePromotions), Store Pickup, Site Builder web sites unless limited.
- Preference: Cash Basis with the International Tax Reports bundle.
- Transaction types: Advanced Intercompany Journal Entry has no tax fields. Finance Charge: tax is not automatically calculated, add the code manually.
- Not yet supported by the SuiteTax Engine: cash basis tax reporting, tax periods (use Tax Point Date), withholding tax on payments, partially deductible VAT is covered only through documented workarounds.
- Many localization bundles and tax reporting bundles must be removed (International Tax Reports, Tax Audit Files, Withholding Tax and others, with bundle ids on Oracle's page). Read that page for your country.

## Legacy setup, for context
- Tax codes: Setup > Accounting > Taxes > Tax Codes. Tax groups combine codes. Default tax code fallback: Setup > Accounting > Taxes > Set Up Taxes.
- Tax schedules (Advanced Taxes): Setup > Accounting > Tax Schedules > New. A schedule assigns the right tax code to an item per nexus. The item Tax Schedule field sits on the Accounting subtab.
- Without Advanced Taxes: a default tax code on the item, or the Taxable box for US editions.
