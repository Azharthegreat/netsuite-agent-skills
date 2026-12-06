# Detail column messages

Add Detail to the Results of an advanced search. Oracle documents it for SOAP web services, token-based
authentication, OAuth 2.0 and NetSuite as OIDC provider logins with Status Failure. For plain UI
password failures the column may be empty (Reported in Oracle Community, not in the Help Center
pages read).

## SOAP web services and TBA (Using the Login Audit Trail)
| Detail | Meaning |
|---|---|
| NonceUsed | The nonce and timestamp combination was already used by the same user (a replayed or duplicated request). |
| InvalidTimestamp | The timestamp differs from server time by more than five minutes. Fix the client clock. |
| InvalidSignature | The request was not signed correctly. |

Oracle states RESTlets, SOAP and REST web services give slightly different messages that mean
about the same thing. The full TBA list is on "TBA-Related Error Messages in the Login Audit Trail"
(`section_1534941538.html`, subsection).

## RESTlets and REST web services (OAuth 2.0, 21 names on Oracle's page)
| Detail | Meaning |
|---|---|
| AccessTokenExpired | The access token has expired. |
| TokenExpired | A token in an OAuth 2.0 flow has expired. |
| EntityOrRoleDisabled | The entity, contact or role is invalid or inactive. |
| InvalidSignature | The signature is invalid (for example the wrong public key or private key). |
| InvalidIssuer | The token issuer is incorrect. |
| TokenRejected | A login was attempted with a refresh token. |
| InvalidTokenType | An access token was used as a refresh token, or the reverse. |
| TokenBlocked | The access or refresh token is blocked. |
| InvalidIntegration | The integration application id is invalid. |
| IntegrationBlocked | The integration record is blocked: State is not Enabled. |
| ScopeMismatched | The integration has an empty scope, or the token scope does not match the integration record. |
| InvalidScope | The scope value in the token is empty. |
| AuthorizationCodeGrantRequired | The integration application does not use OAuth 2.0. |
| FeatureDisabled | The OAuth 2.0 feature is not enabled. |
| UnsupportedAlgo | Token signed with an unsupported algorithm. |
| TokenValidityTooBroad | The token validity is too far in the future. For client credentials, check the JWT assertion's `exp` against `iat` and the client clock. |
| SignatureValidation | Wrong signature in the client credentials flow. |
| ClientIdMismatch | Client id differs between steps one and two of the authorization code grant. |
| TokenNotAcceptable | The nonce is set up incorrectly, or the token was issued in the future. |
| MissingKeyId | The token header has no `kid` value. |
| MissingKey | The `kid` value matches no valid certificate. |

Also documented separately: authorization code grant flow errors and refresh token request errors
(`subsect_161252543690.html` and `subsect_161252550131.html`, not read).

## Logout rows
Detail values ExplicitLogout, RoleSwitchLogout and SAMLIdPInitiatedLogout are logouts, not logins
(Logout Entries in the Login Audit Trail, `section_159282412990.html`). Sessions that time out
create no logout row.

## REST responses
A REST 401 with code INVALID_LOGIN and the text "Invalid login attempt" refers you to the Login
Audit Trail. For OAuth 2.0 `invalid_token` the access token is expired, revoked, malformed or
invalid. Unescaped characters in an NLAuth header can also produce INVALID_LOGIN_ATTEMPT (escape per
RFC 3986). Pages: "Error Handling in REST Web Services" (`section_156570709583.html`) and
"The NLAuth Authorization Header in TBA" (`section_1549405961.html`).

## Triage by message
| Seen | Likely cause | First check |
|---|---|---|
| InvalidTimestamp | Client clock drift | Client NTP |
| NonceUsed | Retry reusing a nonce | Client library, duplicate worker |
| EntityOrRoleDisabled | Role or employee inactivated, Give Access cleared | Employee record, role |
| IntegrationBlocked | Integration record State not Enabled | Setup > Integration > Manage Integrations |
| TokenBlocked, token revoked | A person revoked it, or the application was deleted (deleting a TBA application revokes all its tokens) | Access Tokens list, Revoked filter |
| After a sandbox refresh, all token failures | Tokens and authorizations are not copied | Recreate them |
| ScopeMismatched | Integration scope edited after the token was issued | Integration record scope vs token |
