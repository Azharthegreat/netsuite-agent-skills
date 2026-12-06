# Calling the RESTlet from Node and Python

Both snippets assume an OAuth 2.0 bearer token obtained as in the `netsuite-oauth2-m2m-setup`
skill. For token-based authentication (OAuth 1.0a with HMAC-SHA256) use a library that signs
requests; do not hand-build the signature. Read tokens from the environment, never from source.

URL pattern (copy the real one from the deployment record):
`https://<accountID>.restlets.api.netsuite.com/app/site/hosting/restlet.nl?script=<scriptId>&deploy=<deployId>`
Sandbox host uses `1234567-sb1` (lowercase, hyphen). Script and deploy values can be the
numeric internal IDs or the script ID strings such as `customscript_example_api`.

## Node 18+ (built-in fetch)

```javascript
import { randomUUID } from "node:crypto";

const BASE = process.env.NS_RESTLET_URL;      // full URL incl. ?script=...&deploy=...
const TOKEN = process.env.NS_ACCESS_TOKEN;    // short lived

async function call(method, { query = "", body } = {}) {
  const res = await fetch(BASE + query, {
    method,
    headers: {
      Authorization: `Bearer ${TOKEN}`,
      "Content-Type": "application/json",
    },
    body: body ? JSON.stringify(body) : undefined,
  });
  const text = await res.text();
  let json;
  try { json = JSON.parse(text); } catch { json = null; }
  // Platform errors (401, 404, 415, ...) come as non-2xx or as {error:{code}}.
  // Script errors come as HTTP 200 with ok:false.
  // The concurrency limit is HTTP 400 with error code SSS_REQUEST_LIMIT_EXCEEDED. Return it
  // instead of throwing so withRetry can back off.
  if (res.status === 400 && json?.error?.code === "SSS_REQUEST_LIMIT_EXCEEDED") return json;
  if (!res.ok || json === null) throw new Error(`HTTP ${res.status}: ${text.slice(0, 300)}`);
  return json;
}

const RETRYABLE = new Set(["RATE_LIMITED", "BUDGET_LOW", "INTERNAL_ERROR", "SSS_REQUEST_LIMIT_EXCEEDED"]);

async function withRetry(fn, tries = 5) {
  for (let attempt = 0; ; attempt++) {
    const out = await fn();
    if (out.ok || !RETRYABLE.has(out.error?.code) || attempt >= tries - 1) return out;
    const delay = Math.min(30000, 500 * 2 ** attempt) * (0.8 + Math.random() * 0.4);
    await new Promise((r) => setTimeout(r, delay));
  }
}

// create: one key per logical operation, reused on every retry
const key = randomUUID();
const created = await withRetry(() => call("POST", { body: { name: "Widget", quantity: 5, idempotencyKey: key } }));
console.log(created.ok ? created.data : created.error);

// read
const one = await call("GET", { query: "&id=123" });
```

## Python 3 (requests, `pip install requests`)

```python
import os, random, time, uuid
import requests

BASE = os.environ["NS_RESTLET_URL"]
TOKEN = os.environ["NS_ACCESS_TOKEN"]
RETRYABLE = {"RATE_LIMITED", "BUDGET_LOW", "INTERNAL_ERROR", "SSS_REQUEST_LIMIT_EXCEEDED"}

session = requests.Session()
session.headers.update({"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"})

def call(method, query="", body=None):
    r = session.request(method, BASE + query, json=body, timeout=60)
    try:
        data = r.json()
    except ValueError:
        raise RuntimeError(f"HTTP {r.status_code}: {r.text[:300]}")
    # The concurrency limit is HTTP 400 with error code SSS_REQUEST_LIMIT_EXCEEDED.
    # Return it instead of raising so with_retry can back off.
    if r.status_code == 400 and (data.get("error") or {}).get("code") == "SSS_REQUEST_LIMIT_EXCEEDED":
        return data
    if not r.ok:
        raise RuntimeError(f"HTTP {r.status_code}: {r.text[:300]}")
    return data

def with_retry(fn, tries=5):
    for attempt in range(tries):
        out = fn()
        code = (out.get("error") or {}).get("code")
        if out.get("ok") or code not in RETRYABLE or attempt == tries - 1:
            return out
        time.sleep(min(30, 0.5 * 2 ** attempt) * random.uniform(0.8, 1.2))

key = str(uuid.uuid4())
created = with_retry(lambda: call("POST", body={"name": "Widget", "quantity": 5, "idempotencyKey": key}))
print(created["data"] if created["ok"] else created["error"])
```

## Rules for clients
- Check `ok` in the body. HTTP 200 does not mean success.
- Retry only `RATE_LIMITED`, `BUDGET_LOW` and, for idempotent calls, `INTERNAL_ERROR`. Never
  retry `VALIDATION_ERROR` or `BAD_REQUEST`.
- Reuse the same idempotency key across retries of one operation.
- A platform concurrency rejection (HTTP 400, error code `SSS_REQUEST_LIMIT_EXCEEDED`) is not in
  your envelope. Both snippets above return it to the retry loop instead of throwing, so it gets
  the same backoff.
- Keep the number of parallel calls low. Concurrency is limited per account, shared with every
  other integration and web services user.
- Refresh the access token before it expires (60 minutes for OAuth 2.0 M2M); on 401 get a new
  token once and retry, not in a loop.
- Log `meta.requestId` with every failure. It joins the client log to the NetSuite execution log.
- The date and number formats you send must match the account's preferences if the script passes
  them to `setValue` as text. Prefer ISO dates parsed in the script and numbers as JSON numbers.
