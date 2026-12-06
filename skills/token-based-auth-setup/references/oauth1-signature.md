# TBA signature (OAuth 1.0a, HMAC-SHA256)

Source: Oracle, "The Signature for Web Services and RESTlets" and "The Authorization Headers". Placeholders only.

## Parts of the header
```
Authorization: OAuth realm="TSTDRV1234567",
  oauth_consumer_key="<consumerKey>",
  oauth_token="<tokenId>",
  oauth_nonce="<random per request>",
  oauth_timestamp="<unix seconds>",
  oauth_signature_method="HMAC-SHA256",
  oauth_version="1.0",
  oauth_signature="<rawurlencoded base64 signature>"
```
- `realm`: the account id. Not part of the base string for REST web services and RESTlets. In Oracle's SOAP flow it is.
  For a sandbox, use the account id as NetSuite shows it (it carries the sandbox suffix, for example `TSTDRV1234567_SB1`).
  The host name uses the lowercase hyphen form (`tstdrv1234567-sb1.suitetalk.api.netsuite.com`). (verify in your account)
- Each parameter value is passed through `rawurlencode` (RFC 3986 percent encoding). Oracle's note: "For RESTlets, each
  parameter must be rawurlencoded."
- The header is one line when sent. It is wrapped here for reading.

## Base string
1. HTTP method in uppercase.
2. The request URL without query string, percent-encoded.
3. The parameter string, percent-encoded: all query parameters plus `oauth_consumer_key`, `oauth_nonce`,
   `oauth_signature_method`, `oauth_timestamp`, `oauth_token`, `oauth_version`; each name and value percent-encoded,
   sorted by name, joined `name=value&name=value`. Do not include `oauth_signature` or `realm`.
4. Join the three parts with `&`.

Oracle's REST example (account id and sample keys from the documentation) is a `GET` to
`https://123456.suitetalk.api.netsuite.com/services/rest/record/v1/employee/40`, whose base string starts
`GET&https%3A%2F%2F123456.suitetalk.api.netsuite.com%2Fservices%2Frest%2Frecord%2Fv1%2Femployee%2F40&oauth_consumer_key%3D...`
and continues with the other `oauth_*` pairs, each `=` written `%3D` and each `&` written `%26`.

Known answer test: Oracle's page publishes sample consumer and token secrets, nonce, timestamp, both base strings
(REST `GET` and RESTlet `POST`) and the resulting signatures. `fixtures/oracle_doc_vector.json` holds them and
`tests/test_tba_signer.py` checks that the template reproduces both base strings and both signatures exactly
(REST: `B5OIWznZ2YP0OB7VrJrGkYsTh%2B8H%2B5T9Hag%2Bo92q0zY%3D`, RESTlet:
`%2BKK4SKNgz4ZiILGLwOMtfYlgcXSy1eis8ldE9X90azQ%3D`, both as rawurlencoded in the header). Use the same vector to
check any other OAuth 1.0 library before trusting it with NetSuite.

For a RESTlet the query parameters (`script`, `deploy`, custom parameters) join the `oauth_*` parameters before sorting.

JSON request bodies are not part of the signature. (OAuth 1.0 signs form-encoded bodies, which these APIs do not use.)

## Key and signature
```
key       = rawurlencode(consumerSecret) + "&" + rawurlencode(tokenSecret)
signature = base64( HMAC_SHA256( key, baseString ) )
header    = ... oauth_signature="<rawurlencode(signature)>"
```
The signature method string must be `HMAC-SHA256` with a hyphen. Oracle states that HMAC-SHA1 support ended in 2023.1.

## Nonce and timestamp
The signature pages do not state a timestamp tolerance. Oracle's "Using the Login Audit Trail" page explains the
Detail value `InvalidTimestamp` as a timestamp that differs from server time by more than five minutes, and
`NonceUsed` as a nonce and timestamp combination already used by the same user (stated for SOAP web services logins).
Apply the OAuth 1.0 rule: a new random nonce and the current time in seconds for every request, clock on NTP. A
reused nonce, a millisecond timestamp or a clock that is minutes off are common causes of a rejected login.
(five minutes for REST and RESTlets: verify in your account)

## Using the template
```python
from tba_signer import build_authorization_header, hook_from_env

header = build_authorization_header(
    "GET",
    "https://tstdrv1234567.suitetalk.api.netsuite.com/services/rest/record/v1/customer?limit=1",
    realm="TSTDRV1234567",
    consumer_key=..., consumer_secret=..., token_id=..., token_secret=...,   # read from a secret store
)
```
`hook_from_env()` returns a function `(method, url) -> {"Authorization": ...}` that reads `NS_REALM`, `NS_CONSUMER_KEY`,
`NS_CONSUMER_SECRET`, `NS_TOKEN_ID` and `NS_TOKEN_SECRET` from the environment. It matches the `auth_hook` signature used
in the `rest-suiteql-endpoint` template. Sign the exact URL you send, query string included.

Offline tests: `python -m unittest discover -s tests`.
