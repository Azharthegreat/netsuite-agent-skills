# JWT claims and token request

## Header

| Claim | Value |
|---|---|
| `typ` | `JWT` |
| `alg` | One of `PS256`, `PS384`, `PS512`, `ES256`, `ES384`, `ES512`. Must match the certificate's key. |
| `kid` | The Certificate ID NetSuite shows after you map the certificate. |

## Payload

| Claim | Value |
|---|---|
| `iss` | Client ID of the integration record. |
| `scope` | `restlets`, `rest_webservices`, `suite_analytics`, or several. Oracle's page shows them comma separated in one string; Oracle's own sample token carries a JSON array. Use the form your library produces and test in a sandbox. |
| `aud` | `https://<accountID>.suitetalk.api.netsuite.com/services/rest/auth/oauth2/v1/token` |
| `iat` | Issue time, seconds since the Unix epoch. |
| `exp` | Expiry, seconds since the epoch. `exp - iat` must be less than 3600. |
| `jti` | Optional unique id. Oracle's sample token includes one. |

Oracle's sample token on the token request page uses a `restlets.api` host inside `aud`, while the
documented value on the token structure page uses `suitetalk.api`. Use the documented
`suitetalk.api` value. If you get `invalid_grant` with everything else right, try the other host as
a last test and tell the user it was an experiment (verify in your account).

## Python (PyJWT, needs `pip install pyjwt cryptography`)

The user runs this. It reads the key from a file path argument and prints only the token response.

```python
import sys, time, uuid, json, urllib.parse, urllib.request
import jwt  # PyJWT

ACCOUNT = "TSTDRV1234567"            # sandbox: 1234567-sb1 (lowercase, hyphen)
CLIENT_ID = "<integration client id>"
CERT_ID = "<certificate id from the mapping>"
KEY_PATH = sys.argv[1]               # path to private.pem
ALG = "ES256"                        # must match the key

host = ACCOUNT.lower().replace("_", "-")
token_url = f"https://{host}.suitetalk.api.netsuite.com/services/rest/auth/oauth2/v1/token"
now = int(time.time())
claims = {
    "iss": CLIENT_ID,
    "scope": ["restlets", "rest_webservices"],
    "aud": token_url,
    "iat": now,
    "exp": now + 1800,
    "jti": uuid.uuid4().hex,
}
with open(KEY_PATH, "rb") as fh:
    key = fh.read()
assertion = jwt.encode(claims, key, algorithm=ALG, headers={"kid": CERT_ID, "typ": "JWT"})

body = urllib.parse.urlencode({
    "grant_type": "client_credentials",
    "client_assertion_type": "urn:ietf:params:oauth:client-assertion-type:jwt-bearer",
    "client_assertion": assertion,
}).encode()
req = urllib.request.Request(token_url, data=body, headers={"Content-Type": "application/x-www-form-urlencoded"})
with urllib.request.urlopen(req) as resp:
    print(json.dumps(json.loads(resp.read()), indent=2))
```

PyJWT needs `PS256` for RSA-PSS keys and `ES256`/`ES512` for EC keys. Do not use `RS256`.

## Node (jose, `npm i jose`)

```javascript
import { SignJWT, importPKCS8 } from "jose";
import { readFileSync } from "node:fs";

const account = "TSTDRV1234567";
const host = account.toLowerCase().replace("_", "-");
const tokenUrl = `https://${host}.suitetalk.api.netsuite.com/services/rest/auth/oauth2/v1/token`;
const key = await importPKCS8(readFileSync(process.argv[2], "utf8"), "ES256");
const now = Math.floor(Date.now() / 1000);

const assertion = await new SignJWT({ scope: ["restlets", "rest_webservices"] })
  .setProtectedHeader({ alg: "ES256", typ: "JWT", kid: "<certificate id>" })
  .setIssuer("<integration client id>")
  .setAudience(tokenUrl)
  .setIssuedAt(now)
  .setExpirationTime(now + 1800)
  .sign(key);

const res = await fetch(tokenUrl, {
  method: "POST",
  headers: { "Content-Type": "application/x-www-form-urlencoded" },
  body: new URLSearchParams({
    grant_type: "client_credentials",
    client_assertion_type: "urn:ietf:params:oauth:client-assertion-type:jwt-bearer",
    client_assertion: assertion,
  }),
});
console.log(await res.json());
```

## curl (assertion already built)

```bash
curl -sS -X POST "https://TSTDRV1234567.suitetalk.api.netsuite.com/services/rest/auth/oauth2/v1/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  --data-urlencode "grant_type=client_credentials" \
  --data-urlencode "client_assertion_type=urn:ietf:params:oauth:client-assertion-type:jwt-bearer" \
  --data-urlencode "client_assertion=$ASSERTION"
```

Oracle's sample body percent-encodes the assertion type with a typo (`Aietf` for `ietf`). Use the
plain string above and let the tool encode it.

## Response

`access_token` (a JWT, valid 60 minutes), `expires_in` 3600, `token_type` bearer.

## Using the token

- RESTlet: `https://<accountID>.restlets.api.netsuite.com/app/site/hosting/restlet.nl?script=<id>&deploy=<id>`
  with `Authorization: Bearer <access_token>`. Copy the exact URL from the deployment record.
- REST web services: `https://<accountID>.suitetalk.api.netsuite.com/services/rest/record/v1/<type>/<id>`.
- SuiteQL over REST: `POST https://<accountID>.suitetalk.api.netsuite.com/services/rest/query/v1/suiteql`
  with `Prefer: transient` and body `{"q": "SELECT id FROM customer WHERE ROWNUM <= 5"}`.

## Reading the access token

The access token is a JWT. Its `kid` and signature can be validated with the public keys at
`https://<accountID>.suitetalk.api.netsuite.com/services/rest/auth/oauth2/v1/keys`. Fetch them at
run time; they rotate. A client normally does not need to validate the token it receives.
