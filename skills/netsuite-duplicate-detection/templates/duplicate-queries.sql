-- Duplicate finders for SuiteQL. Read only. Run in sandbox first.
-- Table and column names (customer, vendor, contact, email, companyname, isinactive, datecreated)
-- come from the standard analytics data source. Confirm them in the Records Catalog.
-- Oracle states GROUP BY, HAVING, subqueries and COUNT, LOWER, NVL are usable in SuiteQL.
-- Whether TRIM is supported is not confirmed in Oracle's function list. LTRIM and RTRIM are.

-- 1. Customers sharing the same email (case-insensitive). Active records only.
SELECT LOWER(c.email) AS email_key, COUNT(*) AS records
FROM customer c
WHERE c.email IS NOT NULL
  AND NVL(c.isinactive, 'F') = 'F'
GROUP BY LOWER(c.email)
HAVING COUNT(*) > 1
ORDER BY records DESC;

-- 2. The records inside those groups (review each group before any merge).
SELECT c.id, c.entityid, c.companyname, c.email, c.datecreated
FROM customer c
WHERE LOWER(c.email) IN (
    SELECT LOWER(c2.email)
    FROM customer c2
    WHERE c2.email IS NOT NULL
      AND NVL(c2.isinactive, 'F') = 'F'
    GROUP BY LOWER(c2.email)
    HAVING COUNT(*) > 1
)
ORDER BY LOWER(c.email), c.datecreated;

-- 3. Customers sharing company name (case-insensitive). Names are weaker evidence than email or tax number.
SELECT LOWER(c.companyname) AS name_key, COUNT(*) AS records
FROM customer c
WHERE c.companyname IS NOT NULL
  AND NVL(c.isinactive, 'F') = 'F'
GROUP BY LOWER(c.companyname)
HAVING COUNT(*) > 1
ORDER BY records DESC;

-- 4. Vendors sharing email.
SELECT LOWER(v.email) AS email_key, COUNT(*) AS records
FROM vendor v
WHERE v.email IS NOT NULL
  AND NVL(v.isinactive, 'F') = 'F'
GROUP BY LOWER(v.email)
HAVING COUNT(*) > 1
ORDER BY records DESC;

-- 5. Contacts sharing email.
SELECT LOWER(ct.email) AS email_key, COUNT(*) AS records
FROM contact ct
WHERE ct.email IS NOT NULL
  AND NVL(ct.isinactive, 'F') = 'F'
GROUP BY LOWER(ct.email)
HAVING COUNT(*) > 1
ORDER BY records DESC;

-- 6. Transaction counts for the records in one group (pick the primary). Params: id list of the group.
SELECT t.entity AS customer_id, COUNT(*) AS transactions
FROM transaction t
WHERE t.entity IN (123, 456)
GROUP BY t.entity
ORDER BY transactions DESC;

-- Mailbox triage: groups whose key starts with a generic mailbox (info@, accounts@, sales@) are often
-- different companies sharing a mailbox, not duplicates. Review them separately, or add the domain
-- to Excluded Domains on the Duplicate Detection page.

-- Saved search equivalent (UI, no SQL):
--   Customer search. Results tab: Email, grouped (Summary Type Group). Internal ID, summary type Count.
--   Criteria > Summary tab: Count of Internal ID, greater than 1.
--   Add the Inactive = No filter.
