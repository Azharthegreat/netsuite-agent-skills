# Verify the estimate in your account

The report is a static estimate. The account is the authority. This page shows how to measure what a script really spends in a sandbox run and how to compare the two numbers. The tool never does this for you: it has no connection to NetSuite and does not read execution logs.

## 1. Log remaining usage at entry and exit

`runtime.getCurrentScript().getRemainingUsage()` returns the units left for the current execution. Reading it costs nothing. Log it first thing and last thing in the entry point; the difference is what the run spent.

```javascript
/**
 * @NApiVersion 2.1
 * @NScriptType UserEventScript
 */
define(['N/runtime', 'N/log'], (runtime, log) => {

    const afterSubmit = (context) => {
        const script = runtime.getCurrentScript();
        const startUnits = script.getRemainingUsage();
        let lines = 0;
        try {
            lines = doTheWork(context);          // the existing body of the entry point
        } finally {
            const endUnits = script.getRemainingUsage();
            log.audit({
                title: 'governance afterSubmit',
                details: JSON.stringify({
                    lines: lines,
                    start: startUnits,
                    end: endUnits,
                    used: startUnits - endUnits
                })
            });
        }
    };

    const doTheWork = (context) => {
        // ... returns the number of rows it processed
        return 0;
    };

    return { afterSubmit };
});
```

Points that matter:

- Use `try` and `finally` so the exit line is written even when the body throws. If the script dies with `SSS_USAGE_LIMIT_EXCEEDED` the `finally` block may not get to log, which is itself the answer: the run spent the whole limit.
- Log the row count next to the units. Without it you cannot work out the cost for each row.
- `startUnits` tells you the real limit for this script type in your account. Compare it with the limit in the report. If they differ, correct `scripts/limits.json`.
- Use `log.audit`, and check the Log Level on the deployment. A deployment set to Error drops audit lines.
- In a Map/Reduce script, log inside `map` or `reduce` to measure one invocation. Each invocation starts with a fresh budget.

## 2. Add a checkpoint inside the loop (optional)

To measure the cost for each row directly, log every N rows. Keep N large enough that the log does not flood.

```javascript
for (let i = 0; i < lineCount; i++) {
    processLine(i);
    if (i % 50 === 49) {
        log.debug({
            title: 'governance checkpoint',
            details: 'after ' + (i + 1) + ' lines, remaining ' + script.getRemainingUsage()
        });
    }
}
```

Two checkpoints give the slope: (remaining at line 50 minus remaining at line 100) divided by 50 is the units for each line.

## 3. Run it in sandbox with two sizes

Run the script against a small record and a large one. Two runs separate the fixed cost from the cost for each row.

| Run | Rows | Units used |
|---|---:|---:|
| A | 20 | used_A |
| B | 100 | used_B |

```
per row = (used_B - used_A) / (100 - 20)
fixed   = used_A - per row x 20
```

With the sample fixture the estimate predicts 190 units for 20 lines and 830 for 100 lines: per row 8, fixed 30.

## 4. Read the execution log

- Open the script deployment record and look at the **Execution Log** subtab, or use the script execution log list in the account, filtered by script and date.
- Find the `governance` audit lines and copy `lines` and `used`.
- An `SSS_USAGE_LIMIT_EXCEEDED` entry with no exit line means the run hit the limit before finishing. Rerun with fewer rows to get a measurable figure.

If the account has the Application Performance Management SuiteApp installed, its script views are another place to look for usage. Whether it is available depends on the account.

## 5. Compare with the estimate

| What you see | Likely reason | What to do |
|---|---|---|
| Measured is within a few units of the estimate | The table and the code agree | Record both numbers. Use the measured per row figure to set the safe row count. |
| Measured per row is lower | A branch inside the loop does not run on every pass, or an assumed call was priced at the transaction rate | Nothing to fix. The estimate leans high by design. |
| Measured per row is higher | A call the tool did not see: a cross-file helper, a callback passed by name, a governed method on an untracked object, or a cost that changed in a release | Read `references/analyzer-limits.md`, find the missing call, and add it to the estimate. If a unit cost changed, update `scripts/costs.json` with the new value and date. |
| Measured fixed cost is higher | Module-level code, or governed calls before the loop in a helper that was not followed | Same as above |
| `startUnits` differs from the report limit | The limit for this script type differs from the table | Update `scripts/limits.json` and rerun the tool |
| Run B fails, run A passes | The limit is between the two sizes | The estimate was pointing the right way. Apply a fix pattern and measure again. |

## 6. State the result honestly

When you report back, keep the two kinds of number apart:

- "Static estimate: 30 fixed, 8 for each line, safe up to 121 lines."
- "Measured in sandbox on 2 runs: 30 fixed, 8 for each line."

Until a sandbox run has been done, only the first sentence is true. Do not describe the estimate as measured, and do not say a script cannot fail on usage: a record with more lines than anyone planned for, a helper the analyzer could not follow, or a cost change in a release can all move the real figure.

## 7. Remove or lower the logging afterwards

Leave the entry and exit lines in at audit level if the team wants ongoing visibility. Remove the loop checkpoints, or drop them to debug level and set the deployment Log Level above Debug, so production logs stay readable.
