# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_N1481077.html : GL Impact Page (how to open, columns shown, non-posting, Custom Script column, pending plug-in message)
- chapter_N1459499.html : General Ledger Impact of Transactions (index)
- section_N1459773.html : Sales Transaction GL Impact
- section_N1460914.html : Customer Transaction GL Impact
- section_N1461991.html : Vendor/Purchase Transaction GL Impact
- section_N1464868.html : Cost of Goods Sold (COGS) GL Impact
- section_N2172688.html : Account Information on Items (account fields on item records)
- section_4725785967.html : GL Impact Locking (fields that affect the GL, copy and reversal adjustments)
- section_4334084139.html : Transaction Edits in Closed, Locked Accounting Periods (multi-book rules)
- section_N1471271.html : Journal Entry Approval Overview
- section_1548805090.html : Joining Transaction Line and Transaction Accounting Line in a Dataset (join path, book filter, base currency)
- chapter_N1445226.html and section_N1457300.html : Accounting Period Management, Unlocking Period Transactions (posting period default, locked period, approval effect; read through a search summary only)
- section_4387502858.html : Searches for Custom GL Lines (Custom GL filter, read through a search summary only)

Neutral third-party source for column names:
- https://cdn.cdata.com/help/DNN/py/pg_SuiteQLtable-transactionaccountingline.htm (column list of the SuiteQL table in a connector schema)

The query join path follows section_1548805090.html above (Transaction > Transaction Line > Transaction Accounting Line).

## Not verified
- Oracle's Records Catalog entry for transactionaccountingline, including `isprimary` on `accountingbook` and `postingperiod` on `transaction`.
- That the header Account field is the source of A/R and A/P on every transaction form. The Oracle pages used show example accounts but do not describe the rule.
- Which period a pending-approval transaction shows before approval, beyond Oracle's statement that the period is set on approval.
- Behaviour of the "Custom GL" filter label. Confirm the exact label in your Transaction search.
