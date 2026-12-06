# Sources

Oracle NetSuite Help Center (docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- OAuth 2.0 Client Credentials Setup: `section_162686838198.html`
- Certificate Conditions (key sizes, validity, openssl commands): `subsect_162755332391.html`
- The Request Token Structure (JWT header and payload claims, `exp - iat < 3600`): `section_162790605110.html`
- POST Request to the Token Endpoint and the Access Token Response: `section_162755359851.html`
- OAuth 2.0 Token Structure and Certificate Rotation (keys endpoint): `section_161235023782.html`
- Create Integration Records for Applications to Use OAuth 2.0: `section_157771733782.html`
- Set Up OAuth 2.0 Roles (permissions): `section_157771510070.html`
- Setting Up OAuth 2.0 Authentication for SuiteScript (features): `section_0312092148.html`
- Finding Your NetSuite Account ID and URLs for Account-Specific Domains: `section_1498754928.html`, `section_1498251763.html`
- Data That is Not Copied from Production to Sandbox (OAuth 2.0 and TBA): `section_1516026974.html`
- RESTlet error handling (`INVALID_LOGIN_ATTEMPT`): `section_4634920277.html`

Community and third-party (Reported rows only, not authoritative):

- Oracle community threads on token endpoint `server_error` (500) and `invalid_grant`
- Celigo community note that `alg` must match the signature method chosen

Verified against the pages above on the date this skill was written. Behaviour can change by
release, so re-check the Certificate Conditions and Request Token Structure pages when something
that used to work stops.
