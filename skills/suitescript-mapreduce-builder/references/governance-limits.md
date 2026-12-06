# Map/Reduce governance limits by stage

All values below were read from Oracle's NetSuite Help Center (see `sources.md`). Limits change between releases, so recheck the pages for a production design.

## Hard limits per function invocation

Exceeding one throws `SSS_USAGE_LIMIT_EXCEEDED`. The limits apply to each invocation of the entry point, not to the whole execution.

| Stage | Usage units | Time | Instructions | What happens when exceeded |
|---|---|---|---|---|
| getInputData | 10,000 | 60 minutes | 1 billion | Invocation ends, the stage exits, the job goes straight to summarize |
| map | 1,000 | 5 minutes | 100 million | Invocation ends even if the current key/value pair is unfinished. Jobs in Processing status normally finish; jobs in Pending status are canceled immediately. Retry for the same pair is configurable |
| reduce | 5,000 | 15 minutes | 100 million | Oracle's table does not state the response for reduce. Treat it like map |
| summarize | 10,000 | 60 minutes | 1 billion | Script stops executing |

## Hard limit on persisted data

- 200 MB at any time. Error: `PERSISTED_DATA_LIMIT_FOR_MAPREDUCE_SCRIPT_EXCEEDED`.
- Persisted data is the sum of: keys and values not yet mapped, keys and values not yet reduced, and values written as results in reduce. Items already processed stop counting.
- Search results returned by `getInputData` count. Many columns increase usage "significantly".
- On breach the script ends the current invocation, leaves the stage and moves to summarize. The error cannot occur in summarize.

## Key and value size

| Item | Limit | Error |
|---|---|---|
| Key (mapContext, reduceContext) | 3,000 characters | `KEY_LENGTH_IS_OVER_3000_BYTES` |
| Value | 10 MB | `VALUE_LENGTH_IS_OVER_10_MB` |

Dynamically built strings can exceed these. Pass data in values, not keys.

## Soft limits (cause a yield, never interrupt a function)

- 10,000 usage units per map or reduce job, checked after each function invocation.
- Yield After Minutes: default 60, configurable 3 to 60, checked after each function invocation.
- On yield the job ends gracefully and a new job takes its place with the same priority and a later timestamp.
- Time and usage of scripts and workflows triggered by your job (for example User Event scripts) do not count toward the map/reduce limits.
- No limit exists on the total duration of a deployment instance, and you cannot set one.
- You cannot force a yield from SuiteScript 2.1.

## Cost of common calls inside a stage

From Oracle's SuiteScript 2.1 API governance table. Record cost is shown as transaction / custom record / other record.

| Call | Units |
|---|---|
| `record.load`, `record.create`, `record.transform`, `record.copy`, `record.submitFields` | 10 / 2 / 5 |
| `Record.save`, `record.delete` | 20 / 4 / 10 |
| `search.create`, `Search.run()` | 0 |
| `Search.runPaged()` | 5 |
| `ResultSet.each`, `ResultSet.getRange` | 10 |
| `search.lookupFields` | 1 |
| `Query.run`, `Query.runPaged`, `query.runSuiteQL`, `query.runSuiteQLPaged` | 10 |
| `file.load` | 10 |
| `File.save`, `file.delete` | 20 |
| `file.create` | 0 |
| `email.send` | 20 |
| `email.sendBulk` | 10 |
| `https.request`, `http.request` | 10 |
| `runtime.*`, `Script.getParameter`, `Script.getRemainingUsage` | 0 |

## Worked budgets

- Map, 1,000 units, load plus save of a transaction: 10 + 20 = 30 units, so at most 33 per call. One record per map call is the normal design.
- Map, `submitFields` on a transaction: 10 units, so at most 100 per call, but map handles one row per call anyway.
- Reduce, 5,000 units, `submitFields` on a transaction in a loop: at most 500 per call. Leave a reserve and defer the rest when `getRemainingUsage()` is low.
- Reduce, custom records at 2 units for `submitFields`: 2,500 per call at most, still far above what a single key should carry.

## Not verified

- Oracle's page for `Script.getRemainingUsage()` has no note on how it behaves inside map/reduce. The template uses it as a guard. Confirm in a sandbox that the value drops per invocation as expected.
- Reduce time and instruction limits are as listed in Oracle's table; the response for reduce is not stated there.
