---
name: bundle-installation-script
description: Writes and reviews SuiteScript 2.1 Bundle Installation scripts (beforeInstall, afterInstall, beforeUpdate, afterUpdate, beforeUninstall): the params each entry point gets, version checks, prerequisite checks that block an install, what can and cannot run there, and how it differs from the SDF Installation script used by SuiteApps. Use when someone asks for an "installation script", "beforeInstall", "afterUpdate", "run code when a bundle installs", "migrate data on bundle update", or a bundle install fails with an Installation Error.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Bundle Installation Script

A bundle that needs setup lands in a target account with no setup done: a required feature is off, a custom record needs a seed row, an older version needs its data moved. A Bundle Installation script runs at install, update and uninstall and can stop the process. It also fails quietly in a few ways: it reads a version parameter that is named differently from what the code expects, it calls a custom module that bundle scripts do not support, or it tries to start a scheduled script from a `before` entry point.

## When to use
- A bundle must check prerequisites before it installs, and refuse to install if they are missing.
- A bundle needs setup after install, or data changes between two versions.
- A bundle install or update fails with an Installation Error that came from the script.
- The team builds with SDF and asks what replaces the bundle script (see "SuiteApps built with SDF").

## Workflow
1. **Decide the packaging first.** Bundles built in SuiteBundler use the Bundle Installation script. SuiteApps developed and deployed with SDF use the SDF Installation script instead, see the last section. If the user has an SDF project, start there.
2. **List what each phase must do.**

   | Entry point | Runs | Params |
   |---|---|---|
   | `beforeInstall(params)` | before the first install in the target account | `params.version` |
   | `afterInstall(params)` | after the first install | `params.version` |
   | `beforeUpdate(params)` | before an existing bundle is updated | `params.fromVersion`, `params.toVersion` |
   | `afterUpdate(params)` | after the update | `params.fromVersion`, `params.toVersion` |
   | `beforeUninstall(params)` | before the bundle is uninstalled | `params.version` (the version being uninstalled) |

   All are `void`. A script file needs at least one entry point, and all the ones you use must be in the same file.
3. **Write checks in `before*`, setup in `after*`.** Use `beforeInstall` and `beforeUpdate` to confirm requirements (features on, a required setting present) and throw to stop. Use `afterInstall` and `afterUpdate` for seeding, configuration and calling a scheduled script. Start from `templates/bundle-installation.js`.
4. **Handle versions as strings.** `version` (install and uninstall), `fromVersion` and `toVersion` are strings that match the version on the Bundle Basics page of the Bundle Builder. Compare them as dotted numbers with the helper in the template. Never compare with `<` on the raw strings (`'1.10'` is below `'1.9'` as text).
5. **Keep it self-contained.** Custom modules are not supported in bundle installation scripts. Shared code goes in a library script file listed on the script record, which is included in the bundle automatically.
6. **Create the records.** Upload the `.js` file, create the Bundle Installation script record, create a deployment with Execute As Role = Administrator, and associate that one deployment with the bundle in the Bundle Builder, Step 1 Bundle Basics, Installation Script list. The deployment Status must be Released for the script to run in target accounts. Use Testing while you debug.
7. **Test on a clean sandbox.** Install, update from the previous version, install again after uninstall. Test the blocked path: turn the required feature off and confirm the install stops with your message. Do not test bundle installs on production accounts.
8. **Report.** Hand back the file, the deployment settings, the test matrix with results and anything not verified.

Ask the user before installing or updating a bundle in a production account. An install writes customization to that account.

## Rules
- Role: always Administrator. Audience and event types: none. Governance: 10,000 usage units per execution.
- The script runs in any target account where the bundle is installed, even if scripting features are not enabled there.
- If the script fails or throws, the install, update or uninstall stops. The system returns an Installation Error code followed by the message you wrote. Oracle's own sample throws a plain string. `error.create` also works for a server script, check which text the installer shows (verify in your account).
- Oracle does not document whether work already done by `afterInstall` or `afterUpdate` is rolled back when it fails. Make setup steps safe to run twice.
- Scheduled scripts can be called only from `afterInstall` and `afterUpdate`. Not from `beforeInstall`, `beforeUpdate` or `beforeUninstall`.
- One bundle installation script can be associated with several bundles, but each bundle takes one specific deployment.
- Parameter names: Oracle's per-entry-point pages use `version`, `fromVersion` and `toVersion`. One Oracle reference page prints them in lower case (`toversion`, `fromversion`) and SuiteScript 1.0 used `toversion`. The template reads both spellings so a mismatch does not stop the install.
- Oracle's type page lists "After uninstall" in its trigger table, but its entry point reference lists five entry points and none is `afterUninstall`. Do not rely on `afterUninstall`.
- A script that contains secrets can be hidden from target accounts with the File Cabinet record option. Do not put API keys in the file anyway.
- Do not call `record.submitFields` or loops over many records in `afterUpdate` without counting units: 10,000 is the whole run.
- No account ids, emails, URLs or internal ids in the code. Use script parameters on the deployment.

## SuiteApps built with SDF
For a SuiteApp developed and deployed with SuiteCloud Development Framework, use the SDF Installation script type (`@NScriptType SDFInstallationScript`). Oracle describes it as similar to the bundle script, for SuiteApps built with SDF rather than SuiteBundler. Differences that matter:
- Entry point `run(scriptContext)`, not five separate ones. It runs when the script is specified in the SDF deployment (`deploy.xml`).
- `scriptContext.fromVersion` is the SuiteApp version already installed, and is `null` for a new installation. `scriptContext.toVersion` is the version being installed. Branch on `fromVersion === null` for first install versus update.
- Governance is 10,000 units per execution.
- Oracle's pages used do not say the bundle script is deprecated or that SDF replaces it. Treat SDF as the route for new SuiteApps, and keep bundle scripts working for existing bundles.
- Details are on the SDF Installation script pages listed in `references/sources.md`.

## Output
1. The script file from the template, only the entry points needed.
2. The deployment settings: Execute As Role, status, parameters.
3. The prerequisite list that blocks an install, with the message shown.
4. The upgrade steps per version pair, written so they are safe to run twice.
5. The test matrix: clean install, update from each earlier version, blocked install, uninstall.
6. A line for anything not verified.

## Example
Request: "Our bundle needs the Time Off feature on and should seed one configuration record after install. On update from before 2.0 it must rename a field value."

Answer shape: `beforeInstall` and `beforeUpdate` call one `checkPrerequisites` that throws a clear message when `runtime.isFeatureInEffect` is false (Oracle's sample does exactly this for the feature id `TIMEOFFMANAGEMENT`). `afterInstall` creates the configuration record only if none exists. `afterUpdate` reads `params.fromVersion`, runs the rename when the dotted-number comparison says it is below 2.0, and logs the count. Self-contained file, no custom module, deployment Released with Execute As Administrator, tested on a clean sandbox for install, update from 1.9 and blocked install. Not verified: rollback behaviour when `afterUpdate` throws halfway.
