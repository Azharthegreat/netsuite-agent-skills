# Developer tool roles and permissions

Source: Oracle Help Center, "Create a Custom Role with Fetch and Deploy Permissions" and "Deploy an Extension to NetSuite".

By default the Administrator and SCDeployer roles can fetch and deploy. A custom role needs the
permissions below, assigned to the employee, plus its entry in the Audience of the script deployments.
Oracle's table is flattened in the source, so confirm the subtab placement in your account.

## Permissions (Setup > Users/Roles > Manage Roles > New, Permissions subtab)
| Permission | Level |
|---|---|
| Documents and Files | Full |
| Custom Record Entries | Full |
| Website (External) Publisher | Full |
| Allow JS/HTML Uploads | Full |
| Custom Lists | Full |
| Set Up Web Site | Full |
| SuiteScript | View |
| SOAP Web Services, REST Web Services | Full |
| Access Token Management | Full |
| Log in using Access Tokens | Full |
| User Access Tokens | Full |

## Script deployments to edit
Customization > Scripting > Script Deployments, filter Type = RESTlet, API Version = All. On each
deployment's Audience tab add the role to Roles, then save. For SuiteCommerce Extension Manager and
SCA Aconcagua and later:
- `customdeploy_ext_mech_deployer_rest`
- `customdeploy_ns_sc_ext_mech_restlets`
- `customdeploy_ext_mech_web_service_rest`
- `customdeploy_ns_sca_deployer_<release>` where `<release>` matches the SCA version, for example `2020_1_0`

Older SCA and Site Builder extension releases use other `customdeploy_ns_sca_deployer_*` and
`customdeploy_ns_sbe_deployer_*` names; edit only those that match the implementation.

## Notes
- Token-based authentication is required for the tools. The role used to authorize the token needs these permissions.
- If a custom role fails, compare it line by line against SCDeployer (permissions and the same script deployments).
- Changing a role is a write to the account. Show the user the change and get a yes first.
