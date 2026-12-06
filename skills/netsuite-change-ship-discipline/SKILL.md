---
name: netsuite-change-ship-discipline
description: A workflow for shipping a NetSuite fix or change without deploy loops or "it should work" claims: all test cases written first, one change set, one sandbox deploy, evidence for every case, then a release note and a production deploy only on approval. Use when someone says "fix this bug and deploy", "ship this change", "it still fails after deploy", "redeploy and see", "is this ready for QA", "write the release note", or "verify the storefront as a logged in customer".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite change ship discipline

The expensive pattern in NetSuite work is the deploy loop: guess, deploy, look, guess again.
Each cycle costs minutes to hours, burns sandbox time, and leaves a trail of half-reverted
changes nobody can audit. The second pattern is the early "done": the code is written, so the
status says fixed, and the first person to test it is the customer. This skill replaces both with
a fixed order: tests first, one change, one deploy, evidence, approval.

## When to use
- Any fix or small feature that will be deployed to a sandbox and then production.
- A change that "still fails after the deploy".
- A request to write a release note or to say whether something is ready.
- Any storefront (SuiteCommerce) change that must be checked as a logged-in customer.

Tool-agnostic: works with SDF, the SuiteCloud IDE, manual File Cabinet uploads, a bundle, or an
admin-only configuration change.

## Workflow
Anything that writes to an account (deploy, upload, record edit, script run against data,
production change) stops for the user's explicit yes, naming the account. Sandbox first, always.

1. **Restate the problem in two lines.** Observed behaviour, expected behaviour, where it was
   seen (account, role, record, URL), and how often. If two readings would change the work,
   ask one question. Otherwise state your assumption and go on.
2. **Write every test case before touching anything.** Use `templates/test-case-table.md`.
   Include: the original bug exactly as reported, the fixed behaviour, neighbouring behaviour that
   must not change (regressions), edge data (empty, huge, special characters, zero, foreign
   currency), roles and permissions, and the negative case. Each row has an ID, preconditions
   and test data, steps, expected result, and the evidence that will prove it.
3. **Reproduce first.** Run the original-bug case on the target account before the change and
   record that it fails, with evidence. A fix for a bug you could not reproduce is a guess.
4. **Find the cause by reading, not by trying.** Execution logs, the record's system notes, the
   script and its deployment settings, the request in the browser network panel. State one
   hypothesis and the observation that would disprove it. See `references/evidence-guide.md`.
5. **Make one change set.** The smallest change that fixes the cause. List what it touches
   (scripts, objects, config, files). No unrelated clean-ups; note them separately. Commit it
   (or save the exact file versions) so the deployed thing is identifiable.
6. **Preflight.** For SDF projects run the `sdf-deploy-preflight` skill. For manual changes,
   write down the target path or record, and the previous version or value so you can put it back.
7. **Ask, then deploy once.** "Deploy change set X to sandbox <account>?" Wait for yes. One
   deploy. Note the time, the account and the version.
8. **Verify every case.** Run the table row by row on the sandbox. Record PASS or FAIL and the
   evidence. Run the regression rows even when the fix looks unrelated. For a storefront, follow
   `references/storefront-as-test-customer.md`.
9. **If a case fails: no blind retry.** Do not redeploy the same change hoping for a different
   result. Read the evidence, write a new hypothesis, change the table if the failure shows a
   missing case, and make a new change set. After two failed hypotheses, stop and report what you
   know and what you need. A single retry is allowed only for a transient failure with a named
   cause (a timeout, a cache that has not yet expired) and you say so.
10. **Report status in the right words.** See `templates/status-report.md`. "Ready for QA" means
    every row passes in the sandbox with evidence and the release note exists. It does not mean
    the code is written. "Done" means verified in production.
11. **Write the release note** with `templates/release-note.md`: what changed, why, what was
    tested, what was not, rollback, and the exact change set.
12. **Production only on approval.** Present the release note and ask: "Deploy the same change
    set to production <account>?" After yes, deploy exactly the change set that passed in the
    sandbox. Run the smoke subset of the table in production (read-only checks where possible).
    Report PASS or FAIL with evidence. If production fails, use the rollback in the note and stop.

## Rules
- Tests precede the change. A table written after the deploy is a description, not a test.
- One change set per deploy. Mixed change sets make a failure impossible to attribute.
- Evidence is something a second person can open: a screenshot with URL and time, a record ID and
  its field values, a log line with its timestamp, a saved search result. "Looked fine" is not
  evidence.
- A row not run is "Not verified". It is never PASS by implication.
- Check what you deployed is what is running. Script file version, deployment status and
  log level, and (for the storefront) the asset actually loaded by the page. A stale cache or a
  deployment left in Testing status looks exactly like a failed fix.
- Test with the role that will use the feature, not as an administrator. Permissions failures
  are invisible to admins.
- Use test data you created. Do not edit real customer records to test. Email routing in the
  sandbox must be safe first (see `netsuite-sandbox-refresh-checklist`).
- After a sandbox refresh, redo the verification from the top; do not assume earlier results
  carry over.
- If the user says "just redeploy it", say what has changed since the last deploy. If nothing
  has, say a redeploy is not a test and offer to read the logs instead.
- Never push a production change to "see if it works". Production deploys are verification, not
  experiments.

## Output
- Test case table (all rows) before the change, with the baseline result of the bug case.
- Root cause statement with the evidence that supports it.
- Change set list (files, objects, version or commit).
- Filled table after the sandbox deploy with PASS, FAIL or Not verified and evidence.
- Status line in the allowed words, release note, and the explicit approval question for
  production.

## Example
Request: "Customers on the storefront see the wrong tax on the cart for one tax code. Fix it."

Answer shape: restated problem; 9 test rows (the bad tax code as the logged-in test customer, two
other tax codes, a zero-tax item, a foreign-currency cart, guest checkout, an admin view, a sales
rep role, a repeat after logout) with the bug row run first and failing, evidence attached;
cause read from the script log and the item tax schedule; one change set (one script, no
unrelated edits); preflight; "Deploy change set to sandbox <account>?"; after yes, one deploy,
nine rows run with screenshots and record IDs; "Ready for QA, 9 of 9 pass in sandbox; not
verified: nothing"; release note; "Deploy the same change set to production <account>? Waiting for
your yes."
