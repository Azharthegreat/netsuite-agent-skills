# CSV import rules used by this skill

Every rule below is from Oracle's NetSuite Help Center unless marked "verify".
URLs are in sources.md.

## Import types (Import Options step, Data Handling)
- Add: creates new records.
- Update: changes existing records. Oracle's FAQ describes Update and Add or Update as the options used
  to update existing records.
- Add or Update: creates records that do not match and updates those that do.
- Match keys, in order of preference: Internal ID, External ID, then a name as a last resort. Names are
  error-prone (spacing, hierarchy such as `ABC Medical : A1 Bandages`).

## Identifiers
- New data: the internal id does not exist yet, so external id is the only unique identifier and it
  must appear in every row.
- Updates can use the internal id.
- Transaction numbers (Order #, Invoice #) are not unique. Do not rely on them alone.
- Without a unique identifier the Import Assistant stops with: "You must map one of the following
  NetSuite fields to a column in your CSV file, to be a unique identifier: External ID, Internal ID, or
  a transaction number field."
- "Record already exists" appears when an external id was used before.

## Transactions with lines
- One row per line. Repeat the transaction identifier on each row of the same transaction.
- Header data can be in one file and line data in another (multiple files option).
- Body values are read from the first row only.
- Line key: `Line/Order Line` takes precedence over `Item`. Map `Line/Order Line` even if its cells are
  blank, to avoid errors from duplicate items.
- Rows whose key matches an existing line update it. Rows that do not match are added. Blank
  `Line/Order Line` adds a line.
- Ambiguity error: the same item on two existing lines when keyed on Item, or two CSV rows matching one
  existing line.
- Removing lines: export, delete the line from the CSV, re-import with Overwrite Sublists true.
- The "One File to Upload" option cannot import transactions that use the tax details override option
  with group items or subscriptions. Use Multiple Files to Upload.
- Line limits: 5,000 per transaction, 10,000 for journal entries.

## File limits
- 25,000 records or 50 MB per import job (all files combined in a multiple-file import).
- Blank lines at the end are ignored. Data in columns with no header is not imported.
- First row = column headers. Duplicate headers: the first is ignored, the second is imported.

## Value formats
- Checkbox true: TRUE, YES, T, Y. False: FALSE, NO, F, N. Case-insensitive, English only.
- Radio buttons: use only TRUE or FALSE.
- Multi-select separator: pipe `|` by default, with a space between each value and delimiter.
  Another single character can be set per job (Advanced Options) or account-wide (CSV Import Preferences).
- Hierarchy separator: colon `:` with a space on each side.
- Decimal mark: period by default. A comma needs the CSV Decimal Delimiter option. If the decimal mark
  equals the column separator, quote the number.
- Column separator default: comma. Others: colon, semicolon, pipe, space, tab. Set under Home > Set
  Preferences > Formatting (CSV Column Delimiter) and keep the file consistent.
- Excel scientific notation: long numbers such as UPC codes are saved in scientific notation and import
  rounded. Format those columns as Text. Leading zeros are lost unless the cell is text.
- Dates: Oracle's Event import page says values must match the importing user's Date Format and Time
  Format preferences (Home > Set Preferences, Formatting). Oracle's general pages used here do not
  restate this for every record type, so verify with one sandbox row. ISO 8601 timestamps are reported
  by community users as rejected (anecdotal).
- Country: use country names, not codes. State and province: use the short names set up for your site.
- OneWorld subsidiary: `Parent : Child` format. Required for customers, vendors, employees, contacts,
  accounts, jobs, leads, partners and prospects.

## Advanced options (per job, override account defaults)
Log System Notes For Custom Fields; Overwrite Missing Fields; Validate Mandatory Custom Fields;
Overwrite Sublists; Ignore Read Only Fields; Prevent Duplicate Records; Custom Multi-Select Value
Delimiter; CSV Decimal Delimiter; Custom Form; Server Scripting and Workflow Execution; Use
Multi-Threading; Queue Number.
- Log System Notes For Custom Fields: off by default. Off is faster and suits add imports, but custom
  field changes are then not recorded in system notes.

## Server scripts and workflows
- The option "Run Server SuiteScript and Trigger Workflows" controls whether server scripts and
  workflows run during the import. The account preference supplies the default, the job can override it
  and the saved import keeps the choice.
- Oracle's warning: disabling can cause data corruption because validation and calculations in those
  scripts are skipped. Enabling slows the save.
- Changing it per import needs the Import CSV File permission and Control SuiteScript and Workflow
  Trigger per CSV Import. An admin can restrict which roles may change it.

## Saving the map
- Import Map Name is required. Script ID is optional (letters, numbers, underscores, prefixed with
  CUSTIMPORT, must be unique).
- Buttons: Save, Run (does not save), Save & Run, Save As, Save As & Run.
- Check progress under Import Job Status. Errors after processing are emailed to the importer.

## Not verified here
- A built-in dry run or validate-only mode. None is described in the pages used. Use a sandbox.
- Which script types run during an import. Oracle's page on the setting says "server SuiteScript".
  Confirm in sandbox that the specific user event script fires.
