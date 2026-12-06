---
name: netsuite-csv-import-mapper
description: Plan a NetSuite CSV import before anyone clicks Import. Picks the import type (Add, Update, Add or Update), key and external id strategy, sublist line layout, date, number and multi-select formats, the Run Server SuiteScript and Trigger Workflows setting, and a sandbox test on a few rows, then checks the CSV with csv_preflight.py. Use when a user says "import customers", "CSV import keeps failing", "update items from a spreadsheet", "how do I import sales order lines" or asks for an import map.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite CSV import mapper

CSV imports fail late and expensively: a 20,000 row file runs for an hour, then half of it errors on a
date format, or a duplicate external id, or a line that updated the wrong order line. Or it succeeds and
a user event script that should have run did not. This skill makes you decide the key, the layout and the
script setting first, checks the file offline, and proves the map on a handful of rows in sandbox.

## When to use
- Planning any CSV import: customers, items, transactions with lines, custom records.
- A saved import keeps erroring and the user cannot say why.
- An update import changed more than expected, or created duplicates.

Not for: bulk edits you can do with mass update, or imports through SuiteTalk or scripts.

## Workflow
1. Gather facts. Ask for: record type, whether rows are new, existing or both, the source file or a
   sample of 5 rows, account type (OneWorld or not), and whether server scripts or workflows must run on
   the imported records. Stop and ask if the record type or the intent (add vs update) is unclear.
2. Choose the import type (Import Options step, "Data Handling"): Add, Update, or Add or Update. Use
   Update when every row must already exist, so a typo cannot create a new record. Use Add or Update only
   when the key is reliable. Details in `references/csv-rules.md`.
3. Choose the key. Oracle's FAQ says to match on Internal ID first, then External ID, and to use a name
   only as a last resort. For new data the external id is the only unique identifier, because the internal
   id is created by the import. The external id must be on every row.
4. Lay out the file.
   - One record per row: one external id per row, no repeats.
   - Records with lines (transactions, and other records with sublists): one row per line. Repeat the
     external id (or transaction number) on every row of the record, keep that record's rows together,
     and put body fields on the first row. Later rows can leave body cells empty.
   - Updating existing lines: map `Line/Order Line` as the key. Leave it blank to add a new line. Do not
     key on Item when an item can appear twice.
5. Fix the formats (see `references/csv-rules.md`): dates in the importing user's date format, numbers
   with a period decimal unless you set the decimal delimiter, booleans as TRUE/FALSE or YES/NO or T/F or
   Y/N, multi-select values separated by the pipe with a space on each side, hierarchy with a colon, long
   numbers such as UPC stored as text so Excel does not turn them into scientific notation.
6. Decide "Run Server SuiteScript and Trigger Workflows". Oracle's help: enabling it runs server scripts
   and workflows during the import but slows the save, and disabling it can cause data corruption because
   validation and calculations those scripts perform are skipped. Typical split: on for live data that
   other logic depends on, off for a historical load that scripts must not touch. Ask the user. Never
   decide this alone. The role needs both Import CSV File and Control SuiteScript and Workflow Trigger
   per CSV Import to change it.
7. Write the mapping file for the preflight check (copy `templates/mapping.example.json`) and run
   `python scripts/csv_preflight.py data.csv mapping.json`. Fix every error. Read every warning.
8. Plan the sandbox test. Take 3 to 5 representative rows including one multi-line record and one edge
   case. Import them in a sandbox with the same advanced options. Compare the created records field by
   field with the source. Oracle's pages used here do not describe a dry-run mode, so this sandbox run is
   the dry run. Do not import to production until the user has seen the sandbox result.
9. Save the import map. On the last step use Save & Run, give a clear name, and add a Script ID if the
   import will be started by a script (the ID is prefixed with CUSTIMPORT). Note the advanced options
   chosen, because they are saved with the map.
10. Production run needs an explicit yes from the user: file name, row and record counts, import type,
    script setting, and the sandbox result. Split files over 25,000 records or 50 MB.

## Rules
- Limits from Oracle: 25,000 records or 50 MB per import job. Do not submit transactions with more than
  5,000 lines (10,000 for journal entries). Each company has one CSV import queue, so a big job delays
  others.
- Body field values are read from the first row of each record only. A different value on a later row is
  ignored without an error. The preflight reports it as a warning.
- Empty sublist cells must come at the end of a record's data, and each record's rows must be consecutive.
- For non-keyed sublists, partial updates are not supported and you should not update body fields and
  sublist fields in the same job. Complete deletion of sublist data is not supported.
- Update files must carry every needed value. Dependent fields are filled in automatically, so a thin
  file can reset fields to defaults.
- `Overwrite Missing Fields` (off by default) makes mapped empty cells blank out existing values. Turn it
  on only when blanking is the intent.
- `Overwrite Sublists` replaces existing sublist data. Oracle advises against it in general because values
  such as Rate are set at creation.
- Duplicate column headers: only the second column is imported.
- OneWorld: subsidiary is required for customers, vendors, employees, contacts, accounts and some other
  records, written as `Parent : Child` with a space around the colon.
- The preflight cannot see NetSuite data. It does not check that customers or items exist, that required
  fields for the record are mapped, or that scripts will accept the data.

## Output
- A one-page import plan (see `references/import-plan-template.md`): record type, import type, key,
  layout, formats, script setting with the reason, advanced options, sandbox test rows, rollback note.
- The mapping JSON and the preflight result (errors, warnings, counts).
- A go or no-go for sandbox, then a separate go or no-go for production.

## Example
Request: "Import 4,000 sales orders with multiple items each from our old system."

Plan: Add. External ID = old order number, repeated on every line row, rows grouped. Body fields
(customer, date, subsidiary) on the first row. Order Date as `MM/DD/YYYY` if that is the importer's
preference. Item column holds item ids. Server scripts: ask whether the account's order validation user
event must run (default answer: yes for live data, no for a historical load that must not trigger
fulfilment workflows). Run the preflight, fix two non-consecutive orders and one Excel scientific-notation
UPC, sandbox-import 5 orders including one with 40 lines, diff the results, then ask for the production yes.

## Files
- `scripts/csv_preflight.py`, `templates/mapping.example.json`, tests in `tests/`, samples in `fixtures/`.
- `references/csv-rules.md`, `references/import-plan-template.md`, `references/sources.md`.
