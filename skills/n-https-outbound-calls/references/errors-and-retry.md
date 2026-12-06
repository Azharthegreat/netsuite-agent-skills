# Errors, status codes and retry policy

## Errors NetSuite raises (documented for https.request, get, post)

| Code | Thrown when | Retry? |
|---|---|---|
| `SSS_REQUEST_TIME_EXCEEDED` | Connect over 5 seconds or payload send over 45 seconds | Only if the call is idempotent. The other side may have received the request. |
| `SSS_INVALID_HOST_CERT` | Untrusted, unsupported or invalid certificate, the client and server cannot agree a security level, or the domain name is malformed (63 characters or fewer, letters, digits and hyphens, starts with a letter, ends with a letter or digit) | No. Fix the endpoint or certificate. |
| `SSS_INVALID_URL` | The URL is not a fully qualified HTTP or HTTPS URL | No. |
| `SSS_MISSING_REQD_ARGUMENT` | `url` missing (or `method` for `request`, or `body` for `post`) | No. |
| `SSS_REQUEST_LOOP_DETECTED` | A script calls itself through HTTP or HTTPS beyond the allowed limit | No. |

`https.post` also lists `body` as required. For `https.request` the method is required and `body` is ignored unless the method is PUT, POST or PATCH.

## HTTP status classes (from the remote service)

NetSuite hands these back in `response.code`. The Oracle pages used here do not document whether a 4xx or 5xx is thrown or returned, so treat both as possible and write the wrapper to handle each. (verify in your account)

| Status | Meaning | Action |
|---|---|---|
| 200, 201, 202, 204 | Success (check the body shape for APIs that return errors inside a 200) | Continue |
| 400, 422 | The request is wrong | Log the id, fix the data, do not retry |
| 401 | Credential rejected or expired | Stop the job. Do not retry in a loop: some providers lock the account |
| 403 | Not allowed | Stop. Check scopes and IP allow-lists |
| 404 | Not found | Treat as data, not retry |
| 409 | Conflict, often a duplicate | Read the existing record, treat as success if it matches |
| 429 | Rate limited | Retry after the `Retry-After` header if present, otherwise defer the work |
| 500, 502, 503, 504 | Server fault | Retry a small number of times if idempotent, then defer |

## Retry policy

- Attempts: 3 at most in one run. Each costs 10 units.
- Wait: NetSuite server scripts have no sleep function. A busy wait keeps the script alive and counts against its time. Use it only for a short pause (1 to 3 seconds), or skip it.
- Better than waiting: defer. In Map/Reduce, throw so the framework can retry the key. In a scheduled script, leave the item unprocessed and let the next pass or the next night pick it up. In a Suitelet, tell the user it failed and keep the data.
- Backoff shape when you do wait: base 1 second, double each time, add a small random amount, cap at 5 seconds.
- Idempotency: GET, PUT and DELETE are repeatable by design. POST is not, unless the provider takes an idempotency key (a header or a field) and returns the first result for a repeated key. Use the NetSuite record internal id as the key.
- Never retry on 4xx other than 408 or 429.

## Client versus server

| | Server script | Client script |
|---|---|---|
| `https.request`, `get`, `post`, `put`, `delete` and `.promise` | Yes | Yes, but not in unauthenticated client-side contexts |
| `https.requestRestlet`, `requestSuitelet` | Yes | `.promise` forms are listed for client and server |
| `https.createSecureString`, `SecureString`, API Secrets | Yes | No |
| Runs as | The script's role | The user's browser |
| Where keys can live | API Secrets | Nowhere safe: do not put a key in client code |

Governance: 10 units per request in both. Client scripts have 1,000 units.

## Logging without leaking

- Log: HTTP method, host, path (without query), status code, attempt, elapsed milliseconds, NetSuite record id.
- Do not log: `Authorization`, `X-Api-Key`, cookies, tokens, request bodies of login calls, full URLs with `?key=`, response bodies that contain personal data.
- Redact header names that contain `auth`, `key`, `token`, `secret`, `cookie`, `password`.
- A `SecureString` header cannot be printed anyway, but a plain string copy of the token can. Never build the plain string.
- Log level Error in production. Debug logging of every call drives the 70,000 per 20 minutes automatic raise.
