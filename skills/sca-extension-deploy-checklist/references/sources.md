# Sources (Oracle NetSuite Help Center unless noted)

- Deploy an Extension to NetSuite: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1510870586.html
- Fetch Active Theme and Extension Files: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1510944391.html
- Gulp Command Reference for Theme and Extension Developer Tools: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1510956587.html
- What is the Development Life Cycle (version overwrite behaviour): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_160979747993.html
- Extension Manager Overview (statuses, one domain per activation): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1548960962.html
- Activating Themes and Extensions: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1549034518.html
- Activating a Theme: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/subsect_1549039282.html
- Activating Extensions: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/subsect_1549039302.html
- Cache Invalidation Request: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1495124477.html
- Create a Custom Role with Fetch and Deploy Permissions: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/subsect_161005120428.html
- Set Up Extension Developer Tools (one root directory per account, sandbox note): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1518824336.html
- General Best Practices (target_version hides incompatible extensions): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_164633548113.html

## Not verified
- Oracle pages read do not describe extension ordering or what deactivating an extension does beyond
  clearing its Active box. The advice not to deactivate shared extensions is a precaution.
- The "activate only the SC Base Theme" isolation tip comes from Oracle community troubleshooting posts, not the Help Center.
- A documented rollback procedure was not found. The rollback note in the template (redeploy a
  previous tagged version under a new version number, then activate it) is a practice, not an Oracle statement. Verify in a sandbox.
- Whether `gulp extension:fetch` can be limited to one extension in every tools release: the prompt
  "Extensions to Fetch" is documented; the command-line argument form shown by Oracle is inconsistent.
