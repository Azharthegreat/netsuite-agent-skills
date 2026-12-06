# Migration checklist

Copy per integration. Tick only what was observed.

## A. Discovery
- [ ] Integration name, owner, vendor or in-house, purpose.
- [ ] SOAP endpoint version in use (WSDL version in the client).
- [ ] Authentication today: TBA with `TokenPassport`, or user credentials.
- [ ] Operations called and their volume per day.
- [ ] Record types read and written, including custom records, custom fields and sublists.
- [ ] Peak concurrent requests and run schedule.
- [ ] Error handling, retry rules and who is alerted.
- [ ] Data that depends on SOAP search columns, saved searches or `getDeleted`.

## B. Design
- [ ] Each operation mapped (`operation-mapping.md`) and marked direct, changed or gap.
- [ ] Each record type confirmed in the metadata catalog for the integration role.
- [ ] Gaps assigned: SuiteQL, dataset, RESTlet, or drop with the owner's agreement.
- [ ] Authentication target chosen: OAuth 2.0 (client credentials for server to server). New integration record, new
      role, least privilege.
- [ ] Idempotency plan: external ids for upserts, `X-NetSuite-idempotency-key` for async submits.
- [ ] Throughput plan: batch size (at most 100), parallelism, backoff for 429, share of the account concurrency pool.
- [ ] Error mapping from SOAP faults to REST `o:errorCode` values.
- [ ] Data mapping for references, sublists, enums, dates, custom fields (checked against the metadata catalog).

## C. Build and test in sandbox
- [ ] New integration record and mapping created in the sandbox (sandbox refresh clears OAuth and TBA setup).
- [ ] REST client built, auth tested with a read before any write.
- [ ] Parallel run on the same inputs. Compare ids, field values, line counts and rejects.
- [ ] Negative tests: bad field value, missing mandatory field, unknown external id, 429.
- [ ] Volume test at expected peak.
- [ ] Items still unverified written down.

## D. Cutover (each step needs the user's approval)
- [ ] Window agreed, rollback path kept switchable.
- [ ] Production integration record, role and credentials created by the user, secrets stored outside the repository.
- [ ] First production run with a small, reversible scope. Counts compared with the SOAP run.
- [ ] Monitoring: error rate, 429 count, job failures, record counts.

## E. Decommission
- [ ] Old integration record disabled, tokens revoked, roles trimmed.
- [ ] WSDL files, client libraries and secrets removed.
- [ ] Runbook and ownership updated.
- [ ] Remaining SOAP consumers re-listed with their dates against the removal timeline.
