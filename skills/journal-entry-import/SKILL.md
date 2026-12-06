---
name: journal-entry-import
description: Prepares, checks and troubleshoots journal entry CSV imports in NetSuite. Covers one row per line grouped by External ID or Entry No., balancing, subsidiary, currency and posting period columns, reversal dates, approval routing, intercompany and statistical journals, the 10,000 line limit, and the common import errors. Includes an offline script that finds unbalanced journals, missing accounts and mixed currencies before upload. Use when a journal import fails or reports a rounding error, a journal will not balance, a file mixes currencies, or someone asks how to load opening balances or month-end accruals by CSV.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Journal Entry Import

A journal import fails in dull ways. A totals row at the bottom of the spreadsheet reads as a line with no account. A debit of 0.00 sits beside a credit and the import answers "Rounding Error". One External ID is shared by two journals because the sheet was sorted. Two currencies land in one journal. This skill builds the file the way NetSuite reads it, checks it offline, and reads the error when the import still fails.

This is a configuration and process guide. It is not accounting advice. Your accountant decides what to post and when.

## When to use
- A journal entry CSV import is rejected or half-created.
- Opening balances, accruals, allocations or reclasses must be loaded from a spreadsheet.
- A file holds many journals and you need to know how rows are grouped.
- A journal must reverse on a date, go through approval, or be intercompany or book specific.
- You want to check a file for balance, accounts and currency before anything touches NetSuite.

## Workflow
1. **Pick the import path.** One journal: Transactions > Financial > Make Journal Entries > Import (the Single Journal Entry Import Assistant). Many journals, updates, or custom forms: Setup > Import/Export > Import CSV Records, Import Type Transactions, Record Type Journal Entry. The single assistant does not support updates. In OneWorld, journal entries and intercompany journal entries go in separate files and separate jobs.
2. **Check permissions.** Single import needs Make Journal Entry and Posting Period on Transactions. The full assistant also needs Import CSV File. Setting Approved to true needs the Journal Approval permission. In OneWorld the importer's subsidiary access limits which journals can load. Permission wording is from a search summary of Oracle's page: verify in your account.
3. **Lay out the file.** One row per journal line. Header-level values (External ID, Subsidiary, Currency, Date, Posting Period, Memo and so on) repeat on every row of that journal. Line-level values (Account, Debit, Credit, line Memo, Name, Department, Class, Location) change per row. Use the sublist names `Journal Entry - Line` and `Intercompany Journal Entry - Line` in headings so automatic mapping works. See `templates/journal-import-template.csv`.
4. **Choose the identifier.** Each journal is identified by Entry No., External ID, or (updates only) Internal ID, and the identifier belongs on every row. For new records, map the External ID column to Entry No. or External ID as Oracle describes. A file with no identifier is imported as one journal. Pick External IDs that cannot repeat between runs (see `external-id-strategy`).
5. **Fill the money columns.** At least 2 lines per journal and debits equal credits. Debit and Credit allow up to 10 digits before the point and 2 after. Leave the unused side empty. Do not type 0.00 beside an amount. No totals row.
6. **Fill the dimension columns.** Account must match the name in Lists > Accounting > Accounts, exactly. With the Use Account Numbers preference on, use `11000 Accounts Payable` or `11000`. A name alone fails. Journal import accepts the short name for Account, Class, Department, Location and Subsidiary. Location is required when Multi-Location Inventory is on. Currency must match a name in Lists > Accounting > Currencies and is only available with Multiple Currencies.
7. **Run the checker.** `python scripts/je_balance_check.py journals.csv --id-col "External ID" --account-col Account --debit-col Debit --credit-col Credit --currency-col Currency`. Add `--accounts accounts.txt` (one account name per line, exported from the account list) to catch typos. Fix every ERROR. Read every WARNING. Exit code 1 means the file is not ready.
8. **Stop and ask.** An import creates and posts transactions. Tell the user the journal count, the total debits, the periods hit and the subsidiaries, and wait for a yes. Sandbox before production.
9. **Import a small slice first.** Load two or three journals, open one, read its GL Impact (see `gl-impact-troubleshooting`), then load the rest.
10. **Read failures.** On the status page use CSV Response to download results.csv, which holds your rows plus the error text. Match the message to `references/import-errors.md`.

