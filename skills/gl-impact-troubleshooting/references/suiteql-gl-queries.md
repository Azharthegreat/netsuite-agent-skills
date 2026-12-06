# SuiteQL on transactionaccountingline

`transactionaccountingline` holds the accounting impact: one row per transaction line per accounting book. Run these in the SuiteQL Query Tool, a Suitelet or `N/query`. They are read-only.

Column names below come from a CData connector schema listing of the SuiteQL table. Oracle's own Records Catalog page was not reachable, so open Records Catalog (Analytics > Records Catalog, or the Analytics Browser) in your account and confirm each column before you share a query. Columns seen: `account`, `accountingbook`, `amount`, `credit`, `debit`, `netamount`, `posting`, `transaction`, `transactionline`, `exchangerate`, `lastmodifieddate`. Keys: `accountingbook`, `transaction`, `transactionline`.

Oracle's workbook guidance says to join Transaction > Transaction Line > Transaction Accounting Line, filter on the accounting book, and expect amounts in the base currency of the transaction's subsidiary.

## 1. GL lines for one transaction

```sql
SELECT
  t.tranid,
  BUILTIN.DF(tal.accountingbook) AS book,
  BUILTIN.DF(tal.account) AS account,
  tal.debit,
  tal.credit,
  tal.posting,
  tl.memo,
  BUILTIN.DF(tl.department) AS department
FROM transaction t
  INNER JOIN transactionaccountingline tal ON tal.transaction = t.id
  LEFT OUTER JOIN transactionline tl
    ON tl.transaction = tal.transaction AND tl.id = tal.transactionline
WHERE t.id = 123
  AND tal.account IS NOT NULL
ORDER BY tal.transactionline
```

The join follows Oracle's Transaction > Transaction Line > Transaction Accounting Line path. Compare the output with the GL Impact page for the same transaction before using it elsewhere.

## 2. Everything posted to one account in a period

```sql
SELECT
  t.id,
  t.tranid,
  t.trandate,
  BUILTIN.DF(t.type) AS type,
  tal.debit,
  tal.credit
FROM transaction t
  INNER JOIN transactionaccountingline tal ON tal.transaction = t.id
WHERE tal.account = 4000
  AND tal.posting = 'T'
  AND tal.accountingbook = 1
  AND t.trandate BETWEEN TO_DATE('2026-01-01', 'YYYY-MM-DD') AND TO_DATE('2026-01-31', 'YYYY-MM-DD')
ORDER BY t.trandate, t.id
```

Replace 4000 with the account's internal id and `accountingbook = 1` with your primary book's id (find it with `SELECT id, name FROM accountingbook`; verify the `isprimary` column in your Records Catalog before filtering on it). Boolean columns in SuiteQL are 'T' and 'F'. Use `postingperiod` on `transaction` if you want the posting period rather than the date (verify the column).

## 3. Lines posted to a given account for a given item

Join `transactionline` and filter on its `item` column (verify). This answers "which invoices used the wrong income account".

## Checks before trusting a total
- Filter one accounting book. Without the filter, multi-book accounts return each line once per book.
- Add `AND tal.posting = 'T'` to leave out non-posting rows.
- Reconcile the sum with a Trial Balance or the account register for the same period.
- A community thread reports missing rows for some accounts in SuiteQL and JDBC around 2023.1. If counts look short, compare against a saved search.
- Roles need the right analytics permissions to run SuiteQL. If the query returns nothing, check the role first.
