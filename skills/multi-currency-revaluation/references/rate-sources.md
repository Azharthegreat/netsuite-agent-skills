# Where a rate comes from

## Transaction rate

Order of precedence as Oracle describes it:

1. A rate typed directly on the transaction (needs Edit on the Currency list permission). Fields are limited to 15 digits left of the decimal and 8 right. Locations: purchase order Items subtab, vendor bill Primary Information, sales order and invoice Accounting subtab.
2. Otherwise the rate on the Currency Exchange Rates list for the entity's currency, effective as of the transaction date. Oracle's pages read do not spell out the lookup when no rate exists on the exact date. Verify in your account by creating a test transaction on a date between two rates.

Direction: the list is base currency units per one foreign unit. Oracle's page on transaction rates words this the other way round in one sentence, but its example (10,000 yen at 0.0001 gives 1 base unit) matches base per foreign. Use the example as the check.

Pitfall: with Currency Exchange Rate Integration off, OK on the prompt writes a new default rate dated today for that pair. Training users to click Cancel avoids polluting the list.

## Currency Exchange Rates list

- Lists > Accounting > Currency Exchange Rates. In OneWorld each base currency has its own rate set, shared by every subsidiary with that base currency.
- Ways to maintain: manual entry (a new record for the same pair with a later effective date), Currency Exchange Rate Integration (daily), CSV import via the Import Assistant, per-transaction override.
- Integration does not overwrite a manual rate on the same pair and date. With Currency Exchange Rate Types, integration works only with the default type.

## Currency Exchange Rate Types

- Allows several rates for the same pair and date (one per type). Without it, one rate per pair per date.
- Available in OneWorld with Multiple Currencies on. Enabling is permanent and types cannot be deleted. Needs Edit on the Currency list permission.
- Default type is used everywhere, except intercompany cross charges, where an alternate Corporate Exchange Rate Type can be chosen at Setup > Accounting > Preferences > Intercompany Preferences (Intercompany Framework feature).
- Revaluation, realized gain and loss, and direct-on-transaction rates use the default type only.

## Consolidated Exchange Rates

- Lists > Accounting > Consolidated Exchange Rates.
- One set of Current, Average and Historical per period, subsidiary pair, and book (Multi-Book).
- Current: rate at period end, used for most balance sheet assets and liabilities.
- Average: weighted by transaction amounts in the period for accounts whose general rate type is Average (income statement).
- Historical: same idea, for accounts with Historical (equity).
- You cannot choose which transactions enter the weighted averages. Heavy period-end posting can skew them.
- Account defaults: general rate type is Current for non-equity balance sheet, Average for income statement, Historical for equity. Cash flow rate type is Average for all accounts except equity.
- The gap between rate types produces a Cumulative Translation Adjustment balance on consolidated balance sheet and trial balance.
- Close task: Calculate Consolidated Exchange Rates. Click Calculate (select the book first with Multi-Book). Needs Currency and Override Period Restrictions permissions. After marking complete the period's rates cannot be changed.
- Editing: direct rates between a child and its parent can be edited until the period is closed. Indirect (implied) rates between subsidiaries more than one level apart are never editable. Elimination subsidiary rates cannot be edited.
- One row can be recalculated from the list with the calculator icon, shown only for open periods with direct rates.
- Budget exchange rates are a separate table for budget versus actual reports.

## Surprises list

| Surprise | Cause |
|---|---|
| Rates on old transactions did not change after a rate edit | Posted transactions keep the rate they were saved with. Only revaluation and later transactions use the new rate. Widely observed, not stated on the Oracle pages read, so verify in your account |
| Revaluation used today's rate | Run from the menu before period end |
| A transaction ignored the list | A user overrode the rate on the transaction |
| A new rate appeared nobody entered | A user clicked OK on the make-this-the-default prompt |
| Rerun doubled the unrealized lines | Reruns add entries. Compare Prior Gain/Loss and Net |
| Zero foreign balance, non-zero base balance | Residual base currency balance. Revaluation posts a base currency adjustment |
| Consolidated rate would not edit | Task marked complete, period closed, indirect rate, or elimination subsidiary |
| Revaluation failed on Match Source Classification | A required classification is blank on a source transaction |
| Another user cannot delete old revaluations | Needs Full on Currency Revaluation |
| Duplicate submission error | Same period, subsidiary, book and accounts submitted while the first run is still going |
