# Contributing

New skills and fixes are welcome. A wrong NetSuite fact is a bug: open an issue with the Help Center link, or a pull request that fixes it and cites the page.

Every skill follows the guide below.


Audience: NetSuite developers, admins and consultants using Claude Code, Codex or Cursor.
Goal: each skill fixes one real, recurring NetSuite pain.

## Hard rules
1. Public knowledge only. Facts come from Oracle's NetSuite documentation
   (docs.oracle.com/en/cloud/saas/netsuite/...) and widely known NetSuite behaviour.
   Never include any company, client, account id, domain, URL of a real store, person,
   email, ticket id, record internal id from a real account, or sandbox name.
   Use placeholders: customscript_example_mr, customrecord_example, 123, example.com, TSTDRV1234567.
2. Accuracy over volume. Every API name, module, method, enum, limit and SuiteQL table/column
   must be real. Verify against Oracle docs with WebFetch/WebSearch when unsure. If you
   cannot verify a detail, leave it out or mark it "verify in your account".
   Put the doc URLs you relied on in references/sources.md.
3. English only. No em dash character anywhere (use commas, colons, full stops, brackets).
   No emoji. No marketing words (powerful, seamless, robust, leverage, unlock, comprehensive).
4. Safe by default: anything that writes to NetSuite (deploys, imports, deletes, mass updates,
   record saves in production) stops and asks the user first. Sandbox before production.
5. Scripts: Python 3.8+ standard library only, offline, no network, read inputs from files
   the user passes. Every script ships tests in tests/ (python -m unittest discover -s tests)
   and at least one fixture in fixtures/. JS/SuiteScript templates are SuiteScript 2.1
   (@NApiVersion 2.1) with JSDoc tags NetSuite requires.

## Folder layout
skills/<skill-name>/
  SKILL.md            (required)
  references/         (deeper docs the agent reads on demand; sources.md required)
  templates/          (optional: SuiteScript / XML / SQL templates)
  scripts/ tests/ fixtures/   (only when the skill has a checker or generator)

## SKILL.md shape
---
name: <skill-name>            (lowercase-hyphen, equals folder name)
description: <one or two sentences: what it does AND when to use it, with trigger words
  a user would actually type, e.g. "Use when a User Event script does not run...">
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# <Title>
One short paragraph: the pain, in concrete terms.
## When to use
## Workflow            (numbered steps the agent follows; name the checks, the order, the stop points)
## Rules               (hard rules / gotchas, each a real NetSuite behaviour)
## Output              (what the agent hands back)
## Example             (a realistic request and the shape of the answer)
Keep SKILL.md under ~250 lines; push long tables into references/.
