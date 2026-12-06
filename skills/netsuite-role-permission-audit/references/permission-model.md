# Permission model notes

Markers: [Oracle] stated on an Oracle Help Center page, [community] Oracle community post,
[not verified] could not be confirmed from Oracle pages read for this skill.

## Levels [Oracle]
| Level | Meaning |
|---|---|
| None | No access. On a custom record permission this also makes the Restrict column invalid |
| View | View existing records only. Any user with at least View on a record type can print records of that type |
| Create | Create new and view existing; cannot edit or delete |
| Edit | Create, view and edit; cannot delete |
| Full | Create, view, edit and delete |

Some permissions only need View and higher levels add nothing, and a few do not follow the cumulative model.
A permission's levels depend on the permission itself: for example Perform Search offers View and Full only,
and Persist Search and Export Lists offer Create only.

## Permission groups [Oracle]
Role permissions are grouped as Transactions, Reports, Lists and Setup, plus a Custom Record subtab for custom
record types (with a Restrict column). Permission names and levels are listed in the "Permissions Documentation"
and "Standard Roles Permissions Table" help topics. Open the role record in your account for the exact names.

## Restrictions [Oracle unless noted]
- Subsidiary restrictions (OneWorld): set on the role under Subsidiary Restrictions; default is the user's subsidiary.
  A user must log out and in to see a change. Subsidiary restrictions also apply to locations and departments tied to those subsidiaries.
- Employee restrictions: limit transaction, customer and employee records by the employee, sales rep and supervisor fields.
  Class, department, location and subsidiary restrictions are not applied to expense and time transactions.
- Department, class, location restrictions: Restrictions subtab on the role. Per segment choose
  "none - default to own", "own, subordinate, and unassigned" or "own and subordinates only". Allow Viewing lets users
  see but not edit what is outside their restriction. Apply To Items extends restrictions to item records. They need the matching feature enabled.
- Restrictions can also be applied to custom records (class, department, location, subsidiary), and custom record permissions have the Restrict column.
- With Advanced Employee Permissions enabled, role-page restrictions apply only to Employee Record Full, Employee System Access and
  Employee Administration; Employee Self, Public, Confidential and Compensation permissions ignore them.
- [community, not verified] A report says role-level department, class or location restrictions are ignored when the
  employee record has no value for that field. Check the employee record when a restriction seems to do nothing.

## Role record settings [Oracle: Customizing or Creating NetSuite Roles]
Core administration permissions, accounting book restrictions, subsidiary restrictions, employee restrictions, department/class/location
restrictions, Issue Role, Web Services Only Role, Single Sign-On Only Role, restriction by Device ID and by IP address, Two-Factor
Authentication requirements, forms (default and restricted), search defaults, role-based preferences, dashboard.
Location restrictions are not available to NetSuite Small Business users. Retail Clerk roles cannot be customized.

## Scripts
- Script permissions [Oracle]: SuiteScript View sees scripts and deployments; Create adds creating and the library file access;
  Edit edits; Full also covers Save and Execute for on-demand scheduled or map/reduce scripts and debugging SuiteScript 2.1;
  SuiteScript Scheduling Full is needed to submit an on-demand scheduled or map/reduce script through the API (`task` module).
  A customized role with SuiteScript permission also needs permission to customize entry and transaction forms.
- Execute As Role [Oracle]: a deployment field. It lists standard and custom roles plus Current User. The chosen role's permissions apply
  even when an Administrator triggers the script. Administrator gives full privileges and should be a last resort. A script triggered by
  another script runs with the first script's role. Which script types support the field: see the Oracle topic
  "Script Types That Support Execute as Role" (search results indicated Suitelet, User Event, Portlet, Mass Update and Workflow Action; verify).
- Audience [Oracle]: a deployment runs only for the listed roles (and departments, and so on). With nothing specified it runs only for the
  script owner even when Released. Role and department together require both. Testing status runs only for the script owner; Released runs for all audience members.
- Editing deployments needs SuiteScript Edit or higher [Oracle].

## Searches [Oracle: Permissions for Searches]
- Perform Search: View runs searches on accessible record types; Full also creates and saves searches.
- Publish Search: Create or higher shares saved searches, alerts and scheduled emails.
- Export Lists (Create) adds Export and Email buttons and needs at least Perform Search View.
- Find Transaction: View runs transaction searches; Create or higher saves them.
- A saved search made by another user opens only if public, or the user is in the audience by name, role, department, subsidiary or group.
- Role access to the underlying record type decides what results appear. Employee searches need Perform Search, Employees and Employee Search.

## Web services and integrations
- REST Web Services [Oracle]: assign REST Web Services, Log in using Access Tokens and SuiteAnalytics Workbook. SuiteQL over REST posts to
  `query/v1/suiteql` with the header `Prefer: transient`. Using the Administrator role for REST integrations is discouraged.
- SOAP [Oracle]: needs SOAP Web Services at Full plus the record permissions of each operation; a role's preferred custom form can hide fields the call sets, giving permission errors.
- SuiteAnalytics Connect [Oracle]: needs SuiteAnalytics Connect Full or Connect - Read All; Read All exposes sensitive data such as employee and customer records.
- SuiteScript [Oracle]: the role needs the SuiteScript permission, and record permissions such as Find Transaction for get operations, and subsidiary restrictions for employees.
- Token roles [Oracle]: the developer-tool custom role lists Access Token Management, Log in using Access Tokens and User Access Tokens at Full.
- RESTlet execution role and the permissions a RESTlet needs beyond the record permissions it touches: [not verified]. The deployment Audience must include the calling role.
- N/query SuiteQL from a script and which permissions it enforces: [not verified].
- Web Services Only Role exists as a role setting; its page was not read: [not verified].

## Sign-in rules [Oracle]
- Two-Factor Authentication Required is a role setting; designate roles under Setup > Users/Roles > Two-Factor Authentication Roles.
- Roles that require 2FA (including Administrator) cannot use user credentials (email and password) for API authentication; use token-based authentication or OAuth 2.0 for integrations. SuiteAnalytics Connect with 2FA roles: [not verified].
- Single Sign-On Only (OIDC) blocks UI and web services access without SSO; SAML SSO roles are single sign-on only by default and
  ignore the 2FA requirement. NetSuite for Outlook does not work with an SSO Only role.

## Exporting a role's permissions for role_diff.py [Oracle for the query, level meaning not verified]
Oracle's example (REST Web Services, SuiteQL, needs the permissions above):
```
POST <rest-services-url>/query/v1/suiteql      (header: Prefer: transient)
{ "q": "SELECT * FROM rolepermissions WHERE role = 123" }
```
Returned fields: `name`, `permkey`, `permlevel`, `restriction`, `role`. Save the items as CSV with those headers and run
`python scripts/role_diff.py OLD.csv NEW.csv --preset suiteql`. Oracle's page shows `permlevel` as a number but does not define the
numbers; the preset assumes 0 None, 1 View, 2 Create, 3 Edit, 4 Full. Confirm that against a role whose levels you know.
A hand-made CSV with `permission,level` columns also works. Paging uses `limit` and `offset`; combine pages before saving.
