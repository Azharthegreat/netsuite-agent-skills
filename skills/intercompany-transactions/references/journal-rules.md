# Intercompany journal entries

From Oracle's Making Intercompany Journal Entries and Making Advanced Intercompany Journal Entries.

## Standard vs advanced

| Aspect | Standard (Make Intercompany Journal Entries) | Advanced |
|---|---|---|
| Availability | Legacy. Oracle says new OneWorld accounts get advanced entries from 2018.1 | Replaces the legacy form for new accounts |
| Receiving subsidiaries | One To Subsidiary | Multiple |
| Currency | Base currency of either of the two subsidiaries | Any currency set up in the account |
| Auto Balance | No | Yes (Automated Intercompany Management) |
| Scripts and workflows | Separate from advanced | Must be written separately |

Menu for standard: Transactions > Financial > Make Intercompany Journal Entries. Menu for advanced: Transactions > Financial > Make Advanced Intercompany Journal Entries (Oracle, Making Advanced Intercompany Journal Entries). A customised role center can hide or move either link.

## Rules that cause save errors or warnings

| Rule | Detail |
|---|---|
| Balance by subsidiary | Debits and credits must balance for each subsidiary on every transaction |
| Between subsidiaries | Amounts can differ. NetSuite warns on save, click OK to save anyway |
| Out of Balance By | Debit and Credit out-of-balance fields at the top must be blank before save |
| First line | Must post to the header Subsidiary |
| Lines | Standard: only the two subsidiaries. Advanced: any subsidiary you can access. You need access to all subsidiaries on the record or you cannot edit or copy it |
| Currency | Pick the subsidiary first, currency is set after. Exchange Rate applies to this transaction only unless you update the currency record. Lines for the same subsidiary share a rate in the advanced form |
| Posting Period | Closed periods cannot be selected. Open and locked periods need Override Period Restrictions |
| Reversal | Defer Entry requires a Reversal Date |
| Approval | Approved box shows only if Require Approvals on Journal Entries is on. With SuiteFlow journal approval routing the box is replaced |
| Name | With Automated Intercompany Management use an intercompany customer or vendor |
| Due To/From Subsidiary | Required when Eliminate is checked. Must differ from the line's subsidiary and match the subsidiary the Name entity represents |
| Permission | At least Edit on Make Journal Entry |

## Auto Balance (advanced)

1. Set Default ICJE Auto Balance Receivables Account and Default ICJE Auto Balance Payables Account in Accounting > Accounting Preferences, Items/Transactions subtab.
2. Click Auto Balance to add the offsetting receivable or payable lines. Undo Auto Balancing removes them.
3. A default account with a currency or subsidiary restriction that clashes with the journal cannot be used (for example an account restricted to JPY on a USD journal).

## Elimination marking

- Eliminate is set automatically when an intercompany account is on the line. The flag can also be set by hand.
- For standard journals, the form must be customised to show the Eliminate box. Oracle documents this under Customizing Standard Journal Entries for Intercompany Elimination (not read for this skill, verify in your account).
- Standard journal lines are marked Eliminate automatically only when all three hold: created by an intercompany allocation schedule with an elimination subsidiary selected, the elimination accounts use the same elimination algorithm, and the accounts are in balance.
- Historical rate lines are eliminated one time only.
