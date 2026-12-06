# SuiteQL recipes

Read the header notes once, then jump to the recipe you need. Placeholders: `?` is a bound parameter
(`params: [...]` in `N/query`, `"params"` in REST), `123` is an internal id, `customrecord_example` and
`custrecord_example_field` are placeholders.

Header notes
- "Needs" lines list the account features and the access the query depends on. SuiteQL returns only what
  the running role can see, so a role without view access to a record type returns fewer rows or an error.
  The exact permission names differ by role setup. Verify in your account.
- Over REST, send `Prefer: transient` and a JSON body with `q` (Oracle's REST SuiteQL page). That page does
  not list feature or permission prerequisites. Verify the REST Web Services feature and role permissions
  in your account.
- Columns are verified against Oracle's help, Tim Dietrich's articles or CData's schema reference
  (see sources.md). "Verify" marks anything that rests on a single forum or third-party source.
- `TOP n` is the row-limit syntax Oracle documents. Oracle warns that `TOP` can make SuiteQL evaluate every
  row first, so combine it with a selective `WHERE` and an `ORDER BY`.
- Booleans are the strings `'T'` and `'F'`.
- Transaction `status` is a letter shared across types. Run recipe 3 first, then fill in letters.
- Oracle recommends Oracle SQL syntax (comma joins with `WHERE`) over SQL-92 for performance and says not
  to mix both in one query. Recipes use ANSI `JOIN ... ON` where it reads better and comma joins inside
  subqueries that stand alone. If a query times out, rewrite it with comma joins.

---

## Sales and receivables

### 1. Open sales orders by customer
Needs: Sales Order view access. Multiple Currencies feature only matters for the currency column.
```sql
SELECT
  BUILTIN.DF(t.entity)   AS customer,
  BUILTIN.DF(t.currency) AS currency,
  COUNT(*)               AS open_orders,
  SUM(t.foreigntotal)    AS total
FROM transaction t
WHERE t.type = 'SalesOrd'
  AND t.status IN ('B', 'D', 'E', 'F')   -- pending fulfillment, partial, pending billing (verify with recipe 3)
GROUP BY BUILTIN.DF(t.entity), BUILTIN.DF(t.currency)
ORDER BY COUNT(*) DESC
```
Grouping by currency keeps totals from adding unlike currencies.

### 2. Sales order lines still to ship
Needs: Sales Order view access, Item view access.
```sql
SELECT
  t.tranid,
  BUILTIN.DF(t.entity)                              AS customer,
  BUILTIN.DF(tl.item)                               AS item,
  -1 * tl.quantity                                  AS qty_ordered,
  NVL(tl.quantityshiprecv, 0)                       AS qty_shipped,
  (-1 * tl.quantity) - NVL(tl.quantityshiprecv, 0)  AS qty_open
FROM transaction t, transactionline tl
WHERE tl.transaction = t.id
  AND t.type = 'SalesOrd'
  AND t.status IN ('B', 'D', 'E')
  AND NVL(tl.mainline, 'F') = 'F'
  AND NVL(tl.taxline, 'F') = 'F'
  AND NVL(tl.isclosed, 'F') = 'F'
  AND ((-1 * tl.quantity) - NVL(tl.quantityshiprecv, 0)) > 0
ORDER BY t.tranid
```
Mirrors the filters in Oracle's open sales order example (mainline and taxline excluded, quantity negated).
Oracle's example also excludes item type `ShipItem` with
`AND (NOT (tl.itemtype IN ('ShipItem')) OR tl.itemtype IS NULL)`. Add it to drop shipping lines.

### 3. Status letters used in your account for one transaction type
Needs: view access to that transaction type.
```sql
SELECT t.status, BUILTIN.DF(t.status) AS label, COUNT(*) AS n
FROM transaction t
WHERE t.type = ?            -- params: ['SalesOrd']
GROUP BY t.status, BUILTIN.DF(t.status)
ORDER BY t.status
```
Published sales order letters: B pending fulfillment, D partially fulfilled, E pending billing/partially
fulfilled, F pending billing, G billed, H closed. Other types reuse letters with other meanings.

### 4. Transaction types in the account
Needs: view access to the types you want counted. Run on a date window on large accounts.
```sql
SELECT t.type, BUILTIN.DF(t.type) AS label, COUNT(*) AS n
FROM transaction t
WHERE t.trandate >= TO_DATE(?, 'YYYY-MM-DD')     -- params: ['2026-01-01']
GROUP BY t.type, BUILTIN.DF(t.type)
ORDER BY COUNT(*) DESC
```

### 5. Transactions created in the last N days
Needs: view access to the transaction types.
```sql
SELECT t.id, t.tranid, t.type, BUILTIN.DF(t.type) AS type_label,
       BUILTIN.DF(t.entity) AS entity, t.createddate
FROM transaction t
WHERE t.createddate >= CURRENT_DATE - ?          -- params: [7]
ORDER BY t.createddate DESC
```
`createddate` is a date and time. The window is rolling from the current time. Oracle's function list names
`CURRENT_DATE`. Tim Dietrich's queries use `SYSDATE` for the same job.

### 6. Transactions by transaction date range
Needs: view access to the transaction types.
```sql
SELECT t.id, t.tranid, t.type, t.trandate, t.foreigntotal
FROM transaction t
WHERE t.trandate BETWEEN TO_DATE(?, 'YYYY-MM-DD') AND TO_DATE(?, 'YYYY-MM-DD')
ORDER BY t.trandate, t.id
```
SuiteQL has no date literals, so wrap dates in `TO_DATE` (Oracle's best-practice page).

### 7. Incremental load: transactions changed since a timestamp
Needs: view access to the transaction types. Use `runSuiteQLPaged` (see paging-and-limits.md).
```sql
SELECT t.id, t.tranid, t.type, t.lastmodifieddate
FROM transaction t
WHERE t.lastmodifieddate >= TO_DATE(?, 'YYYY-MM-DD HH24:MI:SS')   -- ['2026-01-01 00:00:00']
ORDER BY t.lastmodifieddate, t.id
```
Oracle names `id` and `lastmodifieddate` as indexed examples and shows this pattern. The `ORDER BY` with `id`
as the tiebreaker keeps paged results stable.

### 8. Transaction count by month and type (verify `TO_CHAR` on dates)
Needs: view access to the transaction types.
```sql
SELECT TO_CHAR(t.trandate, 'YYYY-MM') AS month, t.type, COUNT(*) AS n
FROM transaction t
WHERE t.trandate >= TO_DATE(?, 'YYYY-MM-DD')
GROUP BY TO_CHAR(t.trandate, 'YYYY-MM'), t.type
ORDER BY 1, 2
```
Oracle's function page lists `TO_CHAR` for numbers only. Published queries use it on dates. Verify in your
account.

### 9. AR aging summary by customer (buckets)
Needs: Invoice and Customer view access, accounting visibility of open balances.
Based on Tim Dietrich's published query. Check totals against the standard A/R Aging report.
```sql
SELECT
  BUILTIN.DF(t.entity) AS customer,
  SUM(CASE WHEN (TRUNC(SYSDATE) - t.duedate) < 1
           THEN NVL(tal.amountunpaid, 0) - NVL(tal.paymentamountunused, 0) ELSE 0 END) AS current_balance,
  SUM(CASE WHEN (TRUNC(SYSDATE) - t.duedate) BETWEEN 1 AND 30
           THEN NVL(tal.amountunpaid, 0) - NVL(tal.paymentamountunused, 0) ELSE 0 END) AS days_1_30,
  SUM(CASE WHEN (TRUNC(SYSDATE) - t.duedate) BETWEEN 31 AND 60
           THEN NVL(tal.amountunpaid, 0) - NVL(tal.paymentamountunused, 0) ELSE 0 END) AS days_31_60,
  SUM(CASE WHEN (TRUNC(SYSDATE) - t.duedate) BETWEEN 61 AND 90
           THEN NVL(tal.amountunpaid, 0) - NVL(tal.paymentamountunused, 0) ELSE 0 END) AS days_61_90,
  SUM(CASE WHEN (TRUNC(SYSDATE) - t.duedate) > 90
           THEN NVL(tal.amountunpaid, 0) - NVL(tal.paymentamountunused, 0) ELSE 0 END) AS days_over_90,
  SUM(NVL(tal.amountunpaid, 0) - NVL(tal.paymentamountunused, 0)) AS total
FROM transaction t, transactionaccountingline tal, customer c
WHERE tal.transaction = t.id
  AND c.id = t.entity
  AND t.posting = 'T'
  AND t.voided = 'F'
  AND (tal.amountunpaid <> 0 OR tal.paymentamountunused <> 0)
GROUP BY BUILTIN.DF(t.entity)
ORDER BY BUILTIN.DF(t.entity)
```
Notes: the join to `customer` drops non-customer entities. Grouping by name merges two customers with the
same name (group by `t.entity` as well if that matters). "Current" includes items due today or later.
Multi-book accounts: filter `tal.accountingbook` so lines are not counted once per book.

### 10. Open invoices for one customer (AR detail)
Needs: as recipe 9.
```sql
SELECT t.tranid, t.type, t.trandate, t.duedate,
       (TRUNC(SYSDATE) - t.duedate) AS age_days,
       NVL(tal.amountunpaid, 0) - NVL(tal.paymentamountunused, 0) AS open_balance
FROM transaction t, transactionaccountingline tal
WHERE tal.transaction = t.id
  AND t.entity = ?                      -- params: [123]
  AND t.posting = 'T'
  AND t.voided = 'F'
  AND (tal.amountunpaid <> 0 OR tal.paymentamountunused <> 0)
ORDER BY t.trandate, t.tranid
```

### 11. Top 10 customers by invoiced amount in a period
Needs: Invoice view access. Mixed currencies, so grouped by currency.
```sql
SELECT TOP 10
  BUILTIN.DF(t.entity)   AS customer,
  BUILTIN.DF(t.currency) AS currency,
  SUM(t.foreigntotal)    AS invoiced
FROM transaction t
WHERE t.type = 'CustInvc'
  AND t.voided = 'F'
  AND t.trandate BETWEEN TO_DATE(?, 'YYYY-MM-DD') AND TO_DATE(?, 'YYYY-MM-DD')
GROUP BY BUILTIN.DF(t.entity), BUILTIN.DF(t.currency)
ORDER BY SUM(t.foreigntotal) DESC
```

### 12. Customers with no invoice in the last N days
Needs: Customer and Invoice view access.
```sql
SELECT c.id, c.entityid, c.companyname
FROM customer c
WHERE c.isinactive = 'F'
  AND NOT EXISTS (
    SELECT 1 FROM transaction t
    WHERE t.entity = c.id
      AND t.type = 'CustInvc'
      AND t.trandate >= CURRENT_DATE - ?          -- params: [180]
  )
ORDER BY c.entityid
```
`EXISTS` with a correlated subquery appears in Oracle's syntax examples. On large accounts, test the speed
and consider a `LEFT JOIN ... IS NULL` rewrite.

### 13. Customers with sales rep and terms
Needs: Customer and Employee view access.
```sql
SELECT c.entityid, c.companyname, c.email,
       e.entityid AS sales_rep, BUILTIN.DF(c.terms) AS terms
FROM customer c
LEFT OUTER JOIN employee e ON e.id = c.salesrep
WHERE c.isinactive = 'F'
ORDER BY c.entityid
```
`LEFT OUTER JOIN` keeps customers with no rep.

### 14. Duplicate customer emails
Needs: Customer view access.
```sql
SELECT LOWER(c.email) AS email, COUNT(*) AS n
FROM customer c
WHERE c.email IS NOT NULL AND c.isinactive = 'F'
GROUP BY LOWER(c.email)
HAVING COUNT(*) > 1
ORDER BY COUNT(*) DESC
```

---

## Items and inventory

### 15. Inventory on hand by location
Needs: Multi-Location Inventory feature, Item view access. Without the feature, use `item.quantityonhand`.
```sql
SELECT BUILTIN.DF(il.location) AS location,
       i.itemid, i.displayname,
       il.quantityonhand, il.quantityavailable, il.quantitycommitted
FROM inventoryitemlocations il, item i
WHERE il.item = i.id
  AND il.quantityonhand <> 0
ORDER BY BUILTIN.DF(il.location), i.itemid
```
A forum thread reports errors on `quantityonorder` and `quantityavailable` in some multi-location setups.
Test the columns you select.

### 16. Items at or below the reorder point per location
Needs: Multi-Location Inventory feature.
```sql
SELECT BUILTIN.DF(il.location) AS location, i.itemid,
       il.quantityonhand, il.reorderpoint, il.preferredstocklevel
FROM inventoryitemlocations il, item i
WHERE il.item = i.id
  AND il.reorderpoint > 0
  AND il.quantityonhand <= il.reorderpoint
ORDER BY BUILTIN.DF(il.location), i.itemid
```

### 17. Items with no sales in the last N days
Needs: Item and Invoice or Cash Sale view access.
```sql
SELECT i.id, i.itemid, i.displayname, i.itemtype
FROM item i
WHERE i.isinactive = 'F'
  AND NOT EXISTS (
    SELECT 1 FROM transactionline tl, transaction t
    WHERE t.id = tl.transaction
      AND tl.item = i.id
      AND t.type IN ('CustInvc', 'CashSale')
      AND t.trandate >= CURRENT_DATE - ?          -- params: [365]
  )
ORDER BY i.itemid
```
The subquery uses comma joins and the outer query has no joins, so the two syntaxes are not mixed.
Item types include assemblies, kits and non-inventory parts. Add `AND i.itemtype = 'InvtPart'` to limit to
inventory parts (value seen in forum examples, verify with `SELECT DISTINCT itemtype FROM item`).

### 18. Items created or changed in the last 30 days
Needs: Item view access.
```sql
SELECT i.id, i.itemid, i.displayname, i.createddate, i.lastmodifieddate
FROM item i
WHERE i.lastmodifieddate >= CURRENT_DATE - 30
ORDER BY i.lastmodifieddate DESC
```

### 19. Item lookup by name prefix
Needs: Item view access.
```sql
SELECT i.id, i.itemid, i.displayname, i.upccode
FROM item i
WHERE UPPER(i.itemid) LIKE UPPER(?) || '%'       -- params: ['abc']
ORDER BY i.itemid
```
Oracle's search help calls "contains" the costliest search mechanism and prefers "starts with". The same
reasoning applies to a leading `%` in `LIKE`.

---

## Purchasing and payables

### 20. Open purchase orders by vendor
Needs: Purchase Order view access. Fill the letters from recipe 3 (`type = 'PurchOrd'`), then:
```sql
SELECT BUILTIN.DF(t.entity) AS vendor, t.tranid, t.trandate,
       BUILTIN.DF(t.status) AS status, t.foreigntotal
FROM transaction t
WHERE t.type = 'PurchOrd'
  AND t.status IN (?, ?, ?)               -- the "pending" letters your recipe 3 run showed
ORDER BY BUILTIN.DF(t.entity), t.trandate
```
Purchase order status letters are not given here because they are not confirmed by an Oracle page.

### 21. Unpaid vendor bills
Needs: Vendor Bill view access. Compare totals with the A/P Aging report. The sign of
`amountunpaid` on payables lines is not confirmed here, so check one bill first.
```sql
SELECT BUILTIN.DF(t.entity) AS vendor, t.tranid, t.trandate, t.duedate,
       SUM(NVL(tal.amountunpaid, 0)) AS unpaid
FROM transaction t, transactionaccountingline tal
WHERE tal.transaction = t.id
  AND t.type = 'VendBill'
  AND t.posting = 'T'
  AND t.voided = 'F'
GROUP BY BUILTIN.DF(t.entity), t.tranid, t.trandate, t.duedate
HAVING SUM(NVL(tal.amountunpaid, 0)) <> 0
ORDER BY t.duedate
```

---

## Finance

### 22. Open posting periods
Needs: access to accounting periods.
```sql
SELECT ap.periodname, ap.startdate, ap.enddate, ap.closed, ap.isposting, ap.isquarter, ap.isyear
FROM accountingperiod ap
WHERE ap.closed = 'F' AND ap.isinactive = 'F'
ORDER BY ap.startdate
```
Quarter and year rows are summary periods. Filter `isposting = 'T'` for periods you can post to.

### 23. Chart of accounts
Needs: Account view access.
```sql
SELECT a.id, a.acctnumber, a.accountsearchdisplayname, BUILTIN.DF(a.accttype) AS type, a.isinactive
FROM account a
ORDER BY a.acctnumber
```

### 24. Posting lines for one account in a date range
Needs: access to the account and transactions. Multi-book accounts: add `AND tal.accountingbook = ?`.
```sql
SELECT t.tranid, t.trandate, BUILTIN.DF(t.type) AS type,
       tal.debit, tal.credit, tal.netamount
FROM transactionaccountingline tal, transaction t
WHERE tal.transaction = t.id
  AND tal.account = ?                                   -- params: [123, '2026-01-01', '2026-01-31']
  AND tal.posting = 'T'
  AND t.trandate BETWEEN TO_DATE(?, 'YYYY-MM-DD') AND TO_DATE(?, 'YYYY-MM-DD')
ORDER BY t.trandate, t.id
```

### 25. Consolidated amount (OneWorld) with BUILTIN.CONSOLIDATE
Needs: OneWorld, Multiple Currencies. Syntax is Oracle's documented seven-argument form. Verify the
output against a standard report for one period before using it.
```sql
SELECT BUILTIN.DF(tl.subsidiary) AS subsidiary,
       SUM(BUILTIN.CONSOLIDATE(tl.netamount, 'LEDGER', 'DEFAULT', 'DEFAULT', ?, ?, 'DEFAULT')) AS consolidated
FROM transactionline tl, transaction t
WHERE tl.transaction = t.id
  AND t.posting = 'T'
  AND t.trandate BETWEEN TO_DATE(?, 'YYYY-MM-DD') AND TO_DATE(?, 'YYYY-MM-DD')
GROUP BY BUILTIN.DF(tl.subsidiary)
```
Parameters in order: target subsidiary id, accounting period id, start date, end date. Oracle's example passes
a literal subsidiary `1` and period `396`. Whether `SUM` over `BUILTIN.CONSOLIDATE` is accepted in every
account is not stated in Oracle's page. Verify.

---

## People, roles and access

### 26. Active employees with supervisor
Needs: Employee view access.
```sql
SELECT e.entityid, e.firstname, e.lastname, e.email, e.title,
       s.entityid AS supervisor
FROM employee e
LEFT OUTER JOIN employee s ON s.id = e.supervisor
WHERE e.isinactive = 'F' AND e.giveaccess = 'T'
ORDER BY e.lastname, e.firstname
```
Tim Dietrich's employee query uses `IsInactive = 'F'` and `GiveAccess = 'T'`.

### 27. Roles per employee
Needs: Employee and Role view access (an administrator role is simplest in sandbox).
```sql
SELECT e.entityid, e.email, r.name AS role
FROM employee e, employeerolesforsearch er, role r
WHERE er.entity = e.id
  AND r.id = er.role
  AND e.isinactive = 'F'
  AND r.isinactive = 'F'
ORDER BY e.entityid, r.name
```
Oracle's REST page also shows `SELECT rolesforsearch FROM employee WHERE id = 13`, which returns a
comma-separated string of role ids in one column.

### 28. Permissions held by one role
Needs: Role view access.
```sql
SELECT rp.name AS permission, BUILTIN.DF(rp.permlevel) AS level
FROM rolepermissions rp
WHERE rp.role = ?
ORDER BY rp.name
```

---

## Scripts and customisation

### 29. Script deployments
Needs: view access to scripts and script deployments.
```sql
SELECT d.scriptid, d.title, BUILTIN.DF(d.script) AS script_name,
       d.isdeployed, d.status, d.loglevel
FROM scriptdeployment d
ORDER BY d.isdeployed DESC, d.scriptid
```
`BUILTIN.DF(d.script)` gives the script name without a join. Deployments with `isdeployed = 'T'`
and a `loglevel` of DEBUG are worth a look, since Debug logging adds log volume.

### 30. Custom record types
Needs: view access to custom record types.
```sql
SELECT r.scriptid, r.name, r.isinactive
FROM customrecordtype r
ORDER BY r.scriptid
```

### 31. Rows of a custom record
Needs: view access to that custom record type. The table name is the record's script id.
```sql
SELECT cr.id, cr.name, cr.isinactive,
       BUILTIN.DF(cr.custrecord_example_customer) AS customer
FROM customrecord_example cr
WHERE cr.isinactive = 'F'
ORDER BY cr.id
```
Verify the table name and the `name` column in the Records Catalog. Some custom record types have no name
column (numbering setups), and a forum thread reports time-of-day fields missing from custom record tables.

### 32. System notes for one record in a date window
Needs: access to system notes. Always filter by date, because Oracle advises against heavy system notes
queries.
```sql
SELECT sn.date, sn.name, sn.field, sn.oldvalue, sn.newvalue, sn.context
FROM systemnote sn
WHERE sn.recordid = ?                                    -- params: [123, '2026-01-01', '2026-01-31']
  AND sn.date BETWEEN TO_DATE(?, 'YYYY-MM-DD') AND TO_DATE(?, 'YYYY-MM-DD')
ORDER BY sn.date
```
`recordid` is the record's internal id. The same id can exist in several record types, so also filter on
`recordtypeid` once you know the value for your record (verify).

### 33. Recently modified files
Needs: Documents and Files access.
```sql
SELECT f.id, f.name, BUILTIN.DF(f.folder) AS folder, f.filetype, f.filesize, f.lastmodifieddate
FROM file f
WHERE f.lastmodifieddate >= CURRENT_DATE - 7
ORDER BY f.lastmodifieddate DESC
```

### 34. Open support cases
Needs: the Support (case management) feature and case view access.
```sql
SELECT sc.casenumber, sc.title, BUILTIN.DF(sc.company) AS company,
       BUILTIN.DF(sc.status) AS status, BUILTIN.DF(sc.priority) AS priority, sc.startdate
FROM supportcase sc
WHERE sc.isinactive = 'F'
ORDER BY sc.startdate DESC
```
Closed cases have a status label you can see with `BUILTIN.DF(sc.status)`. Filter on the status id once
you know it.

---

## Patterns

### 35. Bound parameters
Needs: nothing beyond access to the records you query.
Use `?` and `params` instead of string concatenation. Oracle's REST page shows
`"q": "SELECT * FROM item WHERE id BETWEEN ? AND ?", "params": ["-7", "0"]`. In `N/query`:
```js
query.runSuiteQL({ query: 'SELECT id FROM customer WHERE isperson = ?', params: [true] });
```

### 36. Long `IN` lists
Needs: nothing beyond access to the records you query.
Oracle: do not use more than 1,000 arguments in one `IN` clause. Split ids into chunks of 1,000 or less
and run one query per chunk, or load the ids into a custom record and join to it.

### 37. Incremental export without gaps
Needs: view access to the records exported.
Page with a unique order: `ORDER BY lastmodifieddate, id`. Store the highest `lastmodifieddate` you saw.
Next run asks `lastmodifieddate >= <stored value>` and de-duplicates on `id`.

### 38. Count first, then page
Needs: view access to the records counted.
```sql
SELECT COUNT(*) AS n FROM transaction t WHERE t.type = 'CustInvc' AND t.trandate >= TO_DATE(?, 'YYYY-MM-DD')
```
If `n` is under 5,000, one `runSuiteQL` is enough. Otherwise use `runSuiteQLPaged`.
