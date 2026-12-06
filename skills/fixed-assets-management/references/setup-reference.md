# FAM setup reference (SuiteApp-specific)

## Account fields
| Field | Account types accepted |
|---|---|
| Asset Account | Fixed Asset |
| Depreciation Account | Fixed Asset |
| Depreciation Charge Account | Deferred Expense, Expense, Other Expense |
| Write Off Account | Fixed Asset, Deferred Expense, Expense, Other Expense |
| Write Down Account | Fixed Asset, Deferred Expense, Expense, Other Expense |
| Disposal Cost Account | Expense, Income, Other Expense, Other Income |

The SuiteApp comes with predefined accounts, or you can set up your own. These fields appear on Assets, Asset Types and Asset Proposals. Oracle's page does not say how Asset Account and Depreciation Account map to "cost" and "accumulated depreciation" in your chart: confirm with your accountant.

## Preconfigured depreciation methods
150DB, 200DB, 250DB, 25% Reducing Balance, 4-4-5 Calendar Depreciation, Asset Usage, Capital Allowance Year 1, Capital Allowance Year N, Fixed Declining, Straight Line, Straight Line Remaining, Sum of Years/Straight Line, Sum of Years Digits, Zero Depreciation. The list with description and formula is at Fixed Assets > Setup > Depreciation Methods. Standard methods named in Oracle's overview: Straight Line, Fixed Declining, Sum of Years Digits, Asset Usage. You can create user-defined methods and link methods.

Alternate (tax) methods: kept separate from book depreciation. Book depreciation links to journal postings. Oracle's Alternate Methods topic covers tax methods: read it before relying on any tax figure, and confirm rules with a tax adviser.

## Asset record fields (Fixed Assets > Lists > Assets > New)
Name, Asset Description, Asset Serial Number, Alternate Asset Number, Parent Asset (child assets depreciate with the parent), Project, Asset Type, Asset Original Cost, Asset Current Cost, Residual Value Percentage and Residual Value (a value overrides the percentage), Accounting Method, Asset Lifetime (months only), Depreciation Period, Asset Lifetime Usage, Current Net Book Value, Cumulative Depreciation, Asset Status (New, Disposed), Customer Location. Subtabs: General, Accounts, Lease, Insurance, Maintenance, Asset Sale/Disposal, then after save Depreciation History, Asset Usage, Sub-Assets. Setting a depreciation start date creates an Acquisition History Record. Lifetime and end date recalculate each other, except when the end date is changed by CSV or script.

## System Setup, Asset Management subtab
| Preference | Effect |
|---|---|
| Restrict Ability to Reject Proposals | Reject Proposals button only for Administrator |
| Propose Approved Transactions Only | Only approved transactions are proposed. Off: all new transactions posted to fixed asset accounts, any status |
| Use Lease Term as Asset Life | For lease-generated assets |
| Summarize Journals By | Parent, Sub-Category or Asset Type. Changing it deletes forecasts |
| Allow Future-dated Depreciation | Depreciate beyond the current period |
| Use Accounting Period Dates for Depreciation | Use period dates when not on calendar months |
| Post on Location, Class, Department Change | Changing the field transfers the whole asset (dispose under old, post under new) |
| Write-down using Depreciation Account | Else write-downs post to the asset account |
| Asset Disposal Invoice Form (internal id) | Preferred form for sale invoices. A custom invoice form cannot be chosen per disposal |

Changing the subsidiary always transfers the asset and posts. No journal is created for a class, department or location transfer if the original value was null.

## Permissions and roles
Install the SuiteApp, make the Fixed Assets tab available to custom roles, and set the FAM permission levels. If a role sees a permission violation on the Asset Proposal page and has the right permissions, ask an administrator to open the page once first, which initialises its settings.
