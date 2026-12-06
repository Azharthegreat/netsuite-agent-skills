---
name: mass-delete-safely
description: Plans and runs bulk deletion of NetSuite records safely: what the Mass Update deletes cover, which records cannot be deleted and why (linked transactions, closed periods, associated records, required accounts), dependency and GL checks, backup export, sandbox rehearsal, a Map/Reduce delete script with dry run and logging, and reversible alternatives (inactivate, void, close). Use when someone says "delete all these customers", "clean up old transactions", "mass delete", or a delete fails with a dependent records error.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Mass Delete Safely

A delete in NetSuite is not an undo-able edit. A deleted transaction keeps no details, only a note in the audit trail that it was deleted (Oracle). A deleted file cannot be recovered. A merge or a script that deletes the wrong saved search result removes the wrong rows, and the first sign is a report that no longer adds up. Most of the time the right answer is not delete at all: inactivate, void or close. This skill decides that first, then makes any deletion small, rehearsed, logged and reversible where it can be.

## When to use
- A request such as "delete all test customers", "remove 2019 sales orders" or "clear the old cases".
- A bulk delete fails or stops partway.
- A delete fails with a message that the record has dependent records or is referenced by other records.
- A script that calls `record.delete` in a loop needs review.
- A data cleanup after a failed migration or import.

## Workflow
1. **Define the set exactly.** One saved search (or SuiteQL query) that returns the internal IDs to delete, with the criteria written down. Count the rows. Read ten at random and a few from each end of the date range. If the user cannot explain why each class of record in the set is safe to delete, stop and ask.
2. **Ask whether deleting is needed.** Reversible options first (see `references/alternatives.md`): Inactive checkbox (customers, vendors, items, accounts and others), Void for posted transactions (zeroes totals and lines but keeps the record and the audit trail, Oracle's preferred way to cancel), Close for open orders. Say which one fits. Delete only if the business reason is that the record must not exist (test data, wrong account, legal removal).
3. **Check the record type can be deleted** (`references/what-cannot-be-deleted.md`). Oracle's rules read so far: a customer with associated records such as transactions or multiple subsidiaries cannot be deleted; a transaction linked to others (a paid invoice with a payment) or in a closed accounting period cannot; an account with activity or one NetSuite needs cannot; reconciled transactions must not be deleted.
4. **Run the dependency check before touching anything.** For each record type list what points at it: transactions, linked transactions, child and parent records, contacts, subrecords, saved searches, workflows, scripts, bundle objects. For posting transactions note the GL impact and the periods. Use SuiteQL or a saved search to find linked records. The standard "dependent records" message does not always list everything (community reports), so do not trust its absence as proof.
5. **Check who else reacts to a delete.** User Event scripts and workflows can run on a delete or block it. List the ones deployed on the record type and decide whether they should run. Do not disable anything in production without asking. Verify in your account whether `record.delete` and Mass Update deletes trigger them, with one test record in sandbox.
6. **Take a backup before deleting.** Export the full records, not only the IDs: a saved search CSV with every field you could need to recreate them (internal ID, external ID, all key fields, linked IDs, line detail for transactions). Store it in the File Cabinet outside the folder of the deleted files, and note the file id. Deleted transaction details are not retained by NetSuite, so this export may be the only copy. Also check what the deletion log and System Notes keep (`references/what-cannot-be-deleted.md`).
7. **Rehearse in sandbox.** Same criteria, same method. Check the count, the dependency errors, and what other scripts did. Note that a sandbox may hold older data than production, so compare counts and re-run the criteria against current production data read-only. Production may differ.
8. **Choose the method** (`references/methods.md`). Standard Mass Update deletes exist for cases, events, files, phone calls, tasks, reports and web site redirects only. Anything else needs a script (Map/Reduce) or the REST DELETE for a collection. Use `templates/mr-mass-delete.js` for scripts: dry run first, one failure does not stop the run, a CSV log is written.
9. **Get approval to run in production.** Show the user the criteria, the count, the sample, the backup file, the method and the expected effect. A bulk delete in production is a write that cannot be taken back. Wait for a yes for each production run.
10. **Run a small first batch** (5 to 10 records, chosen by an extra criterion such as an ID range), check the result, check what changed elsewhere (related counts, balances, scripts that fired), then run the rest in batches.
11. **Reconcile.** Count before minus count after must equal the log's DELETED rows. Review FAILED rows by error name. Compare a related total (open AR, item count, cases) before and after.
12. **Close out.** Keep the backup and the log, record the criteria, and clean up temporary saved searches and script deployments.

## Rules
- Do not delete posted transactions in bulk unless finance has agreed in writing. Void or reverse instead. Voiding sets totals and lines to 0, keeps the record, and cannot be followed by GL-impacting changes (including the posting period) on the original.
- Voiding a transaction that closed another reopens the other (voiding an invoice reopens the sales order, voiding a bill payment reopens the bill).
- The Delete action on a transaction appears only if the Void Transactions Using Reversing Journals preference is not set and the role has Full access to that transaction type. If Use Deletion Reason is enabled, a reason is required.
- Mass deletes need the Mass Updates permission plus the level the record type needs (for example Delete Cases needs Cases - Full, Delete Files needs Documents and Files - Edit, and files deleted that way cannot be recovered).
- Oracle's Performing Mass Deletes page states no limit on records per mass delete. A community report says execution of a transaction mass delete stopped after 1,000 records. Treat the cap as unconfirmed, count before and after and be ready to run again.
- `record.delete` costs 20 units for a transaction, 4 for a custom record and 10 for other records. It takes `type` and `id` and returns the id. A Map/Reduce map invocation has its own unit limit, so delete one record per map call (see `suitescript-mapreduce-builder`).
- Deleting a record kills its classic System Notes. System Notes v2 are kept and show a Delete action. A deletion log covers only some record types and holds basic information. See `system-notes-audit-queries`.
- Never use a saved search with a user-editable filter as the delete set. Freeze the IDs: write them to a file or a custom record, review them, then delete from that list.
- Do not delete in a loop in `beforeSubmit` of another script. Do not delete as a side effect of a read.
- Do not widen the set after the rehearsal. A changed criterion means a new rehearsal.
- Inactivating a record does not remove it from searches unless the Inactive filter is No (Oracle). Say so when proposing it as the alternative.

## Output
1. The recommendation: delete, inactivate, void or close, with the one-line reason.
2. The set definition, the count, the sample reviewed, and the dependency findings.
3. The backup: what was exported, to where, and how to restore from it.
4. The method and the rehearsal result.
5. The run plan: first batch size, batch size after, stop conditions.
6. The reconciliation: counts before and after, failures by error.
7. A line for anything not verified.

## Example
Request: "Delete the 4,000 test customers created in the migration."

Answer shape: ask for the criteria that defines "test" and run a count. Find that 600 of them already have sales orders, so they cannot be deleted (Oracle: only customers with no associated records can be). Propose inactivating those 600, deleting the remaining 3,400 that have no transactions, no contacts needed elsewhere and no multi-subsidiary assignments. Export the 3,400 with all fields. Rehearse in sandbox with a dry run of the Map/Reduce template, then delete 10 in production after approval, check, and run the rest. Reconcile the customer count and report the failures by error name.
