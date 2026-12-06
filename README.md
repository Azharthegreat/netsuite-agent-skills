# NetSuite Agent Skills

![Skills](https://img.shields.io/badge/skills-22-2ea44f) ![License: MIT](https://img.shields.io/badge/license-MIT-blue) ![SuiteScript 2.1](https://img.shields.io/badge/SuiteScript-2.1-0b6fb6) ![Claude Code](https://img.shields.io/badge/Claude%20Code-ready-d97757) ![Codex](https://img.shields.io/badge/Codex-ready-111111) ![Cursor](https://img.shields.io/badge/Cursor-ready-5b5bd6)

![NetSuite Agent Skills](assets/social-preview.png)

22 skills that teach Claude Code, Codex and Cursor how NetSuite actually behaves. An AI agent
left alone will happily invent an `N/` module member, send email from a free-text author, run a
Map/Reduce that swallows its errors, or deploy a whole FileCabinet when you meant one folder.
These skills give it the ordered checks, the real limits and the stop points a NetSuite
developer learns the hard way.

Every fact is checked against Oracle's NetSuite Help Center, and the sources are listed in each
skill's `references/sources.md`. Where Oracle's own pages are silent or disagree, the skill says
so and tells you what to confirm in your account. The Python checkers run offline, use only the
standard library and ship with their own tests.

## SuiteScript

| Skill | What it does |
| --- | --- |
| [suitescript-truth-check](skills/suitescript-truth-check) | Checks SuiteScript 2.x against a catalog of real `N/` modules, members, enums and entry points, and names the closest real API for every invented one. |
| [suitescript-governance-guard](skills/suitescript-governance-guard) | Estimates governance units per entry point and per loop iteration before you deploy, with line numbers and a fix for each hot spot. |
| [suitescript-mapreduce-builder](skills/suitescript-mapreduce-builder) | Writes a Map/Reduce for a bulk job: correct keys, idempotent writes, a summarize stage that reports every error, sane deployment settings. |
| [user-event-not-firing-triage](skills/user-event-not-firing-triage) | Ordered diagnosis for "my User Event did not run": status, audience, Applies To, event type, context filtering, how the record was saved. |
| [suitescript-client-script-patterns](skills/suitescript-client-script-patterns) | Fixes client script traps: `fieldChanged` loops, sourcing timing, `sublistChanged` re-entry, `currentRecord` vs `record`, dialogs in `saveRecord`. |
| [netsuite-email-from-script](skills/netsuite-email-from-script) | Sends email with `N/email` the right way: Employee author from a List/Record parameter, `relatedRecords`, attachments, `send` vs `sendBulk`. |
| [suiteflow-vs-suitescript-decider](skills/suiteflow-vs-suitescript-decider) | Workflow, User Event, client, scheduled or Map/Reduce? A scoring rubric, documented limits and six worked scenarios. |

## SuiteQL and saved searches

| Skill | What it does |
| --- | --- |
| [suiteql-cookbook](skills/suiteql-cookbook) | Ready-to-run SuiteQL recipes for open orders, AR aging, inventory by location, dead items and more, each with the permission it needs. |
| [suiteql-from-saved-search](skills/suiteql-from-saved-search) | Translates a saved search into SuiteQL: table mapping, join paths, `BUILTIN.DF`, `BUILTIN.CONSOLIDATE`, mainline and taxline flags. |
| [saved-search-performance](skills/saved-search-performance) | An ordered checklist for slow saved searches and queries, and when to move the job to SuiteQL, Map/Reduce or a scheduled export. |

## Data, logs and imports

| Skill | What it does |
| --- | --- |
| [netsuite-csv-import-mapper](skills/netsuite-csv-import-mapper) | Plans a CSV import before anyone clicks Import, then checks the file for missing keys, duplicate external ids and bad formats. |
| [netsuite-script-log-triage](skills/netsuite-script-log-triage) | Groups an exported execution log by error signature, script and deployment, and explains `SSS_USAGE_LIMIT_EXCEEDED` and friends. |

## Integrations and deployment

| Skill | What it does |
| --- | --- |
| [netsuite-oauth2-m2m-setup](skills/netsuite-oauth2-m2m-setup) | OAuth 2.0 client credentials from certificate to token, with an offline JWT claim checker for when the token endpoint says no. |
| [restlet-api-designer](skills/restlet-api-designer) | A RESTlet an outside system can call safely: validation, one JSON envelope, error mapping, idempotency keys, governance checks. |
| [sdf-deploy-preflight](skills/sdf-deploy-preflight) | Checks an SDF project before `project:deploy`: missing script files, broad `deploy.xml` paths, manifest dependencies. |
| [netsuite-sandbox-refresh-checklist](skills/netsuite-sandbox-refresh-checklist) | Before and after a sandbox refresh, so nothing real gets emailed, charged or called and nothing you built is lost. |
| [netsuite-change-ship-discipline](skills/netsuite-change-ship-discipline) | Ship a fix without deploy loops: test cases first, one change set, one sandbox deploy, evidence per case, then production on approval. |

## SuiteCommerce

| Skill | What it does |
| --- | --- |
| [sca-extension-scaffold](skills/sca-extension-scaffold) | Scaffolds a SuiteCommerce or SCA extension with collision-safe template names, entry point, views, Sass and services. |
| [sca-extension-deploy-checklist](skills/sca-extension-deploy-checklist) | Fetch first, deploy to a dev domain, activate only the extension in Extension Manager, never the theme, then verify logged in. |
| [suitecommerce-storefront-verify](skills/suitecommerce-storefront-verify) | Playwright checks that log in as a test customer first and prove the session before testing anything. |

## Roles and access

| Skill | What it does |
| --- | --- |
| [netsuite-customer-web-access](skills/netsuite-customer-web-access) | Grants or fixes Customer Center and web store login from the parent customer's Access subtab, and diagnoses "cannot log in". |
| [netsuite-role-permission-audit](skills/netsuite-role-permission-audit) | Least-privilege audits and "why can't user X do Y", with a script that diffs two exported role permission CSVs. |

## Install

| Agent | Skills directory |
| --- | --- |
| Claude Code | `~/.claude/skills/` (or `.claude/skills/` inside a project) |
| Codex | `~/.codex/skills/` |
| Cursor | `.cursor/skills/` inside a project |

```bash
git clone https://github.com/Azharthegreat/netsuite-agent-skills.git
cp -r netsuite-agent-skills/skills/* ~/.claude/skills/
```

Run a skill's tests:

```bash
cd skills/sdf-deploy-preflight && python -m unittest discover -s tests
```

## Ground rules every skill follows

- **Sandbox first, production on your yes.** Deploys, imports, mass updates and deletes stop
  for explicit approval.
- **Real APIs only.** Unverified details are labelled, never guessed.
- **No account data.** Examples use placeholders such as `TSTDRV1234567` and `customscript_example`.

Wrong fact, or a NetSuite behaviour that changed? Open an issue with the Help Center link.
Stars help other NetSuite developers find the repo.

More skills for coding agents: [agent-skills](https://github.com/Azharthegreat/agent-skills).

## License

MIT. See [LICENSE](LICENSE). Not affiliated with Oracle. NetSuite and SuiteScript are
trademarks of Oracle.

Built by [Muhammad Azhar](https://github.com/Azharthegreat), NetSuite architect for 10+ years ·
[LinkedIn](https://www.linkedin.com/in/azharthegreat/) ·
ORCID [0009-0003-4054-6614](https://orcid.org/0009-0003-4054-6614)
