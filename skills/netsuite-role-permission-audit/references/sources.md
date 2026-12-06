# Sources (Oracle NetSuite Help Center unless noted)

- Access Levels for Permissions: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_N326341.html
- Customizing or Creating NetSuite Roles: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_N285937.html
- Standard roles permissions table: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_N295396.html
- Setting Department, Class, and Location Restrictions: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/bridgehead_4637695352.html
- Restricting Role Access to Subsidiaries (OneWorld): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/bridgehead_N286421.html
- Setting Employee Restrictions: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/bridgehead_4637690919.html
- Setting Roles and Permissions for SuiteScript: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/article_0403053450.html
- Executing Scripts Using a Specific Role: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/chapter_N2997500.html
- Defining Script Audience: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/chapter_N2999041.html
- Script Types That Support Execute as Role: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/article_1212112429.html
- Permissions for Searches: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_N664557.html
- Roles and Permission Considerations for APIs: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/article_0320025211.html
- REST Web Services Prerequisites and Setup: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1544787084.html
- Use Case for Retrieving Permissions Assigned to a Role (SuiteQL rolepermissions): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_0210123130.html
- Setting Two-Factor Authentication Requirements: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/bridgehead_1517945906.html
- Setting a Role as Single Sign-On Only Role: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/bridgehead_N288661.html
- Create a Custom Role with Fetch and Deploy Permissions (token permissions list): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/subsect_161005120428.html

## Community (lower confidence, marked in the text)
- Oracle community post that role-level department, class and location restrictions are ignored when the employee record has no value for them.
- Oracle community threads on custom roles that cannot see saved search results despite Publish Search and Perform Search.

## Not verified
- Numeric meaning of `permlevel` and `restriction` values in the rolepermissions table (the Oracle page shows values but no legend).
- The list of script types that support Execute as Role (taken from search result text, not read on the page).
- RESTlet permission requirements beyond record permissions and deployment audience.
- N/query permission enforcement for SuiteQL in scripts.
- The Web Services Only role page, the subsidiary restriction page, and the employee restrictions page were found by search but not read in full.
- Permission names in the standard roles table were not re-listed here; read them from the role record in the account.

- Two-factor authentication roles and API access (user credentials vs token-based auth): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1532968056.html
