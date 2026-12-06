-- Sales orders by status (SuiteQL). Read-only.
-- Confirm column names in the SuiteQL Records Catalog of your account.
-- N/query runSuiteQL returns at most 5,000 rows per call. Page with runSuiteQLPaged for more.

-- 1. Discovery: which status letters and labels exist in this account
SELECT t.status, BUILTIN.DF(t.status) AS status_label, COUNT(*) AS orders
FROM transaction t
WHERE t.type = 'SalesOrd'
GROUP BY t.status, BUILTIN.DF(t.status)
ORDER BY orders DESC;

-- 2. Orders in one status (replace the letter with one returned by query 1)
SELECT t.id, t.tranid, t.trandate, BUILTIN.DF(t.entity) AS customer,
       BUILTIN.DF(t.status) AS status_label, t.foreigntotal
FROM transaction t
WHERE t.type = 'SalesOrd'
  AND t.status = 'B'
ORDER BY t.trandate;

-- 3. Open lines on orders still waiting for fulfillment
-- Sales order line quantity is stored negative (Oracle's N/query example multiplies it by -1), so ABS() is used.
SELECT t.tranid, tl.id AS line_id, BUILTIN.DF(tl.item) AS item,
       ABS(tl.quantity) AS ordered_qty, tl.isclosed
FROM transaction t
JOIN transactionline tl ON tl.transaction = t.id
WHERE t.type = 'SalesOrd'
  AND t.status = 'B'
  AND tl.mainline = 'F'
  AND NVL(tl.isclosed, 'F') = 'F'
ORDER BY t.tranid, tl.id;
