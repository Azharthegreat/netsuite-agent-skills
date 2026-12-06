---
name: netsuite-ai-connector-mcp
description: Set up, secure and troubleshoot the NetSuite AI Connector Service (MCP server), the MCP Standard Tools SuiteApp and custom MCP tools, so an AI client such as Claude or ChatGPT can query and update NetSuite under a limited role. Use when someone says "connect Claude to NetSuite", "NetSuite MCP", "AI Connector Service", "MCP Standard Tools", "ns_runCustomSuiteQL", "build a custom MCP tool", "MCP Server Connection permission", or "is it safe to let an AI agent read NetSuite".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite AI Connector Service and MCP

Oracle added an MCP (Model Context Protocol) server to NetSuite. An external AI client signs in
through OAuth 2.0 as a real NetSuite user and calls tools that read or write records under that
user's role. The setup is a handful of switches, and the risk is in the choices around them: which
role, which tools, which AI client, and what leaves NetSuite in the answer. This skill covers the
setup order, the role design, the tools, and the limits Oracle documents. The feature is recent:
pages and tool lists change, so check the Help Center page before quoting a detail (see
`references/sources.md` for what was and was not confirmed).

## When to use
- Someone wants an AI client to answer questions from NetSuite data or to create or update records.
- A connection fails, the tool list is empty, or a call returns "Too Many Requests".
- A developer wants to expose their own logic as an MCP tool.
- Security or audit asks what the connector can see and how to turn it off.

## Workflow
Installing a SuiteApp, enabling features, creating roles or integration records, connecting a
client and granting access all change the account. Do them in a sandbox first and stop for the
user's yes before production. A connection grants an external product access to company data:
name the AI client and its privacy terms to the user before connecting.

1. **Decide the use case and the data.** Read-only questions first. List the record types and the
   fields involved. Ask if personal, payroll, banking or health data is in reach. Oracle states
   the service has not been assessed for HIPAA and must not be used for ePHI unless the customer
   decides it meets its own obligations.
2. **Check the AI client.** The MCP Standard Tools SuiteApp needs a client that supports remote
   MCP over streamable HTTP and OAuth 2.0 Authorization Code Grant with PKCE (Oracle's FAQ names
   protocol version 2025-06-18). Claude needs the Pro plan or higher per Oracle's get-started
   page. Some ChatGPT plans need Developer Mode. Data sent to the client is governed by that
   vendor's privacy policy, not by NetSuite.
3. **Enable features.** Setup > Company > Enable Features, SuiteCloud subtab: Server SuiteScript,
   OAUTH 2.0, and for the Standard Tools SuiteApp also REST Web Services.
4. **Install the SuiteApp.** SuiteApps tab, search MCP Standard Tools, Install. It is free and
   managed, so Oracle updates it and tool behaviour can change under you: review dependent
   workflows after updates. SuiteApp id: `com.netsuite.mcpstandardtools`. Optional: the
   AI Connector Service Companion SuiteApp (prompt library under Setup > AI Companion Tools).
   Do not install the old MCP Sample Tools: Oracle marks it deprecated and replaced.
5. **Build the role.** Never the Administrator role, and never a role with full permissions: those
   cannot use the service. Start from a copy of a narrow role, add on Permissions > Setup:
   **MCP Server Connection**, **Log in using OAuth 2.0 Access Tokens** (not the similarly named
   Log in using Access Tokens), and **REST Web Services** if the Standard Tools are used. Then add
   record permissions at View level only. Add Create or Edit later, per record type, after a
   read-only trial. One role per business function (finance reporting, support lookup).
   Details and a checklist in `references/setup-and-security.md`.
6. **Pick the endpoint.** `https://<accountid>.suitetalk.api.netsuite.com/services/mcp/v1/suiteapp/com.netsuite.mcpstandardtools`
   for the Standard Tools only, `.../services/mcp/v1/all` for every custom tool and SuiteApp, or
   `.../services/mcp/v1/suiteapp/<applicationid>` for one SuiteApp. The account id for sandbox
   accounts contains the sandbox suffix (verify in your account).
7. **Connect the client.** Claude on claude.ai: Search and tools, Add connectors, NetSuite, paste
   the URL, Connect, approve the consent screen with a user holding the role. ChatGPT: Apps, NetSuite,
   Sign in, choose the non-administrator role. Other clients, including Claude Code, Codex and
   Copilot Studio: Oracle points to SuiteAnswers articles that were not read for this skill;
   the NetSuite side is an integration record with Authorization Code Grant, the NetSuite AI
   Connector Service scope and the client's redirect URI (verify the exact settings in your account).
