# Sources

Oracle NetSuite Help Center (docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- SuiteScript 2.x RESTlet Reference: `section_4618434109.html`
- SuiteScript 2.x RESTlet Script Entry Points: `section_4557203242.html`
- Selecting an HTTP/HTTPS Method for Calling a RESTlet: `section_4619219272.html`
- Input Data Is Handled Differently by Different HTTP Methods: `bridgehead_4625649079.html`
- Creating a Content-Type Header (415 when missing; response format rules): `section_4619215993.html`
- RESTlet Return Type Difference (2.0 vs 2.1): `subsect_159709238413.html`
- String Differences for RESTlet Post Method (no implicit stringify in 2.1): `subsect_159526606165.html`
- SuiteScript 2.x RESTlet Error Handling (200 for caught, 400 for unhandled, error body format): `section_4634920277.html`
- RESTlet Governance and Security (5,000 units, 10 MB strings, per-account concurrency): `section_4640094112.html`
- Web Services and RESTlet Concurrency Governance: `section_1500275531.html`
- Deploying a RESTlet (Released status needed for external calls): `section_4618456517.html`
- record.load governance (10 / 2 / 5 units): `section_4267258486.html`
- N/crypto/random module (generateUUID, 2.1 server scripts, since 2023.1): `section_13113107585.html`
- N/scriptTypes/restlet sample (createResponse): `section_0620114801.html`
- Authentication for RESTlets, Using OAuth 2.0 for RESTlet Authentication, Token-based
  Authentication and RESTlets: `section_N2971402.html`, `section_158272429269.html`, `section_4254801119.html`

Not confirmed from an Oracle page (marked in the skill as "test in your account"):
- Whether returning a plain object versus a JSON string produces an identical body for every
  Content-Type. The skill tells the user to test once with curl.
- Governance cost of `search.run`, `record.save` and `record.submitFields`. Measure with
  `getRemainingUsage()`.
- That entry points receive no request headers. This follows from the documented signatures
  (parameters or body only); the skill therefore puts the key in the body.
