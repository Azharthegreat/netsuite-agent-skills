---
name: sdf-deploy-preflight
description: Check a SuiteCloud (SDF) project before suitecloud project:deploy so the deploy does not overwrite more than intended, miss a script file, or fail late. Use when someone says "deploy to sandbox", "project:deploy", "SDF deploy", "deploy.xml", "manifest.xml dependencies", "scriptfile not found", "deployed the whole FileCabinet", "validate vs deploy", or "compare with the account before deploying".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# SDF deploy preflight

An SDF deploy replaces objects in the target account with the ones in your project, every time,
whatever was changed in the account since. The usual damage is not a syntax error. It is a
`deploy.xml` path that is wider than anyone meant, a script object whose file is not in the
project, a path with the wrong letter case, or a project that was never compared with what is
live. This skill runs the cheap local checks first, then the account checks, and stops for the
user's yes before anything is deployed.

## When to use
- Before any `suitecloud project:deploy`, especially the first one to a new account.
- After editing `deploy.xml` or `manifest.xml`.
- When a deploy failed with a missing file, missing dependency or order error.
- When the user asks "what will this deploy actually change".

## Workflow
Deploying changes the target account. Never run `project:deploy` (or any command that uploads)
without the user's explicit yes for that account and that project. Sandbox first. Reading from an
account (`object:import`, `file:import`, `object:list`, `file:list`) does not change it but does
overwrite local files, so it goes into a scratch project, never the working one.

1. **Identify the project and target.** Project folder, project type (account customization or
   SuiteApp, in `manifest.xml` as `projecttype`), CLI auth ID, target account and account type.
   Write the target down in your answer. A deploy to the wrong auth ID is the most expensive typo.
2. **Run the local preflight:** `python scripts/sdf_preflight.py <project folder>`.
   Fix every ERROR. Read every WARN and decide. See the check list below.
3. **Look at what will really ship.** `suitecloud project:package` writes a ZIP into `build/`
   that follows `deploy.xml`. List it (`unzip -l`) and count files. The compressed project limit
   is 50 MB.
4. **Run validation against the account.** `suitecloud project:validate` (check
   `suitecloud project:validate -h` for the options of your CLI version). Add
   `--accountspecificvalues WARNING` or `ERROR` to see account-specific values (internal IDs,
   employee names) that will not exist elsewhere. Validation reads the account and reports; it
   does not deploy. Details in `references/validate-vs-deploy.md`.
5. **Compare with the target account** before overwriting it. Import the live versions of the
   objects you are about to replace into a scratch project and diff. Steps in
   `references/diff-against-target.md`. Anything in the account that differs from your base
   version is someone's unshipped change. Tell the user before it is overwritten.
6. **Present the result and stop.** Give the user: target account, count of files and objects,
   the diff summary, validation result, and what was not checked. Ask: "Deploy to <account>?"
   Wait for yes.
7. **After the yes, deploy once.** `suitecloud project:deploy`. Read the output and the deploy
   log. If it fails, diagnose from the message; do not re-run in a loop (see
   `netsuite-change-ship-discipline`).
8. **Verify in the account.** Open the deployed script records, check the deployments are in
   the intended status, and run the test cases for the change.

## What the preflight script checks
| Code | Level | Meaning |
|---|---|---|
| `PATH_NO_TILDE` | ERROR | A `deploy.xml` path does not start with `~` (the project root) |
| `PATH_MISSING` | ERROR | The path or the folder before `/*` is not in the project |
| `PATH_CASE` | ERROR | The path exists only with different letter case; SDF paths are case sensitive |
| `BROAD_PATH` | ERROR/WARN | `~/*` or `~/FileCabinet/*`, or a path matching more files than `--max-files` (default 200) |
| `SCRIPTFILE_MISSING` | ERROR | A script object points at a file that is not in the project and not declared as a manifest dependency |
| `SCRIPTFILE_CASE` | ERROR | The script file exists only with different case |
| `SCRIPTFILE_NOT_DEPLOYED` | WARN | The script file is in the project but no `<files>` path covers it |
| `OBJECT_NOT_DEPLOYED` | WARN | An object XML is in the project but no `<objects>` path covers it |
| `DUP_SCRIPTID` | ERROR | Two object files define the same script ID |
| `DEP_FILE_PATH` | ERROR | A manifest file dependency does not start with `/` |
| `FEATURE_SERVERSIDESCRIPTING` | WARN | Script objects exist but the feature is not in the manifest; run `project:adddependencies` |
| `FILE_ROOT` | WARN | A FileCabinet folder outside those Oracle lists for account customization projects |
| `SCRIPTFILE_DEPENDENCY` | INFO | File is declared as a manifest dependency, so it must exist in the target account |
| `SIZE` | WARN | Files listed in `deploy.xml` exceed 50 MB raw |

Exit code 1 on any ERROR (`--strict`: also on WARN). `--json` for machine reading. It never
contacts NetSuite, and a clean run does not mean `project:validate` will pass.

## Rules
- `deploy.xml` paths start with `~`, are case sensitive, and `*` means everything in that folder
  (the script treats it as recursive). Components are processed in listed order; use separate
  `<files>` and `<objects>` blocks to control order.
- Only what `deploy.xml` lists is deployed. Files referenced by installation scripts,
  installation preferences and translation collections are deployed even when unlisted.
- A deploy always replaces the matching objects in an account customization project target, no
  matter what was changed there. That is why step 5 exists.
- Features and objects that your objects need belong in `manifest.xml` `<dependencies>`.
  `<feature required="true">` means the feature must be enabled in the target;
  `required="false"` means missing features give warnings or errors during validation.
  `project:adddependencies` fills in what is missing. Review its output, do not accept it blind.
- Manifest file dependencies are File Cabinet paths starting with `/`. They are checked against
  the account, not the project.
- Account customization projects must keep files under the folders Oracle lists
  (`FileCabinet/SuiteScripts/`, the Templates folders, `Web Site Hosting Files/.../SSP Applications/<app id>/`).
  SuiteApps use `FileCabinet/SuiteApps/<app id>/`.
- Account-specific values stop a deploy by default (treated as errors for account customization
  projects). `--accountspecificvalues WARNING` lets it proceed; Oracle recommends removing them.
- Do not put secrets or account IDs in project files. The CLI stores auth separately.
- The SuiteCloud CLI for Java reached end of support; use the Node.js CLI or the VS Code
  extension. Some older option names (`-server`, `--validate`) differ between versions; trust
  `-h` on the installed CLI.

## Output
- Target account and auth ID, stated explicitly.
- Preflight result (counts by level) with each finding and its fix.
- Package file list or count, validation result, diff summary against the target.
- A "not checked" line (for example: scripts' runtime behaviour, data, other users' pending work).
- The question "Deploy to <account>?" and nothing deployed until the answer.

## Example
Request: "Deploy the order sync scripts to the sandbox."

Answer shape: project is an account customization project, target is `TSTDRV1234567_SB1` via auth
ID `example-sb`. Preflight found `BROAD_PATH` (`~/FileCabinet/*` was added by a template) and one
`SCRIPTFILE_MISSING`. Proposed fix: narrow to `~/FileCabinet/SuiteScripts/example/*`, add the
missing file. After the fix: 14 files, 3 objects, validation clean, diff shows the sandbox copy of
`customscript_example_mr` differs from the project (someone edited it in the account). Ask: keep
the account version, merge, or overwrite? Then: "Deploy to the sandbox? Waiting for your yes."
