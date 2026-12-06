-- Customer deposit balances (SuiteQL). Read-only.
-- Column names and type codes below are not confirmed against an Oracle page.
-- Confirm in the SuiteQL Records Catalog and run query 1 first to see the type codes in use.

-- 1. Transaction type codes and status labels for deposit-related records
SELECT t.type, t.status, BUILTIN.DF(t.status) AS status_label, COUNT(*) AS n
FROM transaction t
WHERE t.type IN ('CustDep', 'DepAppl', 'CustRfnd')
GROUP BY t.type, t.status, BUILTIN.DF(t.status)
ORDER BY t.type, t.status;

-- 2. Deposits for one customer (replace 123 with a customer internal id)
SELECT t.id, t.tranid, t.trandate, BUILTIN.DF(t.status) AS status_label,
       t.foreigntotal
FROM transaction t
WHERE t.type = 'CustDep'
  AND t.entity = 123
ORDER BY t.trandate;

-- 3. Deposit applications for one customer
SELECT t.id, t.tranid, t.trandate, t.foreigntotal
FROM transaction t
WHERE t.type = 'DepAppl'
  AND t.entity = 123
ORDER BY t.trandate;

-- Compare the totals of 2 and 3, and check them against the Customer Deposit Balance on the
-- customer's Financial subtab. Sign conventions and currency columns can differ, so verify.
