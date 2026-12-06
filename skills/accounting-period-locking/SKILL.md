---
name: accounting-period-locking
description: Explains NetSuite accounting period setup, the difference between locked and closed, the Allow Non-G/L Changes option, the Override Period Restrictions permission, and why transactions, CSV imports, scripts and payment runs fail with period errors. Also covers the accounting period window preference, OneWorld per-subsidiary locks, and year-end close. Use when a user cannot save a transaction in a locked or closed period, an import rejects a posting period, a script fails after a lock, or a role needs period access. Configuration and process guide, not accounting advice.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Accounting Period Locking

A user cannot save an invoice because the period is "locked". Another cannot post at all because it is "closed". An import loaded 4,000 rows overnight and rejected half of them. The words locked and closed mean different things in NetSuite, the restrictions differ by transaction type and by permission, and the error you see depends on how the record is saved. This skill separates the cases and picks the lowest-risk fix.

This is a configuration and process guide. It is not accounting advice. Whether to reopen a period or let anyone post into a locked one is a decision for your controller and accountant.

## When to use
- A user gets a period error saving or editing a transaction.
- A CSV import, web service call, integration or scheduled script is rejected because of the posting period.
- A role needs to post into a locked period, or someone asks what Override Period Restrictions allows.
- Setting up periods for a new fiscal year, adjustment periods or future-period locking.
- Planning year-end close.
- Someone wants to reopen a closed period and needs to know the effect.

## Workflow
1. **Get the facts.** Period name, subsidiary (OneWorld), accounting book (Multi-Book), transaction type, how it is being saved (UI, import, script, integration), the user's role, and the exact error text. Copy the text from the account.
2. **Read the period state** on Setup > Accounting > Manage G/L > Manage Accounting Periods: Period Close icon (closed), A/P Transactions, A/R Transactions, Payroll Transactions, All G/L Transactions lock icons, and the Allow Non-G/L Changes box. In OneWorld the lock icons show no lock, Partially Locked or Locked and the hover count covers the full hierarchy.
3. **Decide which state applies.**
   - **Open:** anyone with transaction permission can post.
   - **Locked (module or All):** users without Override Period Restrictions cannot post GL-impacting transactions. The locked period disappears from the Posting Period list.
   - **Closed:** nobody can make GL-impacting changes to posting transactions, whatever the permission. The period must be reopened first.
   - **Non-posting transaction** (sales order, purchase order, estimate, return authorization, work order and similar): period restrictions do not apply. See `references/lock-matrix.md`.
4. **Match the lock module to the transaction.** A/R lock covers receivables transactions, A/P covers payables, Payroll covers payroll, All G/L Transactions covers any GL-impacting posting. The Oracle page read does not list which transaction types each module lock covers exactly. Verify in your account with a test posting.
5. **Work out the cheapest safe fix**, in order:
   1. Change the transaction date or posting period to an open period, if the business allows.
   2. Post the change as a journal entry in the current open period.
   3. Give the specific user or integration role Override Period Restrictions for the specific job, then take it away. Review with `netsuite-role-permission-audit`.
   4. Release one lock module for the period (a Manage Accounting Periods action), post, lock again. The release applies to every source, not just the one user: UI, CSV import, web services, SuiteScript, ODBC, journals.
   5. Reopen a closed period. Last resort. It reopens every later closed period and may force checklist rework. See `period-close-checklist`.
6. **For imports and scripts,** set the Posting Period explicitly, or make the process fail early with a readable message. See `references/period-errors.md` for the table of symptoms. Test with 5 rows in sandbox before a full load.
7. **Stop and ask.** Lifting a lock, reopening a period, granting Override Period Restrictions and changing the Allow Non-G/L Changes box all change who can post. Ask the user, name the effect on other users, and prefer sandbox. In production, record the justification.

## Rules
- Locking is a pre-close state so accountants can balance the period. Closing is final and stops everyone. Oracle: locking "prevents users without override permission from posting"; closing prevents postings for any dates in the period, by anyone.
- Override Period Restrictions lets a user add and edit posting transactions in a locked period, GL-impacting or not. It does not open a closed period.
- Allow Non G/L Changes is a Setup permission. It works only when the period's Allow Non-G/L Changes box is checked. It permits changes to posting transactions that do not affect the GL. Oracle warns this can trigger inventory costing recalculations. The box clears itself when every transaction module is released.
- Account administrators have both permissions per Oracle's close page.
- Releasing A/R also releases All G/L Transactions (Oracle). Releasing a single module releases only that lock type.
- Without Enable Accounting Period Window, locking a future period locks every period before it, including the current one. With the window on, NetSuite keeps a minimum number (1 to 1,000) of current and future periods open, based on the system date, and locking rules are continuous with no gaps.
- Enabling Enable Accounting Period Window sets Allow Transaction Date Outside of Posting Period to Disallow. You can set it back to Warn or Allow.
- In OneWorld, a transaction date inside a locked period sets the Posting Period to the subsidiary's current open period, but only when the date preference is Disallow or Warn. Users with Override Period Restrictions can still pick the locked period.
- In OneWorld, only controllers and administrators with period-close permission at the parent subsidiary level can select subsidiaries to lock. Mark All and Unmark All act only on the subsidiaries you can see.
- Approval: a journal pending approval is non-posting. You cannot select a closed period for it. You can select an open, locked period only with Override Period Restrictions.
- Address changes are not allowed in a closed period, because they can alter the tax rate and so the GL.
- Inactive periods do not accept new transactions, but reports still run on them.
- Every day must belong to a period, every base period (adjustment periods too) must roll up to a parent in every fiscal calendar, and all subperiods of a year must exist or period reports break. Period names are limited to 40 characters.
- Payment processing: locked periods are not offered in Posting Period lists on EFT bill and invoice payment pages without the override permission, and batches in a locked period cannot be approved.
- Year-end: Oracle recommends the automatic close. NetSuite closes the year when all its periods are closed and shows retained earnings as a reporting placeholder rather than posting a balance. The manual close (journals zeroing income and expense) is not recommended. If you use multiple currencies, revalue open balances for each period before closing it. Consult your accountant.

## Output
1. The period state in plain words: open, locked on which modules and which subsidiaries, or closed, with the book.
2. The cause: lock, close, missing Override Period Restrictions, non-GL box, date preference, or a script and import setting a bad posting period.
3. The options ranked from least to most invasive, with the effect of each on other users.
4. The exact click path for the chosen option and what to undo afterwards.
5. A line for anything that needs "verify in your account", and a reminder that the controller approves.

## Example
Request: "Our month-end import of journals fails for 300 rows. The period was locked yesterday and the integration role has no override."

Answer shape: locked means users without Override Period Restrictions cannot post, and the integration is one of them. Options: set the import Posting Period to the current open period if the accountant agrees; or have the controller release the All lock for the period for the duration of the import and lock again, which affects every user and source; or give the integration role Override Period Restrictions for this run. Do not reopen the period. Test 5 rows in sandbox, confirm the row-level error text, rerun only the failed rows, and ask the controller before changing any lock.
