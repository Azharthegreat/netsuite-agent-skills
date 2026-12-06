# INVALID_LOGIN_ATTEMPT and friends

Source column: **Docs** = stated on an Oracle Help Center page read for this skill. **OAuth rule** = a general OAuth 1.0
requirement (RFC 5849) that NetSuite follows but whose exact tolerance Oracle's pages read here do not give.
**Reported** = seen in practice or on forums, not stated by Oracle. Treat Reported rows as leads.

`INVALID_LOGIN_ATTEMPT` (RESTlets) and `INVALID_LOGIN` (REST web services, HTTP 401) are generic. The Login Audit Trail
Detail column for the user usually names the real cause. (path: verify in your account)

| Check | Symptom | Cause and fix | Source |
|---|---|---|---|
| 1. Feature | Every call fails, nothing in the audit trail | Token-based Authentication not enabled in Setup > Company > Enable Features. For RESTlets also Client and Server SuiteScript | Docs |
| 2. Integration record | Consumer key rejected | Record State is not Enabled, record deleted, or the Token-based Authentication box is cleared. Keys cannot be recovered: recreate or reset the record and re-issue tokens | Docs |
| 3. Token | Token rejected, credentials look right | Token revoked, user inactive, or token copied wrongly. Token secret is not shown again: create a new token | Docs, Reported |
| 4. After a refresh | Worked yesterday, fails since the sandbox refresh | Tokens are not copied to sandbox or Release Preview accounts and a sandbox refresh requires new tokens. Create them in that account | Docs |
| 5. Role | Login fine in the audit trail, then permission errors, or login denied | Role lacks Log in using Access Tokens (or User Access Tokens). Role changed or removed from the user after the token was made. REST needs REST Web Services too | Docs |
| 6. Role type | RESTlet login fails with a Web Services Only role | Roles restricted to Web Services Only do not work with RESTlets | Docs |
| 7. Wrong signature method | Immediate failure | `HMAC-SHA1` no longer supported since 2023.1. Use the hyphenated `HMAC-SHA256` for REST and RESTlets | Docs |
| 8. Realm | Fails only in sandbox or only in production | `realm` must be the account id of the account you call. Not part of the base string for REST and RESTlets. Use the id as NetSuite shows it (sandbox suffix included), and the hyphenated lowercase host | Docs (realm placement), verify (sandbox form) |
| 9. Base string | Signature mismatch | Query string left inside the URL part, query parameters missing from the parameter string, parameters not sorted, `+` instead of `%20`, double encoding, method not uppercase | Docs (construction) |
| 10. Key | Signature mismatch | Key must be `rawurlencode(consumerSecret)&rawurlencode(tokenSecret)`. Do not Base64 the key, do not swap the secrets | Docs |
| 11. Header encoding | Signature mismatch only for some values | Every header value must be rawurlencoded, including the Base64 signature (`+`, `/`, `=`) | Docs |
| 12. Timestamp | Rejected as stale or future, Detail `InvalidTimestamp` | Seconds, not milliseconds. Fresh for each request. Clock on NTP. Oracle explains `InvalidTimestamp` as more than five minutes from server time (SOAP page) | Docs (SOAP), OAuth rule |
| 13. Nonce | Rejected as replayed, Detail `NonceUsed` | New random value per request. Never cache or reuse a header | Docs (SOAP), OAuth rule |
| 14. Proxy or client | Header arrives changed | Some proxies and HTTP clients strip or rewrite `Authorization`. Test from a plain client. Do not send a second auth method on the same request | Reported |
| 15. Host | Login works on one host, not another | Use the account-specific domain from Company URLs. `suitetalk.api.netsuite.com` for REST, `restlets.api.netsuite.com` for RESTlets | Docs |
| 16. RESTlet deployment | Token issued, RESTlet refuses | Deployment not Released, audience excludes the role | Docs (RESTlet error handling page) |
| 17. Concurrency | 429 `CONCURRENCY_LIMIT_EXCEEDED` | Not an auth fault: the account concurrency pool is full. Back off and retry | Docs |

## Triage order
1. Read the Login Audit Trail detail. 2. Confirm the account and host. 3. Confirm the feature, integration record and
token still exist in this account. 4. Confirm role permissions. 5. Re-sign with a fresh nonce and timestamp using the
template and compare the base string with `references/oauth1-signature.md`. 6. Only then open an Oracle support case with:
timestamp (UTC), account id, integration name, user, role, HTTP status and body. No secrets, no full header.

## When to stop fixing TBA
If the integration is new, or the vendor ships an OAuth 2.0 option, move to `netsuite-oauth2-m2m-setup`. TBA support for
existing integrations is tentatively set to end in 2028.2.
