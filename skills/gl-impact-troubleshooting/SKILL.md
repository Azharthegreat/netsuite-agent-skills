---
name: gl-impact-troubleshooting
description: Explains how to read the GL Impact page or subtab in NetSuite and works out why a transaction posted to the account, period, subsidiary or book it did. Covers posting versus non-posting transactions, where each posting account comes from (item accounts, transaction header account, tax type, price and variance accounts), posting period and approval effects, locked-period edits, custom GL lines, and a SuiteQL pattern on transactionaccountingline to find postings in bulk. Use when a transaction hits the wrong account, GL Impact is empty or shows only some lines, a posting period looks wrong, or two books disagree.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# GL Impact Troubleshooting

Someone says "the invoice posted to the wrong account". The GL Impact page shows a debit and a credit. It does not say why. The answer sits in one of a handful of places: an item record, the header Account field, a tax type, the posting period rules, an approval that has not happened, or a plug-in that added lines. This skill is the order in which to look.

This is a configuration and diagnosis guide. It is not accounting advice. The user's accountant decides which account is right.

## When to use
- A transaction posts to an unexpected account, department, class, location or subsidiary.
- The GL Impact subtab is missing, empty, or shows fewer lines than expected.
- A transaction sits in a different posting period than its date.
- A sales order or purchase order "has no accounting".
- Two accounting books show different amounts.
- You need to list postings for many transactions, which the page cannot do.

## Workflow
1. **Open the page, then record what it shows.** On most transaction records choose Actions > GL Impact, or open the GL Impact subtab. In NetSuite Next click the general ledger icon at the top right. The page lists, per line: accounting book (only with Multi-Book), account, debit, credit, whether the amount posts, memo, name, subsidiary (OneWorld), department, class, location and custom segments. On a custom form the subtab only shows if the GL Impact Show box is checked in form customization. Write down book, account, amounts, posting flag and period for each wrong line.
2. **Decide whether it posts at all.** Oracle documents sales orders, purchase orders and return authorizations as non-posting: they do not post an amount to ledger accounts, and their GL Impact lists debits to non-posting registers. Item fulfillment, item receipt, invoice, cash sale, bill, payment, credit memo, return receipt and refunds post. See `references/posting-by-transaction.md`. If someone expects a ledger line from a non-posting record, stop there.
3. **Name the source of each wrong account.** Use the table in `references/wrong-account-causes.md`. The usual suspects are the item's Income, COGS and Asset accounts, the Account field on the transaction header for A/R or A/P, the account typed on an expense line, a Discount or Payment item's Account, the tax type's payables or receivables account, and variance accounts on the item.
4. **Check the item history, not just today's record.** Changing the COGS or Asset account on an item does not rewrite old transactions unless the item's "Update COGS and Asset accounts on existing transactions when accounts are changed" box is checked and the account preference allows it. An old transaction can carry the old account for good reason.
5. **Check the period.** Posting period normally follows the transaction date. If the period is locked, the form can suggest the next open period. Transactions that need approval get their posting period when approved, so the period can differ from the one on the entry form. A closed period blocks GL-impacting edits. See `accounting-period-locking`.
6. **Check approvals.** With Require Approvals on Journal Entries on, a journal does not post until approved. Other transaction types have their own approval preferences. A pending record can show no posting lines. Find the approval status before you decide something is broken.
7. **Check for added lines.** If a Custom GL Lines plug-in implementation is configured, its lines appear on the GL Impact page with the creating script in the Custom Script column. A message at the top of the page says when a plug-in run is pending. Use the Custom GL filter in a Transaction search to find transactions that have custom lines. See `custom-gl-lines-plugin`.
8. **Check the book.** Each transaction accounting line stores one set of values per accounting book. Compare the Accounting Book column before comparing amounts. Amounts on the accounting line are in the base currency of the transaction's subsidiary.
9. **Bulk lookup with SuiteQL.** For many transactions, query `transactionaccountingline` (see `references/suiteql-gl-queries.md`). Read-only. Always filter by accounting book and compare a sample against the GL Impact page before trusting totals.
10. **Propose the fix, do not apply it.** Typical fixes: correct the item or header account for future transactions, then reclass history with a journal. Do not edit posted transactions in closed periods. Tell the user which transactions are affected and wait for a yes before any write. Sandbox first.

## Rules
- GL Impact is a result, not a setting. Fix the cause, then re-save or re-run, then read the page again.
- Non-posting transactions still show a GL Impact link. Opportunity records do too.
- Fields that affect the ledger (Oracle's GL Impact Locking list): account, amount, subsidiary, accounting period, department, class, location, custom segments, and the entity on A/P and A/R lines. Memo, date, custom fields and the entity on other lines do not. Use that list to predict whether an edit is a GL change.
- With GL Impact Locking on (needs GL Audit Numbering), a GL-affecting edit creates a copy and a reversal adjustment instead of changing the original lines. Expect extra rows.
- In a multi-book account, a memo edit saves even when the period is closed in some books. An amount or tax code change fails if any impacted book has the period closed, and the error names the books.
- Oracle's COGS page ties COGS to item fulfillment and describes fulfillment as Inventory Asset down, COGS up. Costing updates can re-run custom GL plug-ins asynchronously, so GL Impact values can change after a costing update.
- Account restrictions by subsidiary can make an account unavailable on a transaction. Check the account's subsidiary list.
- Do not trust a SuiteQL total that has not been compared with the GL Impact page of at least one transaction. A community thread reports missing transaction accounting lines in SuiteQL and JDBC queries for some accounts. Verify row counts in your account.
- Examples use placeholders: transaction id 123, account 4000, TSTDRV1234567.

## Output
1. A table of the wrong lines: transaction, line, account found, account expected (from the user), source of the account.
2. The cause per line, with the record and field to change, and what the change will and will not fix in history.
3. A SuiteQL query if the user needs bulk numbers, with the book filter and a note on what to compare it against.
4. A fix plan: future-transaction fix, historical reclass journal (see `journal-entry-import`), approvals and period constraints, and the stop point for user approval.
5. A line for anything not verified.

## Example
Request: "Cash sale 123 posted revenue to 4900 Other Income. It should be 4000 Product Sales."

Answer shape: GL Impact shows the credit on 4900 with one book. A cash sale posts Undeposited Funds or the deposit account against the item's income. Open the item on the line and read its Income Account: it is 4900. Check whether other items share that account. Fix the item's Income Account for future sales. For the transactions already posted, list them with the SuiteQL query filtered by account 4900 and item, show the count and total to the user, and propose a reclass journal for the user's accountant to approve. Note that changing the item does not rewrite old cash sales.
