# Journal entry import fields

From Oracle's header and line-level field tables. "Not stated" means the table gives no rule.

## Header (once per journal, repeated on every row)

| Column | Notes |
|---|---|
| External ID | Unique journal identifier in an external system |
| Entry No. | Up to 45 characters. For new records, map the external ID field here. A used value is blank on the new journal in Single Journal Entry Import |
| Internal ID | Updates only. A transaction saved search gives the values |
| Subsidiary | Required in OneWorld. For intercompany it is the originating subsidiary |
| To Subsidiary | Required for intercompany. The receiving subsidiary |
| Currency | Only with Multiple Currencies. Must match Lists > Accounting > Currencies. Blank takes the base currency (OneWorld: root parent subsidiary base currency) |
| Exchange Rate | Only with Multiple Currencies. Blank gives 1.00 |
| Date | Required for new records in the CSV Import Assistant. Single Journal Entry Import supplies a default |
| Posting Period | A closed period returns an error |
| Reversal Date | No notes in the table. See the UI behaviour in SKILL.md |
| Defer Entry | No notes in the table |
| Approved | Needs the Journal Approval permission to set true |
| Memo | Up to 999 characters |
| Department, Class | Header level unless "Always Allow Per-line Classifications on Journals" is on, then line level |
| Accounting Book, Is Book Specific | Multi-Book Accounting only. True creates a book specific journal (primary book if no Accounting Book). False creates a regular journal. Unset with an Accounting Book creates a book specific one |
| Accounting Book Detail | Sublist, only with Multi-Book and more than one active book |

## Line (one per row)

| Column | Notes |
|---|---|
| Account | Required. Exact name. With Use Account Numbers on: `11000 Accounts Payable` or `11000` |
| Debit, Credit | Up to 10 digits before the point and 2 after |
| Memo | Up to 4,000 characters |
| Name | Entity. With auto-generated numbering: `A2255 ABC Company` or `A2255`. Prefer picking from the list to avoid a duplicate name picking the wrong entity type |
| Subsidiary | Intercompany only. Must equal Subsidiary or To Subsidiary. Name the column differently, for example Line Subsidiary |
| Location | Required if Multi-Location Inventory is on |
| Tax Code, Tax Account, Gross Amt, VAT Amt | Only with Advanced Taxes (required for OneWorld). Set tax codes up before import |
| Schedule, Start Date, End Date, Residual | Only with Revenue Recognition |

## Statistical journal template columns
Date, Unit Of Measure Type, Units Of Measure, Account (a statistical account), Amount (10 digits before and 2 after, field size 13), Line Units, Memo (4,000), Entity, Department, Class, Location. Needs Make Journal Entry, Posting Period on Transactions and Import CSV File. Up to 10,000 lines, over 1,000 slows.
