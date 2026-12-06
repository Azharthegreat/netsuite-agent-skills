-- System Notes queries for SuiteQL. Read only.
-- Column names are from third-party SuiteQL references and Oracle's System Note dataset field list.
-- Confirm them in the Records Catalog first. Run in sandbox. Always keep the date window.
-- Bind parameters (?) are shown in the order of the comments.

-- 1. History for one record. Params: record type id, record internal id, from date, to date.
SELECT
    sn.date,
    sn.field,
    sn.oldvalue,
    sn.newvalue,
    sn.name                    AS changed_by_id,
    BUILTIN.DF(sn.name)        AS changed_by,
    BUILTIN.DF(sn.role)        AS role_name,
    sn.context,
    sn.type
FROM systemnote sn
WHERE sn.recordtypeid = ?
  AND sn.recordid = ?
  AND sn.date BETWEEN TO_DATE(?, 'YYYY-MM-DD') AND TO_DATE(?, 'YYYY-MM-DD')
ORDER BY sn.date;

-- 2. Everything one user changed in a window. Params: employee internal id, from date, to date.
SELECT
    sn.date,
    BUILTIN.DF(sn.recordtypeid) AS record_type,
    sn.recordid,
    sn.field,
    sn.oldvalue,
    sn.newvalue,
    sn.context
FROM systemnote sn
WHERE sn.name = ?
  AND sn.date BETWEEN TO_DATE(?, 'YYYY-MM-DD') AND TO_DATE(?, 'YYYY-MM-DD')
ORDER BY sn.date DESC;

-- 3. Changes to one field across records of one type. Params: record type id, field label as stored, from date, to date.
-- The stored field text for standard fields can look like TRANDOC.KSTATUS and custom fields start
-- with a prefix such as CUSTENTITY_ (third-party observation). List distinct values first.
SELECT
    sn.date,
    sn.recordid,
    sn.oldvalue,
    sn.newvalue,
    sn.name AS changed_by_id,
    sn.context
FROM systemnote sn
WHERE sn.recordtypeid = ?
  AND sn.field = ?
  AND sn.date BETWEEN TO_DATE(?, 'YYYY-MM-DD') AND TO_DATE(?, 'YYYY-MM-DD')
ORDER BY sn.date DESC;

-- 4. Which contexts exist in a window (find script and integration changes). Params: from date, to date.
SELECT sn.context, COUNT(*) AS notes
FROM systemnote sn
WHERE sn.date BETWEEN TO_DATE(?, 'YYYY-MM-DD') AND TO_DATE(?, 'YYYY-MM-DD')
GROUP BY sn.context
ORDER BY notes DESC;

-- 5. Distinct type values. Params: from date, to date.
SELECT sn.type, COUNT(*) AS notes
FROM systemnote sn
WHERE sn.date BETWEEN TO_DATE(?, 'YYYY-MM-DD') AND TO_DATE(?, 'YYYY-MM-DD')
GROUP BY sn.type;

-- Record type ids: do not guess. A third-party article uses -9 and -30 in examples, and Oracle's
-- RecordRef page lists typeIds such as CUSTOMER -2, VENDOR -3, EMPLOYEE -4 and -30 for transaction types
-- that share it. They are not the same list. Find the value for your record by selecting
-- recordtypeid for a record you know:  SELECT DISTINCT recordtypeid FROM systemnote WHERE recordid = ? AND date >= ?

-- Saved search tip (UI): to get exactly "Change" and not Set or Unset, add this formula (Text) filter:
--   is change: {systemnotes.type}
