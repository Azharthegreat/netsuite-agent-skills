# Sources

## Oracle NetSuite Help Center
- Extensibility API Components (UserProfile component): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_163215257564.html
- Instantiating API Components: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1516662383.html
- Cache Invalidation Request (whole domain vs paths, CDN only): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1495124477.html
- Activating Extensions (cache invalidation after a domain's first activation): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/subsect_1549039302.html
- Test an Extension on a Local Server (local URLs, login flow): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1510870075.html
- Assign Customers to Websites (login limited to the assigned site): https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1510949098.html

## Playwright
- Authentication (storageState, gitignore warning): https://playwright.dev/docs/auth
- Page events and screenshot API: https://playwright.dev/docs/api/class-page

## Community (not Oracle documentation)
- Oracle community thread "How to determine whether SuiteCommerce user is logged in" and posts about
  `SC.ENVIRONMENT.siteSettings.is_logged_in` returning false in a recent release (unresolved there).

## Not verified
- The default logged-in and login selectors in the template are best effort for common themes and must be
  confirmed per theme. UserProfile field names were not read from the API reference.
- Query-string cache busting for NetSuite or CDN caches: no Oracle statement found.
- Playwright event names `console`, `pageerror`, `requestfailed`, `response` and `page.screenshot({ path, fullPage })`
  are standard Playwright API; only the Page class index was read for this repo, not each signature.
