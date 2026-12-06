# Period errors by symptom

Oracle's pages read describe behaviour but give little exact error text. Use the table to find the cause, then copy the real message from your account. Items marked "community" come from public NetSuite community threads and may differ in your release. Verify in your account.

| Symptom | Likely cause | First check | Fix options |
|---|---|---|---|
| Period missing from the Posting Period list | Locked (user lacks override) or closed, or inactive | Manage Accounting Periods icons, Show Inactives | Pick an open period, or see lock-matrix.md |
| Posting Period silently changed to the current period (OneWorld) | Date is in a locked period and Allow Transaction Date Outside of Posting Period is Disallow or Warn | The preference at Setup > Accounting > Preferences > Accounting Preferences, General subtab | Set the date deliberately. Do not change the preference to hide it |
| Cannot save: transaction date outside the posting period | Allow Transaction Date Outside of Posting Period is Disallow, or Warn needing OK | Preference value | Align date and period. Community-reported text: "The transaction date you specified is not within the date range of your accounting period." |
| Cannot edit or delete a posted transaction in a closed period | GL-impacting change in a closed period | Period Close icon | Reopen (controller), or post an adjusting journal in the open period |
| Multi-Book: error about general ledger impact in a closed period | A book has the period closed and the edit is GL-impacting on a book-generic record, or any change on a book-specific record | Book filter on Manage Accounting Periods | Reopen the period for that book, post a book-specific adjustment journal. Oracle's Transaction Edits in Closed, Locked Accounting Periods page lists the cases |
| Import row rejected for the period | Row's posting period locked or closed, or role lacks override | Role of the import user, the period state | Open period, override for the job, or release the lock |
| Import: Invalid postingperiod reference key (community) | Period not valid for the row's subsidiary, or period reference not matching a period record | Period state per subsidiary and book | Verify in your account. Use the exact period name or internal id |
| Script or workflow fails after month-end | Execute As role lacks override, or the script sets an old posting period | Deployment Execute As Role | Run as a role with a narrow override for the job, or set the open period in code. See `suitescript-error-handling` |
| Payment run cannot choose the period | Locked period not offered on EFT bill and invoice payment pages without override. A/P-only lock still allows invoice payment processing and A/R-only lock still allows EFT bill processing | Lock modules | Choose an open period, or override |
| Batch approval says to select a valid posting period | Batch is in a locked period | Batch posting period | Edit the batch, pick a period that is not locked, approve |
| New batch has a blank Posting Period | Batch date falls in a locked period | Date | Edit and choose a period that is not locked before submitting |
| Rollback or reprocess of a payment file alerts | Posting period locked | Period state | Override or reprocess in an open period |
| Revenue recognition entry lands in the wrong period | Period closed or locked: approved entries post to the next open period, unapproved ones to Default Posting Period When Transaction Date in Closed Period | General Accounting Preferences | Plan the run before locking |
| Cannot release a lock on a closed period | Closed periods cannot have transactions released | Period Close icon | Reopen first |
| Cannot select a locked period on an approval | Needs Override Period Restrictions | Role | Grant for the approval, or approve before the lock |
| Reopen did not restore tasks | Features enabled after the original close do not add tasks to the reopened period | Checklist | Do the work outside the checklist and note it |

## Debug order for any period error

1. Which period, subsidiary and book does the record resolve to? Read the saved Posting Period, not the date.
2. Locked or closed? Which modules?
3. Posting or non-posting?
4. Which source: UI, import, script, integration. Which role?
5. Does the role have Override Period Restrictions, and does the period box allow non-GL changes?
6. Is the change GL-impacting?
7. Is the date preference Allow, Warn or Disallow?
8. Is Multi-Book involved, and is the period closed in any book?

## Import hygiene

- Set Posting Period explicitly in the CSV mapping instead of relying on the date. Use `netsuite-csv-import-mapper`.
- Test 5 rows. Read the row error. Do not send a full load across a lock boundary.
- Keep the import role separate and review its permissions after each close. Do not leave Override Period Restrictions on it.
- Run the job before the period is locked, or schedule a window with the controller.

## Not covered

Exact error strings per release, SOAP fault codes, and REST error payloads for period problems were not found on the Oracle pages read. Log the real response in the integration.
