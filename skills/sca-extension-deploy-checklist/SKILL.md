---
name: sca-extension-deploy-checklist
description: Safe deploy and activation of a SuiteCommerce or SCA extension: fetch the target account first, deploy to a sandbox or development domain, activate only the Extensions selection in Extension Manager without touching the theme or other extensions, invalidate the cache, and verify on the storefront while logged in. Use when a user says "deploy my extension", "gulp extension:deploy", "activate in Extension Manager", "my extension change is not showing", or "release this to production".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# SCA extension deploy and activation checklist

The pain: `gulp extension:deploy` only uploads files, and the Extension Manager edit page applies the
whole selection for a domain. A stale page, a wrong tab or an overwritten extension version changes a
live store for everyone. This skill is the order of operations that keeps one person's deploy from
undoing another's, and the places to stop and ask.

## When to use
- Deploying a new or changed extension to any account.
- Activating, updating or deactivating extensions on a domain.
- "I deployed and nothing changed" on the storefront.
- Not for building the extension (use `sca-extension-scaffold`) or for the browser checks in step 11
  (use `suitecommerce-storefront-verify`).

## Workflow
Fill in `templates/deploy-checklist.md` as you go. Every account and domain value is a placeholder until the user supplies it.

1. Pin the target. Ask for: account (production or which sandbox), website, domain, extension name,
   new version. Use the root development directory that belongs to that account. Default target is a
   sandbox or development domain. Production only after the user says so for this release.
2. Check access. The role used by the tools needs fetch and deploy permissions: Administrator and
   SCDeployer have them; a custom role needs the permissions and script-deployment audience entries in
   `references/developer-roles.md`. Authentication is token based and approved by the user in the browser.
   Never ask for or store tokens, passwords or consumer secrets in files, logs or chat.
3. Snapshot what is live. In NetSuite open Commerce > Extensions > Extension Manager, find the row for
   the website and domain, and record: theme, every active extension with version, and Status.
   Continue only if Status is Complete. If it is Pending or In Process another activation is running
   (activations queue); wait. If it is Error, stop and report the log.
4. Protect local work, then fetch. `gulp extension:fetch` (add `--account <id>` for account-specific
   domains) replaces local copies of active extensions. Oracle's advice is to deploy first, which
   would overwrite others' changes in the account. Instead commit or stash local work, run the fetch,
   and read `git diff`. If files changed that you did not write, someone else deployed. Merge their
   changes in before going on. Fetch cannot download published SuiteApp extensions and only returns extensions that are active.
5. Bump `version` in `manifest.json`. Deploying a version number that already exists overwrites the
   files uploaded for it, which destroys the only copy of the last good release. Tag the commit.
6. Validate and test locally: `gulp validate`, then `gulp extension:local`. SuiteScript services and
   JSON configuration are not testable locally until deployed and activated.
7. STOP and confirm with the user: account, domain, extension, version, and that this is the
   sandbox or development domain. Then run `gulp extension:deploy` (with `--account <id>` if needed).
   Avoid `--advanced` (rewrites stored metadata), `--reactivate`, and `gulp reactivate --update`
   (reactivates every extension and theme on the site and updates them to the latest versions).
   `--source <types>` deploys only chosen file types (for example `templates,sass`), useful for a hot fix.
8. Deploy is not activation. Files sit in the File Cabinet until activated. Open Extension Manager,
   reload the page, click Edit on the same row you recorded in step 3.
9. Change only the Extensions selection. Tick your extension (the new version). Do not open or change
   the Themes tab, and leave every other extension exactly as recorded. Clearing an Active box
   deactivates that extension, and Oracle notes Extension Manager removes anything you deselected.
   Some themes need their companion theme extension active, so never untick it. Click Activate.
10. Wait for Status to return to Complete. On Error open the log link and report it; do not
    re-activate repeatedly. Then clear the cache: Commerce > Content Management > Cache Invalidation
    Requests > New, select the domain, choose the whole domain, submit, and watch Cache Invalidation
    Status. Oracle requires this after a domain's first activation; for later updates it is the usual
    cure for stale content. It clears CDN and internal caches only, not the visitor's browser cache.
11. Verify on the storefront while logged in as a test customer (and once logged out). Compare against
    the step 3 snapshot: theme unchanged, the other extensions still active.
12. Promote to production only on a fresh explicit yes, repeating steps 3 to 11 against the production
    root directory and domain. Record the previous version and active list so a rollback is a known action.

## Rules
- Test activations and updates on a development domain before a live site (Oracle best practice).
- One activation processes at a time per Extension Manager queue. Do not click Activate twice.
- A theme must stay active for the domain; only one theme per domain. Leave the Themes tab alone.
- An extension is hidden on the activation page if its `target_version` does not match the site, which
  looks like "deploy worked but I cannot see it". Check the manifest target before anything else.
- SuiteCommerce MyAccount supports only the SC Base Theme and certain extensions; do not assume a
  custom extension runs there.
- Never deactivate or replace a shared or common extension that other teams depend on without asking
  its owner. Prefer a new extension over changing a shared one.
- If a failed activation needs isolating, Oracle community guidance is to activate only the SC Base
  Theme with no extensions and add back one at a time. Do that on a development domain only.
- Keep one root development directory per account so a deploy cannot go to the wrong account. Use
  `--to` only when you intend to switch target accounts.
- `gulp clear` deletes `DeployDistribution`, `LocalDistribution` and the `.nsdeploy` file. Do not run it to "tidy up".

## Output
- The filled checklist (before and after Extension Manager snapshots, version, commands run, cache request id).
- A one-line verdict per check and an explicit list of anything not verified.
- The rollback note: previous version and previous active extension list.

## Example
Request: "Ship version 1.2.0 of our delivery-date extension."
Answer shape: ask for account, domain, theme; snapshot Extension Manager (Complete, theme and list
recorded); commit, `gulp extension:fetch`, `git diff` shows one unexpected file change from another
developer, merge it; bump to 1.2.0; `gulp validate`; stop and ask "deploy 1.2.0 to the dev domain of
account TSTDRV1234567 now?"; after yes, deploy, edit the activation, tick only the extension, Activate,
wait for Complete, whole-domain cache invalidation, verify logged in, report; production waits for a separate yes.
