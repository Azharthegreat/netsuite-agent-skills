# Sources

Oracle NetSuite Help Center (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- REST Web Services URL Schema and Account-Specific URLs: `section_1546938065.html`
- Prerequisites and Setup for REST Web Services (features, permissions, Administrator note): `article_5085602973.html`
- Log in using OAuth 2.0 Access Tokens as a permission separate from Log in using Access Tokens: Required Features and
  Permissions (AI Connector Service), `section_0714080625.html`
- Creating a Record Instance (204, `Location`): `section_1545141395.html`
- Getting a Record Instance (`fields`, 200, sublist field restriction): `section_1545141500.html`
- Updating a Record Instance (`PATCH`, 204, `null`, `replaceSelectedFields`): `section_1545142173.html`
- Accessing Subresources in REST Web Services (URL forms, no direct create or delete): `section_159894563219.html`
- Format of Sublists and Subrecords (`expandSubResources`): `section_1545141947.html`
- Using External IDs (`eid:`, `externalId`, the pipe workaround): `section_156334828635.html`
- Using the Upsert Operation (`PUT` with `eid:`): `section_156335203191.html`
- Collection Paging (limit, offset, `hasMore`, 1000 and 100,000): `section_156414087576.html`
- Getting Metadata (`metadata-catalog`, `select`, media types): `section_1540810174.html`; overview `chapter_1540810168.html`
- Limitations of REST Web Services: `subsect_1544786455.html`
- Error Handling in REST Web Services (`o:errorDetails`, codes, validation headers): `section_156570709583.html`
- Sending an Asynchronous Request (`Prefer: respond-async`, 202): `subsect_161278579295.html`
- Sending an Asynchronous Request Using an Idempotency Key (`X-NetSuite-idempotency-key`): `subsect_164494900632.html`
- Polling for the Status of a Completed Asynchronous Request: `subsect_161252896355.html`
- Batch Operations (100 records, sequential and parallel): `article_0127092747.html`
- Attach and Detach Operations: `article_0115032226.html`
- Concurrency Governance and Session Management (account level, 15 minutes): `subsect_1559222360.html`; overview
  `section_1500275531.html`
- REST Web Services Supported Records: `chapter_1558962745.html`
- SOAP Web Services and REST Web Services Supported Records: `article_3100712104.html`
- SuiteTalk Web Services Integration (2026.2 notes on sequential batch): `section_N3950559.html`

Not read, named by Oracle pages and worth opening before relying on them: Transforming Records
(`section_157901123882.html`), Deleting a Record Instance, The REST API Browser (`section_157373386674.html`),
Using CRUD Operations on Custom Records, Custom Lists, and Custom Transactions v1 (`section_158100110171.html`),
Concurrency Governance Limits Based on Service Tiers and SuiteCloud Plus Licenses.

Reported, not stated by Oracle on the pages read: `simpleEnumFormat` behaviour (Oracle community notice on enumerator
format change), `INVALID_RCRD_TYPE` on upsert for unsupported types, 104 MB request size.

Verified against the pages above on the date this skill was written. Record support, limits and release behaviour change
with each NetSuite release. Open the live pages when something that used to work stops.
