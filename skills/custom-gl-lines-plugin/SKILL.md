---
name: custom-gl-lines-plugin
description: Designs, writes and tests a NetSuite Custom GL Lines plug-in (the customizeGlImpact interface) that adds lines to a transaction's GL Impact. Covers when to use it instead of a journal or script, SuiteScript 2.x versus 1.0 signatures, standardLines and customLines objects, the balancing and subsidiary rules, accounting books, deployment and configuration, supported transaction types, the 1,000 unit limit and a test plan. Use when a transaction needs extra ledger lines such as bank charges, accrual or tax lines, when a custom transaction type needs GL impact, or when a Custom GL Lines plug-in errors or will not save.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Custom GL Lines Plug-in

A finance team wants every customer payment to carry a bank charge on the ledger, or a local accounting standard needs an extra accrual line on bills. A User Event script can create a journal, but then the lines are a separate transaction. The Custom GL Lines plug-in adds lines to the transaction's own GL Impact page. It also has strict rules: the lines must balance, they stay in one subsidiary, and the whole script has 1,000 usage units. This skill covers when to use it and how to build one that saves.

This is a configuration and development guide. It is not accounting advice. The user's accountant decides which accounts and amounts are right.

## When to use
- Extra GL lines must appear on a standard or custom transaction's GL Impact (fees, accruals, locale-specific impact, discount or markup rules on invoices or bills).
- A custom transaction type of the header-only style needs a GL impact.
- A plug-in fails to save a transaction, or the lines are wrong in a secondary accounting book.
- You are deciding between this, a reclass journal, and a User Event script.

## Workflow
1. **Confirm it is the right tool.** Use the plug-in when the extra lines belong to the transaction and must stay linked to it. Custom lines are linked to the original transaction, so they appear in reports and searches. Use a journal entry (see `journal-entry-import`) for one-off adjustments. A User Event script that creates a separate journal does not change the transaction's own GL Impact. The documented capability is adding lines through `customLines`. `standardLines` reads the standard impact. Oracle documents adding lines, not editing standard ones, so to correct a standard line plan offsetting custom lines and verify that in your account.
2. **Pin down the requirement in numbers.** Transaction types, subsidiaries, accounting books, which field drives the amount, which accounts debit and credit, whether the lines go to secondary books, and what happens at zero or blank. Get the accounts from the user's accountant. Use internal ids from the account list, never names.
3. **Check what is supported.** The plug-in supports 44 transaction types, see `references/supported-transactions.md`. Journals have exclusions: reversing, voiding, statistical, intercompany, revaluation, revenue and payroll journals among them. The plug-in does not run on book-specific sales orders or revenue commitments.
4. **Enable the features.** Setup > Company > Enable Features, SuiteCloud subtab: Custom GL Lines (Oracle's SuiteGL page names it that) and Server SuiteScript. Custom segments used by the plug-in must be flagged as having GL impact, or you get an error.
5. **Pick the script API.** Prefer SuiteScript 2.x: `customizeGlImpact(context)`. 1.0 uses `customizeGlImpact(transactionRecord, standardLines, customLines, book)` and Oracle says that signature cannot change. See `references/plugin-interface.md`.
6. **Write the script from `templates/gl-plugin.js`.** Read the transaction through `context.transactionRecord` (read-only), read standard lines with `standardLines.getLine({ index })`, add lines with `customLines.addNewLine()`. Set `accountId` and exactly one of `debitAmount` or `creditAmount` as strings. Make the lines balance. Do all of it without creating records or doing heavy work.
7. **Add the implementation.** Customization > Plug-ins > Plug-in Implementations > New. Pick the script file, click Create Plug-in Implementation, choose Custom GL Lines Plug-in, fill Name, ID, Status (Testing is visible only to the owner, Released to everyone), Log Level and Execute As Role (needs the SuiteScript permission). Use SDF with the `customglplugin` object for source control, see `templates/customglplugin.xml`.
8. **Configure it.** From Plug-in Implementations click Edit, then Configure. Select transaction types, subsidiaries and accounting books (or ALL). Optionally set Effective Date, End Date, Asynchronous, and Run in Closed Periods. Enable it at Customization > Plug-ins > Manage Plug-ins. Do this in sandbox first. Stop and ask before enabling in production: it changes ledger impact for every matching transaction.
9. **Test.** Follow `references/testing-checklist.md`: balance, each book, each subsidiary, edit and delete, closed period, voided transaction, entity restrictions, async behaviour, usage units.
10. **Version changes carefully.** To change an installed implementation, create a new implementation with a different name rather than pushing an update. Use End Date on the old one to keep existing GL impact.

## Rules
- The transaction must balance: total debits equal total credits including your custom lines. NetSuite validates this at run time.
- One plug-in implementation runs on the subsidiary of the current entity. You cannot spread debits and credits across subsidiaries.
- Every custom line needs an account id and an amount. NetSuite also checks that amounts are numeric, that standard lines you read exist, that ids for accounts, departments, classes and locations exist, that statistical accounts are not used, and that the account currency matches the subsidiary base currency or the transaction currency.
- Standard line 0 is a summary line holding the total debits and credits. Its account depends on the transaction, items and book. Use it when you need the main line's account.
- `standardLines.count` includes hidden lines. Count only visible lines with `(debit || credit) && accountId`.
- The script gets up to 1,000 usage units. Searching is cheaper than loading records. Do not create records or run other heavy processing inside the plug-in.
- It runs on save of a matching transaction, once for the primary book and once per secondary book. For secondary books, lines with `isBookSpecific` false are copied from the primary book. Lines with `isBookSpecific` true stay in the primary book. If you leave it unset the line applies only to the primary book.
- Custom lines take the Posting or Non-Posting setting of the standard lines. Their due date is the transaction date on save.
- Default is synchronous. With many implementations on one transaction type, saves slow down, and Asynchronous can help. A pending asynchronous run shows a message on GL Impact. Costing updates can re-run plug-ins and change values later.
- By default the plug-in does not run in closed periods, and the original impact is kept. Run in Closed Periods makes an edit in a closed period show an error saying the GL impact cannot be changed.
- Entities on custom lines must be active, share the transaction's subsidiary and currency, and may not be vendors on A/P lines or customers on A/R lines.
- Update the plug-in on each NetSuite release you and your customers use, and retest.
- Use placeholders: customscript_example_gl, account id 123, TSTDRV1234567.

## Output
1. The requirement table: transaction types, subsidiaries, books, amount source, debit and credit accounts.
2. The plug-in script based on the template, with constants clearly marked.
3. The implementation, XML if wanted, and the configuration page values.
4. A test plan with expected GL Impact lines per scenario.
5. A line for anything not verified, such as the 2.1 API version for this script type.

## Example
Request: "Add a 1.5 percent card fee line to customer payments, expense to 6150, taken from the payment's bank account."

Answer shape: confirm with the accountant that 6150 is right and that the fee is not already a payment-method setting. Template reads a custom body field holding the fee, adds a debit on 6150 and a credit on the main line account, both as strings rounded to 2 decimals, `isBookSpecific` false so secondary books copy it. Configure for Customer Payment, the right subsidiaries and books. Test with zero fee, blank fee, two books, a voided payment and an edit in a locked period. Enable in sandbox only, and ask before production.
