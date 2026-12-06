# Evidence guide

What to read before you form a hypothesis, and what counts as proof afterwards.

## Reading, in order of cost
1. **Script Execution Log** on the script deployment (Execution Log subtab), or Customization >
   Scripting > Script Execution Logs across scripts. Oracle states these logs are kept for
   about 30 days and may be purged earlier at high volume; copy what you need into the ticket.
   The deployment's Log Level decides what is written: raise it before reproducing, lower it
   after.
2. **System notes** on the affected record: who or what changed a field and when.
3. **The script deployment record**: status (Testing or Released), audience, event types,
   execution context filters, run-as role where it exists.
4. **The record itself** in view mode, with the field values the script reads.
5. **Browser network panel** for storefront and Suitelet or RESTlet calls: the request, the
   response body, the status. For RESTlets remember a caught error is HTTP 200 with the error in
   the body.
6. **The saved search or SuiteQL result** that shows the population affected.
7. **The deployed file** in the File Cabinet: confirm the version you think is live is the one
   there.

## Hypothesis format
`Cause: <one sentence>. Evidence for: <observation>. Would be disproved by: <observation>.`
Test it by reading or by a read-only action. Only change code when the hypothesis survives.

## What counts as evidence
| Claim | Acceptable evidence |
|---|---|
| A field has a value | Record ID plus a screenshot of the field, or a search result row with the ID |
| A script ran | Execution Log entry with timestamp and the deployment |
| A script did not run | Absence in the log at the right log level and the right execution context, plus the deployment status |
| An email was sent or not | The received message headers, or the email record on the entity's Communication subtab |
| A UI behaviour | Screenshot with URL and time, plus the network response if data was involved |
| A deploy happened | Deploy log output, and the object's modified date in the account |
| A permission problem | The role's permission list and the exact error text |

## Debug logging hygiene
- Log request IDs and record IDs, not personal data.
- Turn the log level back down after testing.
- The SuiteScript Debugger's output does not appear on the deployment's Execution Log subtab, so
  do not look for it there.
