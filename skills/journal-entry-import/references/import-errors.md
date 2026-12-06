# Journal entry import errors

Messages are quoted from Oracle's "Journal Entry Import Errors" and "General Transaction Import Errors" topics. Download results.csv from the status page (CSV Response) to see the message beside each row.

| Message (Oracle) | Cause | Fix |
|---|---|---|
| `Invalid account reference key 'xxx' for subsidiary 'xxx'` | Account text does not match, the account is inactive, or the account is not available to that subsidiary | Match the name shown at Transactions > Financial > Make Journal Entries. Under Lists > Accounting > Accounts show inactives and internal IDs, clear Inactive, check the account's subsidiaries. To use internal IDs, edit the Account field on the Field Mapping page, Choose Reference Type, Internal ID |
| `Invalid department reference key xxx` | Department misspelled, parent name missing, or inactive | Use the full name such as `Finance : Accounting` (journal import also accepts the short name per the Single Journal Entry page), activate it at Setup > Company > Departments, or map by Internal Id or External Id |
| `Invalid entity reference key xx for currency xx` | Entity inactive, name mismatch, or the entity's currencies do not include the journal currency | Activate the entity, match how it is listed, add the transaction currency as a secondary currency on the entity |
| `No empty or blank headers are allowed in the CSV file` | Row 1 has an empty heading | Name every column |
| `Please enter the value(s) for Account` | A totals row or a line with no account | Delete the totals row, fill the account |
| `Amortization end date cannot be before amortization start date` | Start Date and End Date exist only with Revenue Recognition on | Put each Start Date before its End Date |
| `Rounding Error xx.xx` | A 0.00 sits beside a real amount, or hidden decimals from an export | Remove 0.00 cells, leave the unused side empty, round the source to 2 decimals |
| `You must map one of the following NetSuite fields to a column in your CSV file, to be a unique identifier: External ID, Internal ID, or a transaction number field...` | No identifier mapped (shown when you click Next on Field Mapping) | Map the External ID column |
| `This record already exists` | The External ID was used on an earlier transaction | Use a new External ID. To check, run a Transaction saved search with External ID equals the value |
| `Date field not in your preferred date format for field 'Date'...` | The Date text does not match the account's preferred format | Format the column to match your date preference. Oracle gives no format string |

## Not on Oracle's pages
- A posting period error for a closed period is stated on the header field table ("An error is returned if a closed period is specified"). The exact message text is not given. Read results.csv.
- Messages for unbalanced journals are not quoted on the Oracle pages used. The checker script reports imbalance before upload. Verify the live message in sandbox.