## Rules
- A journal needs at least 2 lines. An intercompany journal needs at least 4: one debit and one credit each for the originating and receiving subsidiary.
- Import supports journals up to 10,000 lines. Over 1,000 lines the import and the UI slow down and the journal may not be editable in the UI. Split big loads.
- A file is limited to 25,000 records in the CSV Import FAQ search summary. Verify in your account.
- Posting Period: a closed period returns an error. A locked period needs a role with Override Period Restrictions. Oracle's field table does not say what a blank Posting Period does on import. Test a blank in sandbox, and check the preference "Allow Transaction Date Outside of Posting Period" before relying on a date and period mismatch.
- Exchange Rate defaults to 1.00 when the cell is blank, and Currency defaults to the base currency (root parent subsidiary base currency in OneWorld). A blank can silently post in the wrong currency.
- One journal, one currency. The checker flags mixed currencies. NetSuite also rejects an entity whose currencies do not include the journal currency ("Invalid entity reference key ... for currency").
- Intercompany: Subsidiary is the originating subsidiary, To Subsidiary is the receiving one, and the line subsidiary column must be named differently (for example Line Subsidiary), otherwise it maps to the header Subsidiary.
- Reversal Date is a header field. In the UI, Defer Entry makes the reversal a memorized transaction created on the reversal date, and Reversal Date is then required. Cleared, the reversal is created at once with the reversal date as its transaction date. A reversal is the exact opposite of the original at the original's exchange rate and cannot be edited directly. Whether import behaves identically for Defer Entry is not documented on the import pages: test in sandbox.
- Approval: with Require Approvals on Journal Entries on, a journal does not post until a user with Journal Approval (Edit or Full) approves it, and a reversal is approved with its original. With Approval Routing on (a SuiteFlow or SuiteApprovals workflow), the workflow decides and the Approved box is hidden. Journals are not posted until approved. If the import must start your workflow, check the advanced option "Run Server SuiteScript and Trigger Workflows" on the import options page.
- Updates: the Journal Entry - Line sublist is not keyed (Oracle's Updates page), so lines cannot be updated one by one. Data handling Update appends lines to the existing journal. To change lines, export them, edit, and import with Overwrite Sublists checked. A newer community announcement says journal line sublists become keyed from 2026.1. Verify in your account before relying on either behaviour.
- Updating a journal that is applied to an invoice or bill payment removes the payment link.
- Multi-Book: Accounting Book and Is Book Specific fields create book specific journals. Use them only with Multi-Book Accounting.
- Statistical journals have their own import (Transactions > Financial > Make Statistical Journal Entries > Import). The template uses Unit Of Measure Type, Units Of Measure, Account (a statistical account), Amount, Line Units. The checker script does not cover them.
- Never put real client account numbers or names in a shared file. Use placeholders such as JE-EXAMPLE-001.

## Output
1. The cleaned CSV layout or the fixes to the user's file, with the header names to map.
2. The checker report: journals read, unbalanced list, missing or unknown accounts, currency problems.
3. The import path, data handling option, permissions and the preferences involved (approval, account numbers, posting period).
4. A test plan: a two journal slice, then the full load, with the GL Impact check after each.
5. A line for anything not verified.

## Example
Request: "The accruals import fails with 'Please enter the value(s) for Account' and one journal is out by 0.01."

Answer shape: the last row of the sheet is a totals row (no account), delete it. For the penny, run `je_balance_check.py` and read the UNBALANCED line: the sheet held 3 decimal places on one debit that Excel showed rounded. Round to 2 decimals in the source, leave the unused side of each line empty, rerun the checker until it exits 0, then import two journals in sandbox and open their GL Impact before loading the rest. State that nothing was posted and that the approval preference is unchecked.
