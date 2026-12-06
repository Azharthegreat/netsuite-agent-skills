---
name: restlet-api-designer
description: Design and write a SuiteScript 2.1 RESTlet that an outside system can call safely: verb handlers, input validation, one JSON envelope, error mapping, idempotency keys, governance checks, content types, auth choice and the deployment URL. Use when someone says "write a RESTlet", "RESTlet returns 200 on error", "RESTlet POST creates duplicates", "RESTlet 415", "call a RESTlet from Node or Python", or "design an API on NetSuite".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# RESTlet API designer

A RESTlet is easy to write and easy to get wrong in ways that only show up under load: a caught
error comes back as HTTP 200, a retried POST creates a second record, a script dies at 5,000
units halfway through a save, and every client invents its own error shape. This skill fixes the
shape of the API before any code is written.

## When to use
- A new integration needs a custom endpoint on NetSuite.
- An existing RESTlet returns inconsistent errors, duplicates records on retry, or times out.
- A client team asks "how do we call this from Node or Python".

## Workflow
Writing the script and the spec is fine. Deploying a script, creating records, or running it
against a real account stops and asks the user first. Sandbox before production.

1. **Write the contract first.** For each verb, list: purpose, inputs (where they arrive), output
   data, error cases. Use `references/envelope-and-errors.md` for the envelope and status table.
2. **Choose the verbs and where input goes.** `get` and `delete` receive URL parameters (all
   strings). `post` and `put` receive the request body. Entry points receive only the parsed
   parameters or body, so put the idempotency key and any request metadata in the body, not in a
   header.
3. **Set the content type rule.** Require `Content-Type: application/json` on `post` and `put`.
   If a required header is missing NetSuite answers 415. The response format follows the request
   format, and with no request body a returned value defaults to plain text, so have clients send
   `Content-Type: application/json` on `get` too.
4. **Validate every input** before touching a record: type, range, length, required, unknown
   fields rejected. Reject with `VALIDATION_ERROR` and a list of field problems.
5. **Wrap every handler** in one function that catches everything, maps known NetSuite error
   names to a body status and code, hides unknown errors behind `INTERNAL_ERROR` plus a request
   id, and writes the real detail with `log.error`. The template does this.
6. **Make writes idempotent.** `post` takes an `idempotencyKey`; the first call stores the
   response, a repeat returns it without a second write. See `references/idempotency-record.md`.
   Say plainly to the user that this is not atomic (see Rules).
7. **Budget governance.** A RESTlet gets 5,000 usage units per call. Log
   `runtime.getCurrentScript().getRemainingUsage()` in the response meta while developing, check
   it before a write, and cap page sizes. Anything that may need more than one call's budget
   belongs in a Map/Reduce script that the RESTlet only triggers.
8. **Pick authentication.** Prefer OAuth 2.0 (see the `netsuite-oauth2-m2m-setup` skill).
   Token-based authentication (OAuth 1.0a, HMAC-SHA256) still works. The calling user's role must
   be allowed by the deployment audience and must hold the permissions for what the script does.
   Use a dedicated least-privilege role.
9. **Deploy.** Upload the file, create the script record, create the deployment, set status
   Released (a Testing deployment cannot be called from outside NetSuite), set the audience, set a
   log level. Copy the external URL from the deployment record. Stop and ask the user before any
   deploy. Pattern: `https://<accountID>.restlets.api.netsuite.com/app/site/hosting/restlet.nl?script=<id>&deploy=<id>`.
10. **Test with curl before any client code.** One call per verb, plus one bad input, one missing
    key, one replay of the same idempotency key. Confirm the response body is JSON in your
    account (see Rules on object returns).
11. **Hand over the client.** `references/calling-from-node-python.md` has working snippets that
    check `ok` in the body, retry only safe calls, and reuse the idempotency key on retry.

## Rules
- A caught error returns HTTP 200; an unhandled runtime error returns 400. So the success flag
  and a numeric `status` live in the body, and clients must check `ok`, not just the HTTP code.
  Other codes come from the platform: 401 no valid login, 403 invalid domain, 404 RESTlet not at
  that URL, 405 method without an entry point, 415 unsupported content type, 503 database
  offline.
- Concurrency is limited per account and counts web services and RESTlet requests together. A
  rejected request carries `SSS_REQUEST_LIMIT_EXCEEDED`. Clients need backoff with jitter.
- Strings in and out are guaranteed to 10 MB each. Keep payloads far smaller; paginate.
- Usage limit is 5,000 units per RESTlet call. A script that runs out is terminated, which you
  cannot catch. Check before writing, not after.
- Known costs (Oracle docs): `record.load` 10 units for transactions, 5 for most other records, 2
  for custom records; `https.requestRestlet` 10. Measure the rest with `getRemainingUsage()`
  and do not guess.
- SuiteScript 2.1 does not add `JSON.stringify` to what `post` returns (2.0 did). Do not
  double-encode. With `Content-Type: application/json` a returned JSON string may arrive as an
  object on the client in 2.1. Test once with curl in your account and fix the client to match.
- A custom record has no atomic insert-if-absent. Two simultaneous calls with the same new
  idempotency key can both pass the lookup. For payments, stock moves and anything money-like,
  also make the target operation idempotent (look up by external ID first, upsert by a business
  key) and do not rely on the key record alone.
- `get` parameters are strings: convert and validate. `0` and empty strings need explicit
  handling.
- Never return stack traces or internal record IDs in error messages the caller did not ask for.
- Never accept a record type or field list from the caller and pass it straight to `N/record`.
  Whitelist.
- A RESTlet acts with the permissions of the role it authenticated with (verify in your
  account), so test with the integration role, not your own administrator role.

## Output
- `contract.md` style spec: verbs, inputs, outputs, error codes.
- The script, based on `templates/restlet_template.js`, with the record and fields swapped in.
- Deployment checklist with the URL pattern (placeholders) and the role and audience to set.
- Curl commands for each verb, then Node and Python client snippets.
- A "not verified" list: anything depending on account setup or record fields you cannot see.

## Example
Request: "We need an endpoint where our order system creates a customer deposit record and can
safely retry."

Answer shape: contract table (POST create, GET by id, no DELETE); the template with the record
type replaced; `idempotencyKey` required on POST; note that retries within the same key return the
stored result with `meta.replayed: true`; a warning that deposits are money-like, so also look up
by the order system's external ID before saving; curl commands; deploy steps that stop for the
user's yes; client snippet that retries on `RATE_LIMITED` and `BUDGET_LOW` only.
