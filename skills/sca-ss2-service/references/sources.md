# Sources

Oracle NetSuite Help Center:
- Create a Baseline Extension (SuiteScript2 folder, getAbsoluteUrl with true): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1516375394.html
- Anatomy of an Extension (SS1 and SS2 file table, services as RESTful endpoints, backend models): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/article_161858972640.html
- Edit the Extension Manifest (suitescript2, ssp-libraries, assets.services): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1511302363.html
- Models in an Extension (SCModel, urlRoot): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_163913857874.html
- Services and Backend Models (SuiteScript 1 ServiceController architecture, Backend/SC for migrated SS2 modules): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_4484203090.html
- Create a Service to Handle HTTP Requests (SuiteScript 1.0 samples only): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_4623689789.html
- Create a Backend Model (SuiteScript 1.0 samples only): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_4623697867.html
- Commerce Migration to SuiteScript 2.0 (do not import migrated modules from extensions): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/chapter_158575758571.html
- Sample SSP Application Code (SuiteScript 2.0) (.ss files, no @NScriptType): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1529598972.html
- Gulp Command Reference for Theme and Extension Developer Tools: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1510956587.html
- Use SuiteScript With Your Extension (SuiteScript 2.1 not supported for Commerce website development; 2.x, 2.0 and 1.0 are): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_163338080586.html
- Script Execution Time Limits (SSP application 300 seconds): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_161591009480.html

Oracle SuiteCommerce developer portal (Oracle's own tutorial):
- Develop Your First Extension (service file, backend model, login check, manifest, FAQ entries): https://developers.suitecommerce.com/develop-your-first-extension.html

## Not verified
- The service and model code in `templates/` follows Oracle's tutorial description (header annotations,
  `service(context)`, `context.request.method`, `context.response.write`, `JSON.stringify`, `N/runtime`,
  `N/record`, `N/search`). The tutorial code was summarised, not copied. Compare against the tutorial and your
  tools' generated files before shipping.
- Role id 17 as the Shopper role: taken from the tutorial text; confirm in your account.
- `request.body` and `request.parameters` property names on the SSP request object.
- Where `N/log` output for a Commerce `.ss` service appears, and usage unit limits in SSP applications.
- Whether `gulp extension:deploy --source services` deploys `suitescript2` files. The command reference lists
  `services` as a source type without defining it.
- Whether `ServiceController` can be used for SS2 in extensions. The pages read describe it only for SuiteScript 1.0.
- SuiteAnswers topic "Link Your Commerce Applications to a Domain" (deploying the SS2 SSP application) is cited
  by Oracle's tutorial; it was not opened.
