# Sources

This skill is a process. The NetSuite facts it relies on come from Oracle's Help Center
(docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- Viewing a List of Script Execution Logs (Customization > Scripting > Script Execution Logs, 30 days, may be purged): `section_4375937190.html`
- Using the Script Execution Log Subtab (log level on the deployment, debugger output not shown): `section_4375896105.html`
- Setting Script Execution Log Levels: `chapter_N2997347.html`
- Giving Customers Access, Set a Customer's Password Manually (Give Access, manual password,
  notification email box, one role per customer): `section_N322750.html`, `procedure_1531263196.html`
- Customer Users and Customizing the Customer Center Role: `section_N322570.html`, `section_N291685.html`
- Data That is Not Copied from Production to Sandbox (Customer Center roles, domains): `section_1516026974.html`
- SuiteScript 2.x RESTlet Error Handling (caught errors return 200): `section_4634920277.html`
- SuiteCloud Project Deployment Preparation (deploys replace objects): `section_4737888643.html`

Not from Oracle: the workflow itself (tests first, one change set, one deploy, evidence, approval)
and the status vocabulary. They are practice, not product behaviour.

Not verified: exact menu wording for the execution log pages and customer access in every
account configuration. Check the names in your account.
