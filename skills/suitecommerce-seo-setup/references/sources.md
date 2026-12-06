# Sources (Oracle NetSuite Help Center)

- Search Engine Optimization (SEO) chapter: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/chapter_4053877422.html
- SEO Page Generator: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_4053806622.html
- SEO Page Generator Best Practices: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_4768841930.html
- SEO Page Generator Debug Log: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1548174148.html
- Pages Not Indexed Using Google's Mobile-First Indexing: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1551124044.html
- SuiteCommerce Rehydration: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/article_8133856829.html
- Customizing Item URLs for SEO: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_N2695545.html
- URL Components on Items: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_4129902430.html
- SEO and Page Titles: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/chapter_4280885364.html
- SEO and Meta Descriptions: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/chapter_4285087960.html
- Define Commerce Categories Basic Settings: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_4655026448.html
- Using Canonical URLs in NetSuite Websites: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_N2636921.html
- Canonical Tags Populated With Relative Paths: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1492811513.html
- SEO and Redirects: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_N2637891.html
- Setting Up a URL Redirect: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_N2638072.html
- NetSuite Domain-Level Redirects: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_164383264296.html
- URL Routing in Commerce Websites: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_164382254587.html
- Sitemap Generator: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_3746951084.html
- SEO and Robots.txt: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/chapter_4286780920.html
- Robots.txt with Categories and Facets: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_4290198220.html
- Facets as Parameters: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1485881926.html
- Structured Data Markup: https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_158032882820.html
- Google Search Console URL Inspection (neutral public source, Google): https://support.google.com/webmasters/answer/9012289

## Not verified
- Current name and rollout of SEO Page Generator V2. The debug log page says V2 rolls out automatically from
  Q1 2026 and can be previewed with `seodebug=V2`. Confirm which engine the site uses in your account.
- Exact item menu path. Oracle pages give both "Lists > Websites > Items" and "Lists > Accounting > Items"; both
  lead to the item record's Web Store subtab. Use whichever your role shows.
- Whether the Meta Tag HTML and Page Title fields on items behave the same on every release, and what happens
  when Page Title is blank (the Oracle page does not say).
- Category and tab page title rules beyond the Commerce Category record fields.
- Wildcard behaviour with hash (`#`) URLs. Oracle does not address it.
- The redirect type on the Redirect record page; the SEO and Redirects page states 301.
- `modifyViewJsonLd`: named in Help Center search results for structured data; its signature was not shown on
  the page read. Look it up in the Extensibility API reference for your release.
- Canonical tags for SuiteCommerce custom templates: the canonical page's template instructions describe Site
  Builder templates.
