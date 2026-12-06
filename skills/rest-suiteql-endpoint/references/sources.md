# Sources

Oracle NetSuite Help Center (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- Executing SuiteQL Queries Through REST Web Services (`Prefer: transient`, body `q`, `limit` and `offset`, bound
  `params`, 100,000 result maximum, sample response fields `count`, `offset`, `totalResults`, `items`):
  `section_157909186990.html`
- Using SuiteQL with SuiteTalk REST Web Services (body parameter `q`): `section_158394344595.html`
- Collection Paging (default 1000 per page, 1000 pages, offset divisible by limit, `hasMore`, `totalResults`, 100,000):
  `section_156414087576.html`
- SuiteQL Limitations and Exceptions (syntax mixing, brackets, casing, CLOB sort): `section_156257796125.html`
- Limitations of REST Web Services (no async in the query service): `subsect_1544786455.html`
- Error Handling in REST Web Services (`o:errorDetails`, `CONCURRENCY_LIMIT_EXCEEDED`, 429): `section_156570709583.html`
- Concurrency Governance and Session Management (account level, 15 minute timeout): `subsect_1559222360.html`
- Prerequisites and Setup for REST Web Services (feature and role permissions): `article_5085602973.html`
- Log in using OAuth 2.0 Access Tokens as a permission separate from Log in using Access Tokens: Required Features and
  Permissions (AI Connector Service), `section_0714080625.html`
- REST Web Services URL Schema and Account-Specific URLs (`query/v1`, `suiteql`): `section_1546938065.html`
- SuiteTalk Web Services Integration, 2026.2 (bound parameters in REST SuiteQL): `section_N3950559.html`
- Paging figures for `N/query` (5,000 results for `runSuiteQL`, page size range, 1,000 pages): see the sources of the
  sibling skill `suiteql-cookbook` (`section_157960542026.html`, `section_157960586441.html`, `section_157960491275.html`)

Not stated by an Oracle page that was read, so marked "verify in your account" in the skill:
- A maximum `limit` for SuiteQL over REST (reported as 1000).
- A `hasMore` field in SuiteQL responses (documented for record collections, absent from the SuiteQL sample).
- The exact permission set for SuiteQL beyond the REST prerequisites.
- Omission of null columns in `items`, and string typing of values.

Verified against the pages above on the date this skill was written.
