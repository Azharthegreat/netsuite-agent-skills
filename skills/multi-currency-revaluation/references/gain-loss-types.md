# Gain and loss types

Oracle's pages: Foreign Currency Revaluation, Revaluation of Open Currency Balances, Currency Revaluation Transactions, Residual Base Currency Balances and Base Currency Adjustments, Accounting for Fluctuation in Exchange Rates for Closed Transactions.

| Type | When it posts | Created by | Account (default) | Editable or deletable |
|---|---|---|---|---|
| Realized | A payment, credit memo, deposit or journal is applied to a source transaction and the rate changed since the source | NetSuite automatically at application | Realized Gain/Loss | Cannot be deleted manually. NetSuite may delete previous ones if source changes alter the amount |
| Rounding | Application leaves a rounding difference | NetSuite automatically | Rounding Gain/Loss | Cannot be deleted manually |
| Unrealized | Period end, for open balances | Revalue Open Currency Balances | Unrealized Gain/Loss | Not deleted by a rerun. New ones are added. Delete needs Full on Currency Revaluation |
| Reversal of unrealized | First day of the next period | NetSuite with the revaluation | Unrealized Gain/Loss | Cannot be edited or deleted directly. Follows its parent revaluation |
| Base currency adjustment | Period end, when transaction currency balance is zero and base is not | Revalue Open Currency Balances | Unrealized Matching Gain/Loss | Deleted and recreated on rerun in the same period |
| Translation (CTA) | Consolidation | Consolidated Exchange Rates | CTA accounts on the consolidated balance sheet | Rates editable only until the checklist task is complete |

With Foreign Currency Variance Mapping on, accounts may differ from the defaults. Check the GL Impact subtab.

Which accounts exist: Realized Gain/Loss, Unrealized Gain/Loss, Unrealized Matching Gain/Loss and Rounding Gain/Loss are added when Multiple Currencies is enabled and a qualifying transaction occurs. An Exchange Rate Variance account may also exist depending on when the account was created.

## Realized: what NetSuite says

- A variance posts if the exchange rate changed between the source transaction date and the date the payment is applied.
- Each applied transaction gets its own gain or loss when one payment pays several.
- The Realized Exchange Rate Gains and Losses report shows rates to 2 decimals. Drill down to the source transaction for the full rate.
- Oracle's variance topic describes the amount as (payment rate minus source rate) times the payment, rounded to base currency precision, with rates unrounded. Confirm with a test payment in sandbox before relying on this.
- Posting period and date for the realized entry are covered by Oracle's Applied Payments and Realized Gain/Loss page (section_N1425327.html), which this skill did not read. Verify in your account.

## Unrealized: what NetSuite says

- Scope: open customer and vendor transactions, foreign-currency accounts, other non-equity balance sheet accounts.
- Rate: last day of the accounting period when generated for period end, current date rate when generated from the menu earlier. Default exchange rate type if types are enabled.
- Only transactions whose transaction period matches the selected period are evaluated.
- Open Receivables and Open Payables: Gain/Loss = Balance x Ending Exchange Rate minus Base Currency Balance. Positive is a gain. Net Gain/Loss = Gain/Loss minus Prior Gain/Loss. Balance ignores payments dated in future periods.
- Other Accounts: Net Gain/Loss = Foreign Currency Balance x Exchange Rate minus Base Currency Balance.
- Mapping to debit or credit: one search summary of Oracle's pages said a negative total variance is a debit and a positive one a credit. The page that defines the fields does not map to debit or credit. Verify in your account on the GL Impact subtab.

## Reading a revaluation record

- Header: Subsidiary, Currency (the subsidiary's base), Accounting Book (Multi-Book), Posting Period, Memo.
- Details subtab: per transaction or account lines with the formula inputs above.
- GL Impact: the postings and accounts.
- Editable after posting: Memo and the classification fields. For Rounding and Realized, Posting Period is also editable. Edits and deletes generally need an open period.
