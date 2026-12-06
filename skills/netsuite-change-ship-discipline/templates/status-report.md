# Status words and the report shape

Use one of these words, and only when its condition is true.

| Status | True when |
|---|---|
| Investigating | Cause not yet established from evidence |
| Cause found | Cause stated with evidence; no change made yet |
| Implemented | Change set written and committed; nothing deployed |
| Deployed to sandbox | One deploy done; verification not finished |
| Failed in sandbox | At least one table row FAIL; next hypothesis written |
| Ready for QA | Every row PASS in the sandbox with evidence, no "Not verified" that matters, release note written |
| Approved | The user approved production deploy for this change set |
| Deployed to production | Production deploy finished |
| Done | Smoke checks passed in production with evidence |
| Rolled back | Previous state restored and checked |

"Fixed" and "done" are never used for anything short of the last two rows.

## Report shape (keep it short)

```
Status: Ready for QA
Change: <one line>   Change set: <commit or file list>
Sandbox <account>, deployed <time>, role <role>
Tests: 9 rows, 9 PASS, 0 FAIL, 0 Not verified   (table: <link>)
Cause: <one line with the evidence>
Not tested: <list or "none">
Next: <the one decision needed from the user>
```

## Failed-run report shape

```
Status: Failed in sandbox
Row TC-05 FAIL: expected 24.00, got 23.99 (screenshot <name>)
Evidence points to: <observation>
Hypothesis 2 of max 2: <statement>, would be disproved by <observation>
Not redeploying until the change set differs from the last one.
```

## What not to write
- "Should work now", "looks good", "fixed on my side".
- A pass count without the table.
- A production claim from a sandbox result.
