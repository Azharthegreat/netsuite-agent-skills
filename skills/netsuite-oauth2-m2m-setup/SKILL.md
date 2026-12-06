---
name: netsuite-oauth2-m2m-setup
description: Set up NetSuite OAuth 2.0 client credentials (machine to machine, M2M) from scratch and debug it when the token endpoint refuses you. Use when someone says "OAuth 2.0 M2M", "client credentials", "client_assertion", "invalid_grant", "invalid_request", "server_error from the token endpoint", "INVALID_LOGIN_ATTEMPT with a valid token", "certificate for NetSuite integration", or asks how to call a RESTlet or REST web services without TBA.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite OAuth 2.0 client credentials (M2M) setup

The flow has five moving parts (integration record, role, certificate, mapping, signed JWT) and
NetSuite reports most mistakes with the same short error. People lose hours on a wrong `aud`,
an `alg` that does not match the certificate, a mapping that was wiped by a sandbox refresh, or
a role without the OAuth permission. This skill walks the parts in order and gives a checker for
the JWT you built.

## When to use
- A new integration needs server-to-server access to RESTlets, REST web services or SuiteQL.
- A working M2M integration stopped after a sandbox refresh or a certificate expiry.
- The token endpoint returns `invalid_request`, `invalid_grant` or `server_error`.
- A token is issued but the RESTlet call fails.

## Workflow
Stop and ask the user before creating or changing anything in a NetSuite account. Every UI step
below is something the user does or approves. Do this in a sandbox first.

1. **Confirm the account and the target.** Ask for the account type (production, sandbox, release
   preview) and the account ID (placeholder in this skill: `TSTDRV1234567`). Sandbox IDs look like
   `1234567_SB1`; in host names the underscore becomes a hyphen and the letters go lowercase
   (`1234567-sb1`). Copy the real domain from Setup > Company > Company Information, Company URLs
   subtab. Do not guess hosts.
2. **Enable the feature.** Setup > Company > Enable Features, SuiteCloud area: OAuth 2.0 must be on
   (and Server SuiteScript if you will call RESTlets). Check the box names in your account.
3. **Create the integration record.** Setup > Integration > Manage Integrations > New. State
   Enabled. On the Authentication subtab tick **Client Credentials (Machine to Machine) Grant**.
   Tick only the scopes you need: RESTlets, REST Web Services, SuiteAnalytics Connect. Save, then
   copy the **Client ID** at once: it is shown only once. The client ID is the JWT `iss`.
4. **Prepare a role and an entity.** The role needs the permission **Log in using OAuth 2.0 Access
   Tokens** (Setup > Users/Roles > Manage Roles > Permissions > Setup). Use a dedicated,
   least-privilege role and a dedicated entity (employee) assigned to it. Whoever creates the
   mapping needs Administrator or the **OAuth 2.0 Authorized Applications Management**
   permission, which itself needs two-factor authentication.
5. **Generate the key pair on the user's machine.** Give the commands in
   `references/openssl-commands.md` and let the user run them. Never ask for, paste or store the
   private key. Pick one of: ES256 (P-256), ES512 (P-521), PS256 (RSA-PSS, 4096 bit). Certificates
   are valid at most two years.
6. **Map the certificate.** Setup > Integration > Manage Authentication > OAuth 2.0 Client
   Credentials (M2M) Setup > Create New. Choose entity, role and application (the application
   list only shows integration records with the M2M box ticked), upload the **public** part
   (`.pem`, `.cer` or `.crt`), save. NetSuite shows a **Certificate ID**: that is the JWT `kid`.
7. **Build the JWT** (see `references/jwt-and-token-request.md`). Header: `typ`, `alg`, `kid`.
   Payload: `iss`, `scope`, `aud`, `iat`, `exp`. Use a JWT library, not hand-rolled signing.
8. **Check the claims offline** before sending anything:
   `python scripts/check_jwt_claims.py token.txt`. It decodes the token, checks every documented
   claim and never needs the key. It cannot verify the signature.
9. **Request the access token.** POST to the token endpoint (below). Show the user the request
   shape with a placeholder assertion; the user runs it.
10. **Call the API** with `Authorization: Bearer <access_token>`. Tokens live 60 minutes
    (`expires_in` 3600). Request a new one with a fresh assertion when it lapses; do not cache
    the private key next to the token.
11. **Write down the calendar items.** Certificate expiry (NetSuite emails administrators two
    months, one month and 14 days before), and "redo this mapping after every sandbox refresh".

## Rules
- Token endpoint: `https://<accountID>.suitetalk.api.netsuite.com/services/rest/auth/oauth2/v1/token`,
  `POST`, `Content-Type: application/x-www-form-urlencoded`, with `grant_type=client_credentials`,
  `client_assertion_type=urn:ietf:params:oauth:client-assertion-type:jwt-bearer` and
  `client_assertion=<signed JWT>`. The parameter is `client_assertion`, not `assertion`.
- Documented `alg` values: `PS256`, `PS384`, `PS512`, `ES256`, `ES384`, `ES512`. The `alg` must match
  the key you generated. Plain RSA with PKCS#1 v1.5 (`RS256`) is not in the list.
- Certificate limits: x.509 public key, RSA 3072 or 4096 bits, EC 256, 384 or 521 bits, maximum
  validity two years (longer is shortened to two years).
- One certificate maps to one combination of integration record, role and entity. At most five
  active certificates per combination. A revoked certificate cannot be reused in another
  integration. After revoke or expiry, create a new mapping.
- `aud` is the token endpoint URL for your account. `exp` must be less than 60 minutes after `iat`
  (`exp - iat < 3600`). Use about 30 minutes and keep the machine clock on NTP.
- `scope` takes `restlets`, `rest_webservices`, `suite_analytics`, one or several. It must be
  covered by the scopes ticked on the integration record.
- The mapping is not copied to other accounts. A sandbox refresh clears it. Redo steps 6 and 7 in
  the refreshed sandbox (the `kid` changes with the new mapping).
- Never commit keys, never print the assertion in logs, never paste a private key into chat.
  `scripts/check_jwt_claims.py` refuses input that looks like a PEM key.

## Common errors
See `references/errors-and-fixes.md` for the full table. Short version:
- `invalid_request` (400): wrong parameter name, wrong `client_assertion_type`, malformed body.
- `invalid_grant`: documented for an expired access token; also seen when the assertion is
  rejected. Check `exp`/`iat`, `kid`, mapping not revoked, clock.
- `server_error` (500) from the token endpoint with a JWT that decodes fine: reported on the
  Oracle community. Check `alg` against the key type and `kid` against the current mapping, then
  open an Oracle support case. Not verified as fixable by the caller.
- Token issued, RESTlet says `INVALID_LOGIN_ATTEMPT`: check role permission, scope, deployment
  status Released and audience, and that you call the `restlets.api` host.

## Output
- The ordered checklist with the user's real values filled in (placeholders for secrets).
- The exact openssl commands for the chosen algorithm.
- A JWT-building snippet in the language the user uses, reading the key from a file path.
- The result of `check_jwt_claims.py` on a sample token, and a list of what could not be verified.

## Example
Request: "Our nightly sync uses TBA. Move it to OAuth 2.0 M2M in the sandbox."

Answer shape: confirm sandbox host and account ID, then steps 2 to 6 as user actions, an ES256
command block, a Python snippet using PyJWT that reads `private.pem` from a path argument, the
token request with `curl --data-urlencode`, and a closing list: "Redo the mapping after the next
refresh. Certificate expires on <date>. Not verified: whether the role needs extra permissions
for the specific record types your sync touches."
