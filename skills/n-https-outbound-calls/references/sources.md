# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_4418229131.html : N/https Module (all methods, objects and enums, client versus server support)
- section_4567630582.html : https.request(options) (parameters, 5 and 45 second timeouts, error table, unauthenticated client note)
- section_4567628658.html : https.post(options) (body, credentials, headers, Uint8Array, multipart note, errors)
- section_4619550220.html : https.request.promise(options)
- section_4418247678.html : https.createSecureString(options) (server only, no governance)
- section_4567656083.html : https.ClientResponse (code, body, headers)
- section_4567655700.html : ClientResponse.headers (read-only, case-insensitive, first of repeated header)
- section_4567653054.html : ServerResponse.sendRedirect(options)
- section_157072844224.html : SuiteScript 2.1 API Governance (https methods 10 units, createSecureString none)
- section_N3351480.html : Script Type Usage Unit Limits
- section_N3352137.html : Governance on Script Logging (100,000 calls per 60 minutes, automatic log level raise)
- section_4430385329.html : log.debug(options) (3,999 character truncation)
- section_4480364878.html : Map/Reduce Governance (map invocation 1,000 units, retry of key-value pairs)
- section_0305042314.html : N/https Module Script Samples

SuiteAnswers article 1013055 (Outbound HTTPs in an unauthenticated client-side context) is referenced by Oracle's pages and was not read.

## Not verified

- Whether a 4xx or 5xx response throws or is returned in `response.code`. The pages used do not say. The template handles both.
- The Retry-After header and 429 handling, which belong to the remote service, not to NetSuite.
- Behaviour of `SSS_REQUEST_TIME_EXCEEDED` on `https.get` and `https.post` pages (listed on `https.request`; the post page lists the timeouts but not that code).
- Whether a blocking busy-wait counts against any script time limit. Not documented in the pages used.
- Redirect following (3xx) behaviour.
- Whether multipart uploads work. Oracle's page states both that they are unsupported and gives a hand-built multipart sample.
- The exact list of header names NetSuite reserves or overrides.
- The 3,999 character log truncation. It comes from a search summary of the log.debug page. The logging governance page did not mention truncation.
