# Extension deploy checklist

Copy this file per release. Replace every placeholder. Tick a box only after you saw the evidence.

## 0. Target
- Account: TSTDRV1234567 (production / sandbox name: ______)
- Root development directory used: ______
- Website: ______   Domain: ______   (development domain first: yes / no)
- Extension name: ______   Previous version: ______   New version: ______
- Approved by (name, date, and which environment): ______

## 1. Access
- [ ] Role used by the tools has fetch and deploy permissions (Administrator, SCDeployer, or custom role per developer-roles.md)
- [ ] Token approved by the user in the browser; no secrets written to files or logs

## 2. Before snapshot (Commerce > Extensions > Extension Manager)
- [ ] Row status is Complete (not Pending, In Process or Error)
- Theme: ______
- Active extensions and versions:
  - ______
  - ______
  - ______
- Date and Activated By on the row: ______

## 3. Local work protected, target fetched
- [ ] `git status` clean or committed
- [ ] `gulp extension:fetch` run against this account and domain
- [ ] `git diff` reviewed; changes by other developers merged: yes / none found
- [ ] Version bumped in manifest.json and commit tagged

## 4. Local checks
- [ ] `gulp validate` passes
- [ ] `gulp extension:local` page loads, console has no new errors
- [ ] SuiteScript and JSON changes noted as "testable only after deploy and activation"

## 5. Deploy (ask first)
- [ ] User said yes to: account ______, domain ______, extension ______, version ______
- [ ] `gulp extension:deploy` finished without errors (command and flags used: ______)
- [ ] Not used: `--advanced`, `--reactivate`, `gulp reactivate --update`, `gulp clear`

## 6. Activation (Extension Manager > Edit the same row)
- [ ] Page reloaded before editing
- [ ] Only the Extensions tab changed; Themes tab untouched
- [ ] Only this extension changed; all other extensions identical to the before snapshot
- [ ] Companion theme extension still active (if the theme needs one)
- [ ] Activate clicked once; Status returned to Complete at ______ (time)
- If Error: log text copied to the report, no repeated activations

## 7. Cache
- [ ] Cache Invalidation Request created: whole domain, request id ______
- [ ] Cache Invalidation Status shows done
- [ ] Browser cache bypassed in the test session (fresh profile or hard reload)

## 8. Storefront verification
- [ ] Logged in as test customer; session confirmed (see suitecommerce-storefront-verify)
- [ ] Each test case has a screenshot: ______
- [ ] Logged-out visit checked
- [ ] No new console errors or failed requests
- [ ] Theme and other extensions behave as in the before snapshot

## 9. After snapshot
- Theme: ______  (must equal the before snapshot)
- Active extensions: ______  (only the intended one differs)

## 10. Rollback note
- Previous version: ______ (tag: ______)
- Previous active extension list: see section 2
- Rollback action chosen if needed: ______ (confirm with the user before running it)

## 11. Promotion
- [ ] Production go-ahead received in writing for this release: ______
- [ ] Sections 2 to 9 repeated for production
- Not verified / open items: ______
