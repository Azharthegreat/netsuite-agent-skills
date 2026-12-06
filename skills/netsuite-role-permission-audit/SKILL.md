---
name: netsuite-role-permission-audit
description: Audit a NetSuite custom role for least privilege, and answer "why can't user X do Y" by checking permission levels, restrictions, script deployment audience and Execute As Role, saved search and web services access, and two-factor or SSO rules. Includes scripts/role_diff.py to compare two exported role permission CSVs. Use when a user says "audit this role", "insufficient permission", "user cannot see or edit", "compare two roles", "too many permissions", or "what changed in this role".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite role permission audit

The pain: role problems are reported as one vague symptom (a blank list, "Insufficient permission", a
script that works for the admin only), while the cause can sit in six places: the permission level,
a restriction, the role actually used at login, a script deployment, a saved search audience or an
integration role. This skill checks them in a fixed order and gives you a diff tool for "what changed between these two roles".

## When to use
- Reviewing a custom role before go-live or after a complaint that it is too broad.
- A user, script, RESTlet or integration gets a permission error or empty results.
- Comparing a role before and after a change, or a custom role against the standard role it was copied from.
- Not for designing a whole security model, and not for changing roles in production without the user's yes.

## Workflow
Reading roles, running SuiteQL and exporting CSV are read only. Editing a role, a deployment or an
employee's roles is a write: show the exact change, test in a sandbox, then ask before production.

### A. Least-privilege audit
1. Get the role. Setup > Users/Roles > Manage Roles, open the role, read the Permissions subtab
   (Transactions, Reports, Lists, Setup, Custom Record). To work offline export it: run the Oracle
   SuiteQL pattern in `references/permission-model.md` and save the result as CSV.
2. List every permission at Full and every Setup permission. Full adds delete on top of create and edit.
   Ask the user why each is needed. Setup permissions and anything that touches roles, users, scripts,
   or access tokens deserve a written reason.
3. Check each permission level against the task. Levels are View, Create, Edit, Full (None removes
   access). They are cumulative for most permissions, but not for all, and some permissions only
   need View. Look for Edit or Full where View would do.
4. Check restrictions: subsidiary (OneWorld), employee, department, class, location, and the Restrict
   column on custom record permissions. A broad level with no restriction is the common over-grant.
5. Check scripts that run as this role: deployments whose Execute As Role is this role, and the
   Audience. A role with SuiteScript Edit or Full can change deployments.
6. Check integration paths: does the role hold REST Web Services, SOAP Web Services, Log in using
   Access Tokens, SuiteAnalytics Workbook or SuiteAnalytics Connect permissions it does not use?
7. Check sign-in: Two-Factor Authentication Required, Single Sign-On Only, Web Services Only, device or IP restrictions.
8. Report findings by risk, each with the permission, current level, suggested level and what would break.

### B. "Why can't user X do Y"
1. Get the exact error text, the record or page, the action, and which role the user was logged in
   with. A user with several roles has different access per role; also ask for the account and
   whether it is production or sandbox.
2. Identify the permission for that record or page in `references/permission-model.md` and the
   level the action needs: view, create, edit, delete. Compare to the role's level.
3. Check a restriction hides the record: subsidiary, employee, department, class, location, the
   custom record Restrict value. Restriction changes need a fresh login to apply.
4. Check the form: the role's preferred or restricted custom form may lack the field or sublist, or the field's role access is None.
5. Check dependent permissions: transactions often need list permissions for the entities and items on them.
6. If a script is involved: is it Released or Testing, does the Audience include the user's role, which role does
   Execute As Role use, and does that role have the permissions the script needs? A deployment with an empty Audience runs only for the script owner.
7. If it is a saved search or report: audience (public or listed), Perform Search and Publish Search levels, and access to the underlying record type.
8. If it is an integration: the role on the token, REST or SOAP Web Services permission, and the RESTlet deployment audience.
9. Name the single most likely cause and the smallest change. Do not grant Full or the Administrator role as a test.

### C. Compare two roles with the script
```
python scripts/role_diff.py OLD.csv NEW.csv [--fail-on-diff] [--format json] [--list-level Full]
```
Input is one CSV per role, header row required, one row per permission. Default columns (matched
case-insensitively): `permission` and `level`. Levels default to `None,View,Create,Edit,Full`.
Everything is configurable:
- `--key-column`, `--level-column`, `--name-column`, `--restriction-column`, `--delimiter`
- `--levels "Low,Mid,High"` sets level order from lowest to highest access
- `--level-map "0=None,4=Full"` translates numeric exports
- `--preset suiteql` uses the rolepermissions columns `permkey`, `permlevel`, `restriction`, `name` and
  maps 0 to 4 to None to Full (the numeric mapping is unverified; confirm it in your account)
It reports added, removed and changed permissions, labels each change increase, decrease or
restriction, and `--list-level Full` lists what the new role holds at Full. Exit code is 0, or 1 with
`--fail-on-diff` when differences exist, or 2 on bad input. Tests: `python -m unittest discover -s tests`.

## Rules
- Standard roles cannot be edited. Customize makes a copy. Changes to a standard role are not pushed
  into your custom copies, and new features do not add their permissions to existing custom roles.
- Subsidiary restrictions also narrow locations and departments tied to those subsidiaries.
- With Advanced Employee Permissions on, role-level employee restrictions apply only to some employee permissions (see the permission model).
- Execute As Role changes whose permissions apply. Administrator in that field gives full privileges whoever triggers the script. Prefer a custom role with only the needed permissions.
- A chained script runs with the role of the script that called it, not the role on its own deployment.
- Roles that require 2FA (including Administrator) cannot authenticate to the API with user credentials (email and password). Integrations on such roles use token-based authentication or OAuth 2.0.
- A SAML SSO role ignores the 2FA requirement. A Single Sign-On Only role cannot use the UI or web services without SSO.
- Never suggest sharing a login. Use roles per integration, with tokens tied to that role.
- Do not paste real role exports, employee names or account ids into public places.

## Output
- Findings table: permission, level now, level needed, evidence, risk, suggested change.
- For "why can't X": the likely cause, the evidence checked, what was ruled out, and the smallest fix.
- The role_diff report when two roles were compared.
- A "Not verified" list.

## Example
Request: "Our clerk role can open invoices but cannot edit them, and a nightly script updating invoices fails only on one deployment."
Answer shape: Part B. Role has Invoice at View, needs Edit (edit levels are cumulative, so Edit also gives create). The script deployment
shows Execute As Role set to that clerk role, so it fails the same way. Proposed fix: a dedicated
custom role with Invoice Edit for the script, not Edit on the clerk role. No change made until the user approves. Not verified: other
deployments of the same script.
