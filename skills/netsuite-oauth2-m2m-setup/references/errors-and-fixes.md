# Errors and fixes

Source column: **Docs** = stated in Oracle's Help Center. **Reported** = seen on the Oracle
community or partner docs, not stated by Oracle. Treat Reported rows as leads.

| Symptom | Likely cause | Check or fix | Source |
|---|---|---|---|
| 400 `invalid_request` at the token endpoint | Wrong parameter name (`assertion` instead of `client_assertion`), wrong `client_assertion_type`, body not form-encoded, double encoding | Send the three parameters exactly as in `jwt-and-token-request.md`; use `--data-urlencode` | Reported |
| `invalid_grant` | Access token expired (restart the flow with a new assertion). Also seen when the assertion is rejected | Fresh `iat`/`exp`, `exp - iat < 3600`, correct `kid`, mapping not revoked or expired, clock in sync | Docs (expiry), Reported (assertion) |
| `invalid_grant` right after a sandbox refresh | The mapping was cleared by the refresh | Recreate the mapping, take the new Certificate ID into `kid` | Docs (refresh clears setup) |
| 500 `server_error` with a JWT that decodes correctly | Not identified. Reported with RSA 4096 certificates in a sandbox | Confirm `alg` matches the key type (PS256 for RSA-PSS, ES256 for P-256); confirm `kid` is the current mapping; try another supported algorithm; then open an Oracle support case | Reported |
| Application not selectable when creating the mapping | M2M box not ticked on the integration record | Edit the integration record, tick Client Credentials (Machine to Machine) Grant | Docs |
| Cannot create the mapping | User lacks Administrator or OAuth 2.0 Authorized Applications Management, or lacks 2FA | Use a user that has it | Docs |
| Cannot add a sixth certificate | Limit of five active certificates per integration, entity and role | Revoke old ones (revoked and expired do not count) or use another entity or role | Docs |
| Same certificate rejected for a second integration | One certificate maps to one integration, role and entity combination; revoked certificates cannot be reused elsewhere | Generate a new key pair per combination | Docs |
| Token issued, RESTlet returns `INVALID_LOGIN_ATTEMPT` | Role lacks Log in using OAuth 2.0 Access Tokens, missing `restlets` scope on the integration or in the JWT, wrong host, deployment not Released | Check each; call the `restlets.api` host from the deployment record | Reported |
| Token issued, REST web services return permission errors | Role permissions for the record type, or `rest_webservices` scope missing | Add the record permission to the role (least privilege); check scope | Reported |
| 401 on the API call after about an hour | Access token expired | Request a new token before `expires_in` elapses | Docs |
| Works in production, fails in sandbox (or reverse) | Mapping and integration setup are per account; `aud` and host differ | Repeat setup in that account; use that account's token URL in `aud` | Docs |
| `aud` rejected | Wrong account ID, underscore or uppercase in the host, wrong account type | Lowercase, `_` becomes `-`, copy host from Company URLs | Docs (host form), Reported |
| Certificate stopped working one day | Certificate expired (maximum two years) | Create a new certificate and mapping; calendar the expiry | Docs |

## Triage order
1. Decode the assertion with `scripts/check_jwt_claims.py`. Fix every ERROR line.
2. Confirm integration record: Enabled, M2M box ticked, scopes ticked.
3. Confirm mapping: entity, role, application, certificate not revoked or expired, and this is the
   account (not a sandbox that was refreshed) where the mapping was made.
4. Confirm role permission and that the entity really has that role.
5. Confirm `alg` matches the key. Try ES256 with a fresh P-256 key to rule out an RSA issue.
6. Only then suspect NetSuite. Collect: timestamp (UTC), account ID, integration name, certificate
   ID, `alg`, HTTP status and body. No keys, no full assertion.
