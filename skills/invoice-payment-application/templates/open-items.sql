-- Open invoices and unapplied payments (SuiteQL). Read-only.
-- Column names below are not confirmed against an Oracle page. Run SELECT * with
-- FETCH FIRST 5 ROWS ONLY on the transaction table in your account's Records Catalog first,
-- and rename any column that does not exist.

-- 1. Open invoices for one customer (replace 123 with a customer internal id)
SELECT t.id, t.tranid, t.trandate, t.duedate, BUILTIN.DF(t.status) AS status_label,
       t.foreigntotal, t.foreignamountunpaid
FROM transaction t
WHERE t.type = 'CustInvc'
  AND t.entity = 123
  AND t.foreignamountunpaid > 0
ORDER BY t.trandate;

-- 2. Payments with an unused (unapplied) amount
SELECT t.id, t.tranid, t.trandate, BUILTIN.DF(t.entity) AS customer,
       BUILTIN.DF(t.status) AS status_label,
       t.foreignpaymentamountused, t.foreignpaymentamountunused
FROM transaction t
WHERE t.type = 'CustPymt'
  AND t.foreignpaymentamountunused > 0
ORDER BY t.trandate;

-- 3. Status labels in use for invoices and payments
SELECT t.type, t.status, BUILTIN.DF(t.status) AS status_label, COUNT(*) AS n
FROM transaction t
WHERE t.type IN ('CustInvc', 'CustPymt', 'CustCred', 'CustDep')
GROUP BY t.type, t.status, BUILTIN.DF(t.status)
ORDER BY t.type, t.status;
