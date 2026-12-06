# Sources

Oracle NetSuite Help Center (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- Script Type Usage Unit Limits (user event 1,000, Map/Reduce per invocation, scheduled 10,000, RESTlet 5,000,
  Suitelet 1,000): `section_N3351480.html`
- Map/Reduce Governance (getInputData 10,000, map 1,000, reduce 5,000, summarize 10,000 units, yielding, key and value
  size errors): `section_4480364878.html`
- Map/Reduce Script Error Handling (restart after interruption, uncaught error default, check for a restart to avoid
  duplicate processing): `section_1499299768.html`
- Configuration Options for Handling Map/Reduce Interruptions (`retryCount` 0 to 3, `exitOnError` default false,
  config example): `section_1517279521.html`
- N/https governance (10 units per request method): `section_157072844224.html`
- N/https Module and request methods (timeouts, error names, SecureString): `section_4418229131.html`,
  `section_4567628658.html`
- N/task Module (tasks always run asynchronously, `MapReduceScriptTask.submit`): `section_4345787858.html`.
  The 20 unit cost of `submit` is taken from the sibling skill `n-task-orchestration`.
- SuiteScript 2.x User Event Script Reference and entry points (afterSubmit runs after the write, types create, edit,
  xedit, delete): `section_1512408780.html`, `section_4490073437.html`
- How User Event Scripts are Executed: `section_1512409310.html`
- User Event Script Best Practices (commit-dependent work belongs in afterSubmit): `chapter_N3361453.html`
- Map/Reduce Script Deployment Record (Concurrency Limit, deployment settings): `section_1509578980.html`
- Execution Context Types (to branch on UI, CSV import, web services): `section_157960811083.html`
- Retrying Failed Web Services Requests (wait then retry, handle retries asynchronously): `bridgehead_1509974866.html`

Sibling skills that carry the verified details this one relies on: `n-https-outbound-calls` (timeouts, retry safety),
`suitescript-api-secrets` (`createSecureString` with `custsecret` ids), `n-task-orchestration` (submitting tasks),
`suitescript-mapreduce-builder`.

Design guidance in this skill (outbox record, coalescing, state payloads, idempotency key shape, minute-based backoff,
loop guards) is general integration practice, not an Oracle statement. Items marked "verify in your account":
behaviour of an error thrown inside `afterSubmit`, handling of a duplicate external id on a custom record, whether
overlapping runs of one Map/Reduce deployment queue or skip, and the receiver's idempotency header support.

Verified against the pages above on the date this skill was written.
