---
name: multi-currency-revaluation
description: Explains and troubleshoots NetSuite multiple currencies: base versus transaction currency, the Currency Exchange Rates list, exchange rate types, realized versus unrealized gain and loss, Revalue Open Currency Balances, base currency adjustments, and Consolidated Exchange Rates (Current, Average, Historical). Use when revaluation posts an odd amount, a rerun adds entries instead of replacing them, a transaction picked an unexpected rate, the CTA line moves, or a consolidated balance sheet will not balance. Configuration and process guide, not accounting advice.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Multi-Currency and Revaluation

An invoice in euros is booked at one rate, paid at another, and sits open across a month end in between. NetSuite books the difference in three different ways depending on whether the item is still open, has just closed, or is being translated into a parent currency. Most surprises are one of these three being mistaken for another. This skill separates them and reads the revaluation run.

This is a configuration and process guide. It is not accounting advice. Confirm gain and loss treatment, rate sources and translation method with your accountant.

## When to use
- Month-end revaluation posted a number nobody expected, or a second run added entries.
- A transaction shows a rate that is not the one on the Currency Exchange Rates list.
- Rates were changed and old transactions did not move (or did).
- Consolidated balance sheet is out by a CTA-type amount, or consolidated rates look wrong.
- You are deciding whether to enable Currency Exchange Rate Types or Rate Integration.
- Revalue Open Foreign Currency Balances is stuck on the Period Close Checklist.

## Workflow
1. **Name the currencies.** Base currency belongs to the subsidiary (OneWorld) or the company. Everything else is foreign. The customer or vendor record sets the transaction currency. A subsidiary's base currency cannot be changed after the subsidiary is first saved.
2. **Classify the number.** Realized (a payment or credit was applied, posted automatically), unrealized (open balance revalued at period end by the revaluation run), or translation (consolidated rates turning a child subsidiary into the parent currency, which produces CTA). Do not suggest a revaluation fix for a translation difference. See `references/gain-loss-types.md`.
3. **Read the rate.** Currency Exchange Rates list: Lists > Accounting > Currency Exchange Rates. The list holds base units per foreign unit and is keyed by currency pair and effective date. Check for a per-transaction override: changing the rate on a transaction needs Edit on the Currency list permission. See `references/rate-sources.md`.
4. **Check the period state before revaluing.** Oracle says lock the period first, revalue by transaction period (related transactions in a later period are ignored), and run from the Period Close Checklist so the rate is the last day of the period. Run from the menu before period end and the current date rate is used.
5. **Run revaluation** at Transactions > Financial > Revalue Open Currency Balances, or the Revalue Open Foreign Currency Balances checklist task. Set Posting Period, Accounting Book (Multi-Book), Subsidiary (tick Include Children for several), Account Type, and the Include column. Match Source Classification creates one revaluation per classification combination and fails if a required classification is missing on a source transaction. Each revaluation transaction holds at most 2,000 lines.
6. **Read the results.** Transactions > Financial > Revalue Open Currency Balances > List, or the Results subtab on the checklist task. Open the Details subtab. For Open Receivables and Open Payables: Gain/Loss = (Balance x Ending Exchange Rate) minus Base Currency Balance, and a positive number is a gain. Net Gain/Loss subtracts Prior Gain/Loss. Do not assume the debit or credit side. Open the GL Impact.
7. **Rerun carefully.** A rerun in the same period does not delete earlier unrealized entries. Additional currency revaluation transactions are created as needed. Oracle's Generating Revaluations page says the process may need to delete previous revaluation transactions, and a user without Full on Currency Revaluation gets a message listing what a Full-access user must delete. If you reopen a period, post changes and rerun after later periods are closed, rerun every later period too.
8. **Consolidated rates.** Calculate Consolidated Exchange Rates is a checklist task after revaluation. Marking it complete freezes the rates for the period. Details in `references/rate-sources.md`.
9. **Stop and ask.** Revaluation, deleting revaluation transactions, changing rates and marking checklist tasks complete write to the books. Sandbox first. Ask the user in production.

## Rules
- Revaluation covers open customer and vendor transactions, foreign-currency accounts and other non-equity balance sheet accounts. Equity accounts are not in scope.
- Realized gain and loss is automatic when a payment is applied to the source transaction. It posts to Realized Gain/Loss unless Foreign Currency Variance Mapping sends it elsewhere. Rounding gain and loss is a separate account.
- Unrealized gain and loss posts to the Unrealized Gain/Loss account. The prior month-end entry is reversed on the first day of the next period. Reversals cannot be edited or deleted directly and follow their parent.
- A residual base currency balance appears when a balance sheet account's transaction currency balance is zero but its base balance is not. Revaluation clears it with a Currency Revaluation (Base Currency Adjustment) posting to Unrealized Matching Gain/Loss. A rerun deletes and recreates these. A/R and A/P do not need them.
- With Currency Exchange Rate Types on, revaluation, realized gain and loss and automatic rate updates use the default type only. The feature cannot be disabled and types cannot be deleted.
- Currency Exchange Rate Integration updates daily at 6 a.m. in the update time zone (default U.S. Eastern) and does not overwrite a manual rate for the same pair and effective date.
- If Currency Exchange Rate Integration is off and a user types a rate on a transaction, a prompt asks whether to make it the new default. OK writes a new rate on the list effective today and affects every later transaction. Cancel keeps it on this transaction only.
- Consolidated rates: Current for most balance sheet accounts, Average for income statement accounts, Historical for equity. Mixing rate types across accounts can cause balance sheet discrepancies.
- Revaluation is book-specific in Multi-Book Accounting, and can run for pending and active secondary books.
- Elimination does not remove revaluation gains and losses on transactions marked for elimination, per Oracle's revaluation page. Oracle's elimination page reads the opposite for intercompany A/R and A/P. Test in sandbox.
- Voiding an applied payment can change which period's transactions revaluation sees. Check Oracle's Effect of Voiding Applied Payments page before voiding.
- Rates for the Currency Exchange Rates list can be imported as CSV with the Import Assistant. SOAP web services can add rate records but not update them (per Oracle's summary of that API). Verify in your account.

## Output
1. A one-line classification of the number: realized, unrealized, base currency adjustment, or translation.
2. The rate used and where it came from (list, integration, transaction override, consolidated table).
3. The exact revaluation settings used or to use: posting period, book, subsidiary, Include Children, account selection.
4. Whether to rerun, which periods, and who needs Full on Currency Revaluation.
5. A line for anything that needs "verify in your account", and a reminder that the accountant confirms treatment.

## Example
Request: "We reran revaluation for March and now there are two sets of unrealized entries."

Answer shape: that is expected. A rerun in the same period creates additional currency revaluation transactions as needed rather than replacing the earlier ones, and base currency adjustments are the exception (deleted and recreated). Open the Revalue Open Currency Balances list for March, read each Details subtab, and compare Net Gain/Loss against Prior Gain/Loss. Confirm the net March effect on the Unrealized Exchange Rate Gains and Losses report. If a delete is needed, a user with Full on Currency Revaluation does it, after the user approves. If March was reopened, rerun April and later periods too. Treatment confirmed by the accountant.
