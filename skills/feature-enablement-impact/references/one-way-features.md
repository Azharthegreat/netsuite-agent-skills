# Features that cannot be turned off, or only with conditions

Source tags: **Docs** = stated on an Oracle Help Center page listed in `sources.md`.
**Search** = seen in an Oracle search excerpt, page not opened in full. **Verify** = confirm in
your account. This is not a complete list. Oracle does not publish one page for all features.
For any feature not here, read that feature's own enabling page.

| Feature (Enable Features) | Can it be turned off | Condition or note | Source |
|---|---|---|---|
| NetSuite OneWorld | No | Upgrading an existing account to OneWorld is a one-time change that cannot be reversed. It is an account upgrade, not a check box that Oracle's pages show on Enable Features. | Docs |
| Subsidiary-specific features in general | Not once enabled for at least one subsidiary | Cannot be disabled on Enable Features | Docs |
| Intercompany Framework | No | Enabled for all subsidiaries once on | Docs |
| Automated Intercompany Management | No | Even if no intercompany entities or transactions exist; needs OneWorld | Docs |
| Multi-Subsidiary Customer | Yes, with conditions | Reverse or delete transactions for secondary subsidiaries and remove secondary subsidiaries from customers first. Cannot be enabled while an incompatible feature (for example EU One Stop Shop) is on | Docs |
| Multiple Currencies | Only if nothing depends on it | Clear Multi-Currency Customers and Vendors first if separate boxes exist; Oracle says it cannot be disabled once transactions and records that rely on it exist | Docs, Search |
| Currency Exchange Rate Types | No | Needs Multiple Currencies first; Oracle also states OneWorld only | Docs, Search |
| Foreign Currency Management (Multi-Book) | No | Required by Multi-Book foreign currency use | Docs |
| Accounting Periods | Conditionally | Without OneWorld it cannot be disabled while any accounting period exists; delete all periods first. OneWorld rule not stated: Verify | Docs |
| Advanced Taxes (non-OneWorld) | No | Already on in OneWorld accounts | Search |
| SuiteTax | No | Described as non-reversible | Search |
| Advanced Revenue Management (Essentials) | No | Revenue Allocation depends on it | Search |
| Period End Journal Entries | Not once enabled for a subsidiary | Cannot be disabled on Enable Features | Search |
| Multi-Location Inventory | Only through Customer Support after items are distributed | Also creates system Transfer Orders and Inventory In Transit accounts. Needs Locations, Inventory, Advanced Shipping, Advanced Receiving | Docs |
| Serialized Inventory | No once serialized items exist | | Docs |
| Lot Tracking | No once lot items exist | | Docs |
| Consigned Inventory Management | Yes, unless open transactions with vendor consigned items exist | | Search |
| Bins (Use Bins on items or locations) | Item or location level can be turned off; Oracle advises against disabling the Bin Management feature itself while stock is in bins | | Search |
| Dynamic Allocation, Statistical Accounts | Locked once used | Verify wording on the feature page | Search |

## Features SDF cannot enable or disable
Features that require a Terms of Service agreement cannot be controlled from an SDF
`AccountConfiguration/features.xml`. Oracle lists, among others: MARKETING, MAILMERGE,
DIRECTDEPOSIT, WEBSERVICESEXTERNAL, SUITESIGNON, OPENIDSSO, SAMLSSO, TBA, ITEMOPTIONS,
CUSTOMRECORDS, ADVANCEDPRINTING, AUTOLOCATIONASSIGNMENT, WORKFLOW, CREATESUITEBUNDLES,
SUITEAPPDEVELOPMENTFRAMEWORK, INSTALLSUITEBUNDLES, SERVERSIDESCRIPTING, WEBAPPLICATIONS,
CUSTOMGLLINES, CUSTOMTRANSACTIONS, CUSTOMSEGMENTS, CUSTOMCODE, FXRATEUPDATES, PAYROLL. Check the
live page for the full list.

## SDF dependency errors
- "Enable the X feature before enabling the Y feature": X is off in the target account or off in
  the project's `features.xml`. Enable X in the account, or set it enabled in
  `AccountConfiguration/features.xml`.
- The opposite message ("Disable the dependent feature before disabling the feature") exists for
  the disabling order.
- Related errors: the feature must be enabled to deploy the project; the feature is not available
  on this account.

## Reading a new feature's page
Search the feature's Oracle page for: "can't be disabled", "cannot disable", "after you enable",
"you must first enable", "incompatible", "required". Quote what you find into the checklist. If the
page is silent, write "verify in your account" and test in a sandbox.
