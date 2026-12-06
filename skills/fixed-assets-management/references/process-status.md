# Process Status and the depreciation run

Fixed Assets > Background Processing > Status. The page shows the 20 most recent processes. Failed and Completed with Errors rows are red. Click Details for stages, or the Error link for the message.

## Statuses
| Status | Meaning (Oracle) |
|---|---|
| Queued | Waiting for another running process to finish |
| In Progress | Running. Only 1 process may be in progress at any time |
| Deferred | The Generate Depreciation Schedule process, started by the precompute script, may wait if another transaction is queued. It resumes when the queue clears |
| Completed | Finished with no errors |
| Completed with Errors | Finished but some errors occurred. Open the Error link |
| Failed | Not completed. Open the Error link |

## Asset Depreciation stages
1. Generate Depreciation Schedule Values: creates depreciation history records for assets and tax methods that lack a schedule. "Not Required" when one exists.
2. Create Journal Entries: one journal per asset type and per depreciation period, posting to the depreciation and expense accounts on the Accounts tab.
3. Prepare Data to Update Records: reads values from the journals. "Not Required" if no journal was created.
4. Update Asset Records: with Multi-Book also updates tax methods with accounting books.
5. Update Tax Methods: with Multi-Book, tax methods without accounting books.
6. Update Compound Assets.
7. Update Related Records.

Rules from the depreciation page: the depreciation date must fall in an existing accounting period or no journal is created. Zero depreciation creates a zero-value history record with no journal. If Custom Transactions and Use Custom Journals are on, journals are of the FAM journal type (Fixed Assets > Transactions > Journal Types) and must be Approved before they post.

## Error recovery
Oracle's Fixed Asset Error Recovery Script page says errors during a depreciation run show their cause and process on the Process Status page, and that you can modify two script deployments to fix them: the deployment that creates summary records and the deployment that updates asset values. The page gives no run steps. Do not edit deployments without the user's yes, and test in sandbox.
