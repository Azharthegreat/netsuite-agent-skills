---
name: netsuite-sandbox-refresh-checklist
description: Plan and verify a NetSuite sandbox refresh so nothing real gets emailed, charged or called, and nothing you built is lost. Use when someone says "sandbox refresh", "refresh the sandbox", "after refresh integration stopped", "tokens gone after refresh", "sandbox sent emails to customers", "scheduled scripts after refresh", "web store domain missing in sandbox", or "what does a refresh overwrite".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite sandbox refresh checklist

A refresh replaces the sandbox with a copy of production: real customers, real email addresses,
real script parameters and integration endpoints, user passwords included. The copy is not fully
faithful (tokens, OAuth 2.0 authorizations, web store domains, payment credentials and more are
left behind), and anything you built only in the sandbox is gone. People get hurt in the gap:
test emails reaching customers, a copied script posting to a live endpoint, an integration that
silently stopped, a day of unshipped work erased.

## When to use
- A refresh is being requested, is in progress, or just finished.
- An integration, web store or payment test that worked yesterday fails after a refresh.
- Someone asks what a refresh does to scripts, email, tokens or the File Cabinet.

## Workflow
A refresh is irreversible: Oracle states a request cannot be cancelled or changed once accepted
and the old sandbox cannot be restored. Requesting it, activating it and changing production
email preferences all stop for the user's yes. You prepare, check and report.

### Before the request
1. **Confirm which sandbox and the source.** A sandbox can be refreshed from production or from
   another sandbox. Name the account (placeholder: `TSTDRV1234567_SB1`) and the source.
2. **Check the calendar.** Do not request a refresh close to a scheduled NetSuite version
   upgrade: a refresh that does not finish before the upgrade fails. Duration depends on data size
   and the number of integrations.
3. **Inventory what will have to be rebuilt** (see `references/what-a-refresh-does.md`) and
   write it down with owners: integration records with tokens, M2M certificate mappings, OAuth 2.0
   authorized apps, SAML, web store domains, payment processing profiles, per-sandbox email
   settings, sandbox-only websites.
4. **Save sandbox-only work outside the sandbox.** Anything built in the sandbox and not shipped
   to production is overwritten. Import the objects into a project with `suitecloud object:import`
   (into a scratch project) and commit them, and download sandbox-only files. Changes made
   between the snapshot and activation are also not carried over.
5. **Set the email routing in production first.** The settings in the refreshed sandbox always
   revert to the sandbox email preferences saved in production (Setup > Company > Email > Email
   Preferences, Sandbox and Release Preview subtab). Choose **Send Email To** with internal test
   addresses (Oracle's suggested option) or **Do Not Send Emails**. This is a production
   setting change: ask the user, and note the value you found.
6. **Tell the team and freeze** sandbox changes until activation. Make sure no one installs
   bundles from the sandbox during the refresh.
7. **Note the Snapshot Date** (Setup > Company > Sandbox Accounts, also in the email). Work done
   after it is not in the new copy.
8. **Ask the user for the go** to request the refresh.

### At activation
9. When the ready email arrives, an administrator activates the new sandbox. Activation deletes
   the previous version. Before it: confirm step 4 is done. Ask the user: "Activate now?"

### After activation: first hour
Do these in this order. Order matters: nothing external should run before 10.
10. **Email first.** Open the sandbox email preference (Setup > Company > Email > Email
    Preferences, Email Options subtab in the sandbox) and confirm the routing is what you set.
    Send one test and see where it lands. Security emails (password reset, 2FA) always go to the
    address owner; routing does not apply.
11. **Scheduled work.** Oracle states scheduled SuiteScripts are disabled by default in a sandbox
    and scheduled Map/Reduce scripts are copied but not scheduled. Confirm in Customization >
    Scripting > Script Deployments (filter by status). Do not mass-enable. Re-enable one at a
    time after step 12.
12. **Outbound calls.** Copied script parameters and custom records can hold production API
    URLs, keys and webhook targets. Search them. Point to test endpoints before any script or
    workflow can fire. Treat copied production credentials as exposed to sandbox users.
13. **Integrations.** Create new tokens (TBA tokens are not copied), redo OAuth 2.0
    authorizations (not copied) and M2M certificate mappings (cleared), update the external
    system with the new credentials. One NetSuite Connector account can connect to only one
    NetSuite account at a time.
14. **Payments.** Re-enter credentials on each Payment Processing Profile (required after every
    refresh). Alternative payment methods are in test mode. Real card numbers are replaced with
    test numbers; use test cards only.
15. **Web store.** Websites are copied but domains are not. Set up domains again; they must be
    unique across all your sandboxes. Hard-coded links are not rewritten. Customer Center role
    assignments for customer users are not copied, so storefront logins for test customers need
    their roles assigned again. Websites that existed only in the sandbox are gone.
16. **Access.** The Access After Sandbox Refresh preference decides whether only administrators
    or all users get in. User passwords come from the source account. Grant access deliberately.
17. **SAML** configuration is not copied. Configure it again.
18. **Run the verification list** in `references/verification-checklist.md` and attach the
    filled table to the ticket. Anything not tested is written as "Not verified".
19. **Redeploy sandbox-only customizations** from your project with an SDF deploy (which stops
    for the user's yes, see `sdf-deploy-preflight`).

## Rules
- Production is not changed by a refresh, and no change is needed in production for payment
  credentials. Production email preferences for sandboxes are the one production setting this
  process uses.
- Do not trust "Send Email to Logged In User" for web store testing: web store emails, replies
  from external email clients and scheduled script error emails do not follow it.
- Workflow and system history do not travel: workflow history logs, workflow instances, system
  notes, deleted records and campaign response history are not copied.
- Saved SSN or TIN values are not copied; use test values.
- A bundle created in production never appears under Saved Bundles in the sandbox. A bundle you
  created in the sandbox and never installed in production is dropped.
- Set a reminder for every account where an M2M certificate is mapped: the mapping must be redone
  after each refresh.
- Never run a script that mass-sends, charges or posts in a freshly refreshed sandbox before the
  email, outbound and payment checks above pass.
- Do not claim the sandbox is "ready" until the verification table is filled.

## Output
- Pre-refresh inventory table: item, owner, rebuild step, done.
- The exact email preference value found and set (with the user's approval).
- Post-refresh table from `references/verification-checklist.md` with PASS, FAIL or Not verified
  and evidence for each row.
- A list of what was not checked.

## Example
Request: "Refresh the sandbox tomorrow, our order integration must keep working."

Answer shape: the integration uses TBA, so its tokens are not copied; list the record, the role,
and who updates the external system. Production email preference currently "Send Email To
test@example.com": keep. Scheduled scripts: expect disabled; inventory three needing re-enable
after the endpoint URLs in custom record `customrecord_example_endpoint` are repointed. Domain for
the web store must be re-added. Ask: "Request the refresh now?" After activation, post the filled
verification table, and "Not verified: payment capture, because test credentials were not
available".
