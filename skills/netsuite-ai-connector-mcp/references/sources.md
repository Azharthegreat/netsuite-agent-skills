# Sources

Oracle NetSuite Help Center (docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/), read in
December 2026. This feature is new and the pages change: check the live page.

- NetSuite AI Connector Service (overview, MCP, custom tools, MCP Apps): `article_7200233106.html`
- Get Started with the NetSuite AI Connector Service (order of tasks, HIPAA notice, Claude Pro plan
  requirement): `article_3200541651.html`
- Required Features and Permissions (Server SuiteScript, OAUTH 2.0, MCP Server Connection, Log in
  using OAuth 2.0 Access Tokens, Administrator and full-permission roles blocked, REST Web Services
  for the Standard Tools): `section_0714080625.html`
- Connect to the NetSuite AI Connector Service (endpoint URLs, integration record settings, Claude
  and ChatGPT steps, Execution Log, retention 21 and 7 days): `section_0714082142.html`
- NetSuite AI Connector Service and Concurrency Governance (shared limit, Too Many Requests):
  `section_0827103226.html`
- Associated Risks, Controls, and Mitigation Strategies (prompt injection, tool poisoning,
  rug pull, controls, mitigations): `article_9002708453.html`
- NetSuite AI Connector Service FAQ (supported clients, protocol version 2025-06-18, PKCE, free,
  data privacy, 5,000 rows, report limits): `article_4160616848.html`
- MCP Standard Tools SuiteApp (overview, role guidance): `article_143403258.html`
- Installing the MCP Standard Tools SuiteApp (steps, managed SuiteApp, SuiteApp id, tool visibility):
  `article_0902023450.html`
- Available Tools in the MCP Standard Tools SuiteApp (25 tools): `article_0902023508.html`
- Available Tools in the MCP Sample Tools (deprecated, demonstration only): `section_8204806632.html`
- Creating Custom Tools for the NetSuite AI Connector Service (CustomTool script type, JSON-RPC
  schema, toolset XML, Custom Tools list page): `article_162020236.html`
- Using the NetSuite AI Connector Service Companion SuiteApp (prompt library, Setup > AI Companion
  Tools): `article_0309071202.html`
- Viewing and Revoking OAuth 2.0 Authorized Applications (revoke steps): `section_157960925955.html`

Oracle sample code: the `MCP-Sample-Tools` folder in Oracle's public SuiteCloud samples
repository on GitHub, referenced from the custom tools page.

## Not verified, phrased accordingly in the skill
- 2FA behaviour at the OAuth sign-in for 2FA roles. The Required Features page does not address it.
- Sandbox account id format in the endpoint URL.
- Client setup for Claude Code, Codex, Copilot Studio and Postman (Oracle points to SuiteAnswers
  articles that were not read).
- General availability status and regional availability. The FAQ does not say.
- The Companion SuiteApp page prints `/service/mcp/v1/...` where the connection page prints
  `/services/mcp/v1/...`. The skill uses the connection page.
- Per-tool permission requirements beyond REST Web Services (Full) and Perform Search (View),
  which Oracle's tool list names for two groups.
