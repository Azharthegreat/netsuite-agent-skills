# Sources

Oracle NetSuite Help Center (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- Token-based Authentication (TBA) for Users (overview, 2027.1 deprecation notice, tokens not copied to sandbox,
  refresh needs new tokens, ways to obtain tokens): `section_158618788810.html`
- Enable the Token-based Authentication Feature (Setup > Company > Enable Features, SuiteCloud, Manage Authentication):
  `bridgehead_4253254429.html`
- Set Up Token-based Authentication Roles (Log in using Access Tokens, User Access Tokens, Access Token Management):
  `bridgehead_4248124361.html`
- Create Integration Records for Applications to Use TBA (checkboxes, Consumer Key and Secret shown once):
  `bridgehead_4249032125.html`
- Token-based Authentication and RESTlets (Web Services Only role note, 2027.1 notice): `section_4254801119.html`
- The Authorization Headers (RESTlet header, rawurlencode note, example): `section_1534941295.html`
- The Signature for Web Services and RESTlets (base string, key, `HMAC-SHA256`, realm not in base string for REST and
  RESTlets, HMAC-SHA1 ended 2023.1): `section_1534941088.html`
- Token-based Authentication and Web Services (SOAP `TokenPassport`, tokens not copied to sandbox): `section_4381113277.html`
- Preparing for Token-based Authentication (TBA) End of Support (2027.1, tentative 2028.2, third-party connectors):
  `section_0525020842.html`
- Troubleshoot Token-based Authentication (TBA) (index page: error messages for web services and for the authorization
  flow, signature topics): `section_4254972257.html`
- Prerequisites and Setup for REST Web Services (REST Web Services, Log in using Access Tokens, SuiteAnalytics Workbook):
  `article_5085602973.html`
- SOAP Removal Plans FAQ (TBA required for SOAP, dates): `article_2104046421.html`
- Finding Your NetSuite Account ID and URLs for Account-Specific Domains: `section_1498754928.html`,
  `section_1498251763.html`
- SuiteScript 2.x RESTlet Error Handling (`INVALID_LOGIN_ATTEMPT`): `section_4634920277.html`
- Error Handling in REST Web Services (`INVALID_LOGIN`, 401): `section_156570709583.html`
- Using the Login Audit Trail (`InvalidTimestamp` over five minutes, `NonceUsed`, `InvalidSignature`): `section_1521211724.html`

Known answer test: the sample keys, nonce, timestamp, base strings and signatures in `fixtures/oracle_doc_vector.json`
are copied from The Signature for Web Services and RESTlets (`section_1534941088.html`). The template reproduces both
signatures (checked December 2026).

Not read in detail (the topics hold the authoritative error list): TBA-Related Error Messages, The Three-Step TBA
Authorization Flow (`section_156337186044.html`), The IssueToken Endpoint (`section_156337184796.html`), User Access Token
- Create a TBA Token (`bridgehead_4254083671.html`).

Open points marked "verify in your account": the sandbox realm form, whether the five minute timestamp window stated for
SOAP also applies to REST and RESTlets, the Login Audit Trail menu path, and whether the token secret is shown only once.

Verified against the pages above on the date this skill was written.