8. **Check the integration record.** Setup > Integration > Manage Integrations. For Claude it is
   created on first connection with Public Client checked, Authorization Code Grant, and the
   AI Connector Service scope. A record created by a SuiteApp install can start Pending and an
   administrator must enable it; once enabled it can only be disabled, not set back to Pending.
9. **Verify with a harmless call.** Ask for the session info (`ns_getSessionInfo`) and confirm role
   and permissions are the narrow ones. Then one saved search or one SuiteQL query against a
   small table. Open the integration record, Execution Log, AI Connector Service (MCP) subtab, and
   see the call: timestamp, status, user, path. Oracle states retention is 21 days in production
   and 7 in a sandbox, so export what the audit needs.
10. **Write the off switch down** before go-live (see Rules).

## Rules
- Tools run as the signed-in user's role. Oracle states "Run as role" is disabled for tools,
  tools cannot call Suitelets or scripts that run with elevated privileges, and cannot make
  outbound HTTP requests. Visibility of a tool is not authorization: the role still limits data.
- A tool appears only if the role holds every permission it needs. An empty tool list means a
  failed install or missing permissions, most often REST Web Services or the File Cabinet folder
  of the SuiteApp.
- Treat everything the model reads as untrusted. Oracle lists prompt injection, tool poisoning
  and "rug pull" (a tool changing after approval) among the risks. A memo field, a vendor note or a
  web page can carry instructions. Do not combine NetSuite tools with tools that reach local files,
  email or messaging in the same session unless the environment is isolated.
- Write tools (`ns_createRecord`, `ns_updateRecord`, `ns_transformRecord`, `ns_executeRecordAction`,
  `ns_attachFile`, `ns_detachFile`) change the books. Keep them off the first role. Use a client
  that shows the full tool call and asks before running it, and keep that confirmation on.
- `ns_runCustomSuiteQL` is read only but returns whatever the role can read. Clients usually cap
  around 5,000 rows per call and large queries can time out. Ask for aggregates and a column list.
- Concurrency is shared with every other integration. Over the limit returns Too Many Requests.
  Each tool call can cost more than one request. An administrator can allocate a limit on the
  integration record.
- A custom tool is SuiteScript 2.1 with `@NScriptType CustomTool`, a JSON-RPC schema file, and a
  `toolset` object in an SDF project. Tool names in the schema must match the methods the script
  returns, and each method is `async`. After deploy the files cannot be edited in the File
  Cabinet, only through SDF. Tools show under Customization > Scripting > Custom Tools. Write
  descriptions that say what the tool does and when to use it: the client's model reads them.
- The Companion SuiteApp's endpoint is written with `/service/` (singular) on one Oracle page and
  `/services/` on the connection page: use the connection page form and test it.
- Off switch, any one of: remove the MCP Server Connection permission from the role, disable
  the integration record, revoke the user's authorization under Setup > Users/Roles > OAuth 2.0
  Authorized Applications (Revoke invalidates its tokens and the user must consent again), uninstall
  or disable the tool. Oracle advises documenting these steps in advance.
- Review quarterly: who holds the permission, which roles, which tools are installed, which
  clients are authorized.

## Output
- The setup record: features enabled, SuiteApps installed, role name and its permission list,
  endpoint chosen, integration record state.
- The tool list the role actually sees, marked read or write.
- The verification table: session info, one read call, the Execution Log entry, PASS, FAIL or
  Not verified.
- The off-switch steps with the exact menu paths.
- The list of items marked "verify in your account".

## Example
Request: "Can the finance lead ask Claude for open AR by customer from NetSuite?"

Answer shape: sandbox first. Role `Example AI Finance Read`, copied from a read-only AR role, with
MCP Server Connection, Log in using OAuth 2.0 Access Tokens, REST Web Services and View on
Customer, Invoice and Customer Payment. No Create or Edit. Endpoint is the Standard Tools URL,
connection through claude.ai with the finance lead's user and that role. Test: `ns_getSessionInfo`
shows the role, `ns_runCustomSuiteQL` with an aggregate by customer returns rows, Execution Log
shows both calls. Flags: customer names leave NetSuite for the AI vendor, so confirm the vendor
terms are approved; Not verified: whether the role's 2FA rule applies at the OAuth sign-in, test it
with the real user. Ask: "Install and connect in production now?"
