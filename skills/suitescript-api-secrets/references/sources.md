# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- article_160216486846.html : Secrets Management (what a secret is, 1,000,000 character limit, SuiteApp rules, SDF object, OAuth note)
- section_160216498405.html : Creating Secrets (navigation path, fields, restrictions, one hour propagation)
- section_160337298977.html : Access to Secrets (Administrator, Secrets Management permission levels, owners, restrictions)
- section_160216501258.html : Managing Secrets (edit, System Notes, script id reuse)
- section_160216528415.html : Supported SuiteScript 2.x Modules for secrets
- section_160216636819.html : Code Sample (sftp.createConnection and certificateControl with secret ids)
- article_0111025229.html : Create an Authentication Header Using a Secure String (Basic auth sample)
- article_0111025227.html : Concatenate API Secrets with Strings (appendSecureString sample)
- section_4418247678.html : https.createSecureString(options) (accepted input patterns, server only, no governance)
- section_4418286676.html : https.SecureString (server only, methods)
- section_4418229131.html : N/https Module (SecureString, createSecretKey, enums)
- subsect_0429052611.html : Create a Form with a Credential Field (addCredentialField options, GUID flow)
- section_157072844224.html : SuiteScript 2.1 API Governance (createSecureString and createSecretKey cost none)
- section_162072306524.html : Secrets as XML Definitions (SDF)
- section_4617005472.html : sftp.createConnection(options) (hostKey required, secret option, port default 22)

## Not verified

- The permission name spelling and the exact label of the Secrets Management permission in a role record. Oracle's pages call it "Secrets Management".
- Whether script parameters and custom fields are readable by all users who can open the deployment or record. Stated as a precaution, not read on an Oracle page.
- Whether a secret survives a sandbox refresh or must be re-entered. Oracle says a secret can only be updated in the account where it was created. Check after a refresh.
- Option names for `SecureString.hash`, `hmac` and `replaceString`, and for `crypto.createSecretKey`, `https.createSecretKey`, `keyControl.createKey` and `certificateControl.createCertificate` beyond the SFTP and certificate sample.
- Lower case versus upper case in the placeholder id. The method page pattern is lower case, one sample is upper case.
- Whether the Authorization header built from a SecureString is redacted in NetSuite's own request logs. Not documented in the pages used.
- Whether a SecureString can be placed inside a request body built as a string. Oracle shows URLs and headers. Use `credentials` with GUIDs or test before relying on it.
