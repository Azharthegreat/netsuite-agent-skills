# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_4321345532.html : N/ui/serverWidget Module (members, which objects are Suitelet-only, Form and Sublist methods)
- article_0110070616.html : Create a Custom Form with a Submit Button, Fields, and an Inline Editor Sublist (GET and POST sample, sublistdata)
- section_4337761696.html : Form.addButton(options) (functionName, custpage prefix, client script requirement)
- section_4625445350.html : Form.clientScriptModulePath (relative path, Suitelet and beforeLoad)
- section_4567654796.html : ServerRequest.getSublistValue(options) (group, line, name; zero-based)
- section_4567655008.html : ServerRequest.getLineCount(options)
- section_4567653054.html : ServerResponse.sendRedirect(options) (https.RedirectType, custparam note, errors)
- section_4418229131.html : N/https Module (ServerRequest and ServerResponse members)
- section_1516659175.html : How Suitelet Scripts are Executed (GET or POST, external redirect rule)
- bridgehead_1524083777.html : Setting Available Without Login (External URL, restricted APIs, security warning)
- bridgehead_1524084097.html : Errors Related to the Available Without Login URL (Released, Testing, Online Form User)
- bridgehead_1524082857.html : Suitelet Script Deployment Page Body Fields (Testing versus Released, log level, Available Without Login)
- section_N3351480.html : Script Type Usage Unit Limits (Suitelet 1,000)
- section_157072844224.html : SuiteScript 2.1 API Governance (serverWidget and redirect methods cost none, record save costs)
- section_N3352137.html : Governance on Script Logging (N/log in form-attached client scripts)
- subsect_0429052611.html : Create a Form with a Credential Field (addCredentialField, url.resolveScript with returnExternalURL)
- section_1498251763.html : URLs for Account-Specific Domains

## Not verified

- Which SuiteScript APIs are blocked in an externally available Suitelet. The page says only some work.
- Which roles can be chosen as Execute As Role on an external deployment.
- Exact values of `serverWidget.FieldType` and `serverWidget.SublistType`. The module page names the enums without listing values. The template uses TEXT, SELECT, INLINEHTML and INLINEEDITOR, which appear in Oracle samples or are standard; confirm INLINEHTML on the enum page.
- Whether `setSublistValue` rejects a null value. Written as a precaution.
- `runtime.getCurrentScript().id` and `.deploymentId` returning the Suitelet's script id and deployment id as strings. Standard use, but not read from a page in this pass.
- Conflict between the Form.clientScriptModulePath page (logs go to the parent deployment) and the logging governance page (calls ignored in form-attached client scripts).
- Whether sendRedirect parameters really need the `custparam` prefix. Oracle's note and its own sample disagree.
