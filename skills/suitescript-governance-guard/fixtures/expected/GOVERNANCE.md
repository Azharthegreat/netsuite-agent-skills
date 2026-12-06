# SuiteScript governance report: static estimate, verify in your account

The numbers below come from reading the source, not from running it. Unit costs were checked on 2026-11-13 and limits on 2026-11-13 against the NetSuite help topics named in costs.json and limits.json. Nothing here was measured in NetSuite, and a cost or limit may have changed since those dates.

- Result: **FAIL** (exit code 2)
- Entry points: 1 (0 PASS, 0 WARN, 1 FAIL) in 1 file(s)
- Assumed rows per loop: 400 (--assume-rows)

## Summary

| File | Script type | Entry point | Limit | Fixed | Per iteration | Max safe iterations | Units at 400 rows | Verdict |
|---|---|---|---:|---:|---:|---:|---:|---|
| ue_so_lines.js | UserEventScript | afterSubmit | 1,000 | 30 | 8 | 121 | 3,230 | FAIL |

## ue_so_lines.js

Script type: UserEventScript. API version: 2.1.

### afterSubmit: FAIL

- Limit: 1,000 units (User Event)
- Fixed: 30 units. Per iteration: 8 units.
- Max safe iterations: 121
- At 400 rows: 30 + 8 x 400 = 3,230 units (323 percent of the limit)
- Why FAIL: 3,230 units at 400 rows is over the limit of 1,000

| Line | Call | Units | Counted as | Detail |
|---:|---|---:|---|---|
| 20 | record.load | 10 | fixed | salesorder, transaction rate |
| 34 | record.load | 5 | per iteration | inventoryitem, other rate |
| 38 | search.lookupFields | 1 | per iteration |  |
| 45 | record.submitFields | 2 | per iteration | customrecord_line_audit, custom rate |
| 59 | Record.save | 20 | fixed | salesorder, transaction rate |

### Findings

- **GOV001** at line 34, reached from afterSubmit: record.load in a loop, used only to read fields. record.load runs inside a loop and 'item' is only read with getValue or getText. search.lookupFields reads the same fields for 1 unit, and one search before the loop reads them for every row at once. Fix pattern: lookupFields, or hoist the search and build a lookup map.

## How to read this

- Fixed units are spent once per run. Per iteration units are spent once per loop pass. Max safe iterations is floor((limit - fixed) / per iteration).
- Per page units are spent once for each page of a search that is read page by page: pages = rows / page size, rounded up. Max safe iterations then is the largest row count whose total stays within the limit.
- Every loop is assumed to run the same number of times (400). A branch inside a loop is counted as if it always runs.
- ASSUMED rows were priced on the assumption named in the Detail column, the highest rate where rates differ, because a record type, task type, receiver or page size could not be read from the code. UNRESOLVED rows are calls into a module that was not followed, and NOT IN TABLE rows are calls into an N/ module that costs.json does not list: their units are missing from the totals.
- Nested rows are counted once per outer pass. Their real cost grows with the product of both loop counts, so an entry point with nested rows is never reported as PASS.
- Governed calls listed as not reached from an entry point are in no total. An entry point in a file with such calls is never reported as PASS.
- Confirm in a sandbox by logging remaining usage at entry and exit and comparing with this estimate.
