# Integrations: tokens, not passwords

## Oracle's authentication matrix (Authentication Overview page)
| Method | UI | SuiteCommerce | SOAP web services | REST web services | RESTlets |
|---|---|---|---|---|---|
| User credentials | Supported | Supported | Do not use, use TBA. Supported on endpoints before 2020.2 except for 2FA-required roles; not supported as of the 2020.2 endpoint | - (not offered) | Not supported as of 1 January 2021 |
| Passkeys | Supported | - | - | - | - |
| Token-based authentication (TBA) | - | - | Supported (use TBA for SOAP) | Supported (use OAuth 2.0) | Supported (use OAuth 2.0) |
| OAuth 2.0 | - | - | - | Supported (recommended) | Supported (recommended) |
| 2FA | Supported, required for highly privileged roles | - | - | - | - |
| SAML 2.0 | Supported | Supported | - | - | - |
| OpenID Connect (OIDC) SSO | Supported | Supported | - | - | - |

A dash is Oracle's own cell value. REST web services have never accepted user credentials: they take
TBA or OAuth 2.0. SAML and OIDC are UI and SuiteCommerce sign-in methods only, so an integration
always needs its own token and role, never a person's SSO login.

The page says to avoid user credentials for web services and RESTlets and to prefer OAuth 2.0
because it removes the need to store user credentials. It gives two dates for RESTlet user
credentials (the introduction says support ends in 2027.1, the matrix says 1 January 2021): confirm
in the release notes. It also states that TBA support ends in 2028.2.

## 2FA chapter table (Two-Factor Authentication)
| Access method | 2FA behaviour |
|---|---|
| NetSuite UI and mobile apps | 2FA enforced |
| SAML SSO or OIDC | The SAML or OIDC requirement takes precedence, 2FA ignored |
| SuiteAnalytics Connect | Email and password connections stop working for 2FA roles. Use OAuth 2.0 |
| RESTlets and REST web services | Use OAuth 2.0 for 2FA-required roles |
| SOAP web services | OAuth 2.0 cannot be used with SOAP, so this page gives no 2FA-compatible user credential option |

Also from the 2FA pages: 2FA is not compatible with web services or SuiteAnalytics Connect when a
user logs in with credentials. Use a role that does not require 2FA only if it cannot be avoided,
and give such a role the narrowest permissions. Mandatory 2FA applies to all account types
(production, sandbox, development, Release Preview) and to non-UI API access.

## Migration steps per integration
1. Find it: Login Audit Trail, Token-based Application Name and Request URI, plus Setup >
   Integration > Manage Integrations. A login by a named person from a server IP is a user-credential
   integration.
2. Give it its own role (least permissions) and its own employee or entity record, never a person.
3. Pick the target: REST or RESTlet client, OAuth 2.0 (Client Credentials for machine to machine,
   Authorization Code Grant when a person must consent). SOAP client: TBA now, plan a move to REST.
4. Build it in a sandbox. Tokens and authorizations from production are not copied to sandboxes or
   Release Preview. Create them there (see `netsuite-oauth2-m2m-setup`).
5. Cut over with the external system's owner. Keep the old credential until the new one has run
   a full cycle, then revoke the old (needs approval).
6. Record owner, role, credential type, where the secret is stored, rotation date.

## Dates to track (from Oracle pages read in December 2026: verify each release)
| Item | Oracle statement |
|---|---|
| TBA | From 2027.1 new integrations cannot be created with TBA for SOAP, REST and RESTlets. Support ends for existing TBA integrations later, tentatively 2028.2. Authentication Overview: TBA support for SOAP ends in 2028.2. SuiteAnalytics Connect is not affected. |
| OAuth 2.0 | 2026.1 release notes: from 2027.1 PKCE is required for all new integrations that use the authorization code grant flow. Existing integrations without PKCE remain functional. |
| SMS and voice 2FA | Support ended 1 March 2024 ("Update your 2FA Setup to Use Authenticator App"). |
| Require 2FA for All Roles | Reported in a search snippet of Oracle's Help Center: becomes automatic in 2027.1, administrators can disable it. Not found in the page text read: verify in the 2027.1 release notes. |
| Passkey as 2FA | Available from 2026.2 for FIDO2 passkeys unless the administrator disables it. |

Third-party connectors may need a configuration or version update to use OAuth 2.0 (Oracle's
TBA end of support page).
