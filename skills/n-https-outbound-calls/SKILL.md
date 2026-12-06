---
name: n-https-outbound-calls
description: Writes and reviews SuiteScript 2.1 outbound HTTP calls with N/https (request, get, post, put, delete, and the promise forms): headers and body rules, the 5 second connect and 45 second payload timeouts, response code handling, bounded retries with backoff, governance cost, logging that does not leak secrets, and what works in client versus server scripts. Use when someone says "https.post fails", "SSS_REQUEST_TIME_EXCEEDED", "SSS_INVALID_HOST_CERT", "call an external API from NetSuite", "retry a failed https call", "https call from a client script", or "API key showing in the execution log".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# N/https outbound calls

An outbound call fails in four ways that look alike in the log: the host never answered in 5 seconds, the payload took over 45, the other side returned a 4xx or 5xx that the script treated as success, or the certificate was refused. Then someone adds a retry loop that doubles the cost, and the Authorization header ends up in the Execution Log. This skill builds the call, the status handling, the retry rule and the logging so those do not happen.

## When to use
- A script calls an external API, webhook or file endpoint.
- `https.*` throws `SSS_REQUEST_TIME_EXCEEDED`, `SSS_INVALID_HOST_CERT`, `SSS_INVALID_URL` or `SSS_REQUEST_LOOP_DETECTED`.
- A call returns a non-200 and the script carries on.
- A retry is wanted, or governance is running out because of calls.
- A credential or token appears in a log, or a client script needs to call a service.

## Workflow
1. **Pick the method.** `https.get`, `https.post`, `https.put`, `https.delete` for the common verbs, or `https.request({ method: https.Method.X, ... })` for the rest. Each has a `.promise` form. Every one costs 10 governance units. Use HTTPS only.
2. **Decide server or client.** The module's request methods run in client and server scripts. `createSecureString` and `SecureString` are server only. A client script call runs in the user's browser session, cannot use API Secrets, and Oracle notes it does not work in unauthenticated client-side contexts. Keep credentialed calls on the server.
3. **Build the request.** `url` must be a fully qualified `https://` address, and reserved characters are not escaped for you. `headers` is a plain object. `body` is a string for JSON (set `Content-Type: application/json`); an object body is accepted only for `application/x-www-form-urlencoded`. `body` is ignored on GET. Credentials come from API Secrets (see `suitescript-api-secrets`), not from the script text.
4. **Handle the response.** `response.code` is a number, `response.body` a string, `response.headers` read-only and case-insensitive (only the first of a repeated header is readable). Check `code` explicitly: Oracle's pages used here do not say that a 4xx or 5xx throws. (verify in your account) Parse JSON inside try/catch and check the shape.
5. **Classify the failure.** Network or timeout error thrown by NetSuite, retryable HTTP status (429, 500, 502, 503, 504), non-retryable status (400, 401, 403, 404, 422), or a success with a bad body. See `references/errors-and-retry.md`.
6. **Retry only what is safe.** At most 2 or 3 attempts, only for the retryable class, only for idempotent calls (GET, PUT, DELETE, or a POST carrying an idempotency key the provider honours). Each attempt costs 10 units. NetSuite server scripts have no sleep call, so a delay is a blocking wait that burns the script's time: keep it to a few seconds at most, or skip it and let the job retry later (Map/Reduce retry, or a re-queued scheduled script).
7. **Budget it.** Suitelet and user event 1,000 units (at most about 100 calls with nothing else), RESTlet 5,000, scheduled 10,000, Map/Reduce map invocation 1,000. One call per `map` invocation is the clean shape.
8. **Log safely.** Log method, host and path, status code, attempt number, elapsed time, record id. Never log headers, bodies of auth calls, query strings with keys, or tokens. See the redaction helper in the template.
9. **Test.** Sandbox, against the provider's test endpoint. Cover success, 401, 429 with `Retry-After`, 500, a timeout, a non-JSON body. Do not call a production endpoint that creates records or charges money without the user's approval.

Starting point: `templates/https-client.js`.

## Rules
- Timeouts: connecting longer than 5 seconds, or sending the payload longer than 45 seconds, ends the call. `SSS_REQUEST_TIME_EXCEEDED` is listed for `https.request`. You cannot set a longer timeout.
- Error codes documented for these methods: `SSS_INVALID_HOST_CERT` (untrusted or invalid certificate, failed security-level negotiation, or a malformed domain), `SSS_INVALID_URL`, `SSS_MISSING_REQD_ARGUMENT`, `SSS_REQUEST_LOOP_DETECTED` (a script calling itself through HTTP too many times).
- `multipart/form-data` file upload is documented as not supported. Oracle's own sample builds a multipart body by hand, so test before relying on either statement.
- A `Uint8Array` body works in SuiteScript 2.1 only and defaults to `application/octet-stream`.
- `credentials` takes GUIDs from credential fields and replaces them in the body before sending. Secrets from API Secrets travel as an `https.SecureString` in the URL, a header or a body built with `createSecureString`.
- Calls to other NetSuite scripts: use `https.requestSuitelet` or `https.requestRestlet`, not a hand-built URL.
- A 200 with an error inside the JSON is still an error. Check the provider's documented success shape.
- Do not retry a POST that creates something unless the provider documents an idempotency key. A timeout after the server accepted the request means a duplicate on retry.
- Logging: N/log truncates details over 3,999 characters, a company has up to 100,000 log calls per hour across all scripts, and a script that makes about 70,000 `log.debug` calls in 20 minutes has its log level raised automatically.
- Do not put the endpoint host, keys or tenant ids in code. Use script parameters for hosts, API Secrets for secrets.
- Do not call an external API from a User Event `beforeSubmit`. A slow or failed call blocks or aborts the save. Use `afterSubmit`, and for anything slow hand off to Map/Reduce.

## Output
1. The call wrapper with status handling, using the template.
2. The error classification table used and the retry policy (attempts, which statuses, wait).
3. The unit cost: calls times 10, against the script type's limit.
4. The log lines, with proof that no secret is in them.
5. A test list: success, 401, 429, 5xx, timeout, bad body.
6. A line for anything not verified.

## Example
Request: "Nightly script posts invoices to a partner API. It fails at random with SSS_REQUEST_TIME_EXCEEDED and sometimes posts the same invoice twice."

Answer shape: the timeout and the duplicate are one fault. The partner accepted the post, then the response was too slow, and a blind retry sent it again. Send an idempotency key (the invoice internal id) in a header if the partner supports one, otherwise ask the partner by `GET` whether the invoice exists before retrying. Move the loop to Map/Reduce with one call per `map`, let the framework retry on a thrown error, and log invoice id and status code only. Tested in sandbox against the partner's test endpoint.
