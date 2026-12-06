# Merge rules and settings

From Oracle's Duplicate Detection and Merge pages.

## Settings (Setup > Company > Duplicate Detection)
| Setting | Effect | Notes |
|---|---|---|
| Detect Customer / Vendor / Partner / Contact Duplicates | Alert on possible duplicates for that type | Private contacts excluded |
| Fields to Match On | Fields used to find similar records | All selected fields must match. Custom fields need Store Value. Time of Day, Rich Text, Password, Date/Time not offered. Blank values do not match |
| Near Match Detection | Catches misspellings and typos | Accounts with Latin or Cyrillic characters only. Clear for exact match |
| Detect Duplicates Across Subsidiaries (customers and vendors) | Detects across subsidiaries | OneWorld. Matches show the subsidiary in Primary Subsidiary |
| Excluded Domains subtab | Email domains excluded from matching | Use for shared or generic domains |
| Resolve Duplicates with Conflicting Login Access | Manually (default) or By deleting the duplicates' access | Setting on the Other subtab area, verify its location |
| Excluded words | Common words ignored in customer and contact matching | Oracle: "Words Excluded from Duplicate Detection Matching" |

Oracle's pages do not give default values for most of these. Check the page in your account.

## When detection runs
- Creating a record: a warning at the top of the record with links to potential duplicates.
- Quick add or edit from a list: a popup warning if the change would make a duplicate.
- Mass search: Lists > Mass Update > Entity Duplicate Resolution.
- CSV import: through the Prevent Duplicate Records advanced option (see `prevention.md`).
- Web services and scripts: not described in the pages read. Verify.

## Manage Record Duplicates page
Reached from the warning link or Lists > Mass Update > Entity Duplicate Resolution. Needs the Duplicate Entity Management permission for the page, and the Administrator role or the Mass Updates permission for the mass route.
Per group (Group #): mark records Duplicate or Not A Dup., pick the Primary, Unmark All, Merge Type. The Fields column shows how many fields hold data. Customize View can add an Email column.

## One-by-one customer merge (Oracle)
1. Lists > Relationships > Customers, Edit the source customer.
2. Click Merge. In Primary select the target.
3. Check the Duplicate/Primary Summary tab.
4. Optionally check Prolong Timeout.
5. Merge, then OK on the confirmation.
6. On the Duplicate Resolution Status page, Refresh until Status shows the result, or Cancel a queued merge.
7. Verify the target and the System Notes entry (Context: Duplicate Resolution). Confirm the source is gone.
OneWorld: source and target need the same VAT Registration Number, and customers shared across subsidiaries merge only if they have no vendor relationship.

## Mass Update merge
Lists > Mass Update > Mass Updates, expand Duplicate Resolution, choose the type.
Primary Selection Mode: Created earliest, Most populated fields, Most recent activity.
Record Selection Mode: All from duplicate group, Master from duplicate group, Master and duplicates from search only.
Criteria can limit the records. Merges can be scheduled to repeat.

## What a merge does and does not do
- Merges transaction histories. Keeps original data such as entity name on transactions.
- Keeps the primary's values where both have a value. Fills blanks from the duplicate.
- Deletes the duplicate. Customer merges cannot be reversed.
- Does not move System Notes. Updates transactions and their last modified dates.
- Active workflow instances matter. Oracle: "Merging Records with Active Workflow Instances".
- Can time out on complex records. Test in sandbox. Make the entity with the most transactions the primary.

## Not described in the pages read
- How contacts, notes and custom fields on the duplicate are treated in detail.
- Whether a delete option exists on the Manage Record Duplicates page.
- A numeric limit on records per merge.
