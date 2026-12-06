# Sources (Oracle NetSuite Help Center)

- Gulp Command Reference for Theme and Extension Developer Tools: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1510956587.html
- What is the Development Life Cycle: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_160979747993.html
- Fetch Active Theme Files: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/article_5110052337.html
- Build a New Theme (tutorial): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_161851435872.html
- Theme Development Files and Folders: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1497018780.html
- Test a Theme on a Local Server: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1497015355.html
- Deploy a Theme to NetSuite: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1498073418.html
- Edit the Theme Manifest: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/article_112420166.html
- Override Active Extension Files: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1498666438.html
- General Best Practices for Themes: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1503696962.html
- Sass Best Practices for Themes: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1500579362.html
- Expose Sass Variables for Customization: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1517492643.html
- Create Skins: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1517493421.html
- Activating Themes and Extensions (Extension Manager): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1549034518.html
- Activating a Theme: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/subsect_1549039282.html

## Not verified
- The exact JSON layout of a skin file. The tutorial shows only the added `"$variable": "value"` line. Copy the
  structure of the fetched `Skins/skin1.json`.
- Whether the theme and extension tools are one download or two in the user's release, and the Node.js version.
- What an extension override does after the overridden extension is updated. The override page does not say.
- Which SMT editor name (Theme Skin Manager or Theme Customizer) applies to a given release. Search results
  from the Help Center say Theme Customizer for Aconcagua and earlier, Theme Skin Manager for 2019.2 and later.
- The "one theme per domain" statement comes from the Help Center's Activating a Theme topic as returned by search;
  the Extension Manager page read directly does not repeat it. Confirm in Extension Manager.
- Cache invalidation after theme activation: Oracle requires it after a domain's first activation; for later
  activations it is the usual cure for stale content, not a documented requirement.
