# Setup checklist, tools and security notes

Everything below comes from the Oracle pages listed in `sources.md` unless marked "verify in your
account". The service is recent and the pages are revised often. Read the live page before relying
on a detail.

## Setup checklist (sandbox first)
| # | Step | Where | Done |
|---|---|---|---|
| 1 | Enable Server SuiteScript and OAUTH 2.0 | Setup > Company > Enable Features, SuiteCloud subtab | |
| 2 | Enable REST Web Services (Standard Tools only) | same page | |
| 3 | Install MCP Standard Tools | SuiteApps tab, search MCP Standard Tools, Install | |
| 4 | Create the dedicated role | Setup > Users/Roles > Manage Roles | |
| 5 | Add MCP Server Connection | role, Permissions > Setup subtab | |
| 6 | Add Log in using OAuth 2.0 Access Tokens | same subtab | |
| 7 | Add REST Web Services permission | same subtab (Standard Tools) | |
| 8 | Add record permissions, View only | role, Permissions subtabs | |
| 9 | Give the SuiteApp folder access to the role if File Cabinet tools are used | File Cabinet folder restrictions | |
| 10 | Assign the role to the test user | Employee record, Access subtab | |
| 11 | Connect the client with that user | AI client | |
| 12 | Check the integration record and Execution Log | Setup > Integration > Manage Integrations | |
| 13 | Record the off-switch steps | runbook | |

Roles that cannot use the service: Administrator, and any role with full permissions to NetSuite
features. Oracle states NetSuite blocks them to limit damage if the AI client is compromised.

The three permissions in steps 5 to 7 are separate. Do not confuse "Log in using OAuth 2.0 Access
Tokens" with "Log in using Access Tokens", which belongs to token-based authentication.

With the permission MCP Server Connection, Oracle notes a user can create and update any record
type available through REST if their other permissions allow it. That is why the first role
carries View only.

## Endpoints
| Scope | URL |
|---|---|
| MCP Standard Tools only | `https://<accountid>.suitetalk.api.netsuite.com/services/mcp/v1/suiteapp/com.netsuite.mcpstandardtools` |
| One SuiteApp | `https://<accountid>.suitetalk.api.netsuite.com/services/mcp/v1/suiteapp/<applicationid>` (id is `<publisherid>.<projectid>`) |
| All custom tools (SuiteApps and account customization projects) | `https://<accountid>.suitetalk.api.netsuite.com/services/mcp/v1/all` |

## Integration record behaviour
- Created automatically after the first Claude connection. Public Client checked, Authorization
  Code Grant, scope NetSuite AI Connector Service, Redirect URI filled in. State and Concurrency
  Limit can be edited.
- ChatGPT with custom tools needs a new integration record per new connection (Oracle's note).
- For other clients created by a SuiteApp: a record with the AI Connector Service scope can be
  Pending until an administrator enables it. Enabled cannot return to Pending, only to disabled.
  If the scope is missing, recreate the record. Without a SuiteApp, create it manually (Oracle's
  OAuth 2.0 integration record topic).
- Execution Log, AI Connector Service (MCP) subtab: timestamp, duration, status, user email,
  HTTP status, method, URL path. Retention 21 days production, 7 days sandbox.

## MCP Standard Tools (Oracle's list, 25 tools in 7 groups)
Read or write marked from the tool names and Oracle's descriptions; only `ns_runCustomSuiteQL` is
stated by Oracle to be read only. Check each tool's own page for its permission list.

| Group | Tools | Kind |
|---|---|---|
| File Cabinet | ns_getFolderByPath, ns_getIdFromPath, ns_getPathFromId, ns_searchFiles | read |
| File Cabinet | ns_attachFile, ns_detachFile | write |
| Record | ns_getRecord, ns_getRecordTypeMetadata, ns_getRecordTransformMetadata | read |
| Record | ns_createRecord, ns_updateRecord, ns_transformRecord | write |
| Record action | ns_getRecordActionMetadata | read |
| Record action | ns_executeRecordAction | write, depends on the action |
| Report | ns_listAllReports, ns_runReport, ns_getAccountingBooks, ns_getAccountingContexts, ns_getNexusIds, ns_getSubsidiaries | read |
| Runtime | ns_getSessionInfo | read |
| Saved search | ns_listSavedSearches, ns_runSavedSearch | read |
| SuiteQL | ns_runCustomSuiteQL, ns_getSuiteQLMetadata | read |

Oracle's FAQ: reports do not support accounting periods through the connector, supported filters
vary by report, and the selected subsidiary affects the results. A separate page lists MCP Apps
(interactive UI inside compatible clients): not read for this skill.

## Custom tools
Pieces: a SuiteScript 2.1 script with `@NScriptType CustomTool` (one `async` function per tool),
a JSON-RPC schema file describing each tool's name, description and input parameters, and an SDF
`toolset` object that points at both, sets exposure and the permissions needed to see the tool.
For an interactive MCP App add `_meta.ui.resourceUri` to the tool definition and ship a
self-contained HTML file.

Prerequisites: Server SuiteScript, OAuth 2.0 and SDF enabled, a SuiteCloud SDK tool, and a role
with the AI Connector permissions. Project type: SuiteApp project or account customization
project. Oracle's sample tools live in the `MCP-Sample-Tools` folder of Oracle's public SuiteCloud
samples repository. The older MCP Sample Tools SuiteApp is deprecated (no new installs from
September 2025) and meant for demonstration only.

What a custom tool cannot do (Oracle): run as another role, call Suitelets or elevated scripts,
make outbound HTTP requests. Design them as thin, role-checked reads or narrow writes.

Removal: ACP toolsets, delete icon on Customization > Scripting > Custom Tools. SuiteApp toolsets,
uninstall the SuiteApp.

Safe tool design (not from Oracle, general practice):
- One purpose per tool, a schema with required parameters and bounds (date range, row limit).
- Writes take an explicit record id, never "match by name".
- Return only fields the tool's role needs. Do not echo secrets or full records.
- Log the tool name and arguments in the script's own log for correlation with the Execution Log.
- Put new tools in a separate SuiteApp or project so they can be removed alone.

## Risks Oracle names, and the matching control
| Risk | Control |
|---|---|
| Prompt injection from record text, files or web content | Narrow role, read-only first, client that shows tool calls, no mixed tools |
| Tool poisoning or tool drift (description changes after approval) | Approved tool list, review after each SuiteApp update, namespaces |
| Unintended action (payments, approvals) | No write permission on the first role, client confirmation on |
| Data corruption | Same, plus system notes on the record types in scope |
| Sensitive data disclosure to the AI vendor | Vendor terms approved, no ePHI, field level discipline in queries |
| Client ignores policy | Approved client list, fail-closed clients |

Oracle also advises: grant MCP permission only to users who need it, create separate roles per
tool set, review users, roles, tools, namespaces, authorized agents and consent grants
periodically, and review the NetSuite MCP log alongside the AI client's own logs.

## Not verified here
- 2FA behaviour at the OAuth sign-in for a role that requires 2FA.
- The exact sandbox account id format in the endpoint.
- Settings for clients other than Claude on claude.ai and ChatGPT (Claude Code, Codex, Copilot
  Studio, Postman): Oracle points to SuiteAnswers articles.
- Whether the service is generally available in every data center and edition.
