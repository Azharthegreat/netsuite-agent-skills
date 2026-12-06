# Common SuiteCommerce indexing problems

Sources are in `sources.md`. "Verify" means confirm in your account or release.

| Symptom | Likely cause (documented) | Check and fix |
|---|---|---|
| view-source shows `<div id="main" class="main">...</div>` and no title or meta tags | The generator was bypassed (human user agent, logged-in or recognized session, CDN cache hit) or did not run | Fresh private session, add `?seodebug=T`. The log states the reason. If `bypassSeoGeneratorForRecognizedOrLoggedIn=true`, test logged out in another browser |
| Debug log shows `TypeError` or other stack trace from `extensions/shopping_*.js` | JavaScript error during prerender | Fix the extension code, or exclude browser-only code with `Environment.isPageGenerator()` |
| Prerender times out or content is missing | Continuous polling or infinite requests (chat widgets, trackers, some payment scripts) | Exclude those scripts from the generator; use asynchronous AJAX, prefer GET |
| Syntax errors only in the generator | Code uses features newer than ECMAScript 2024 | Transpile or avoid them |
| Subrequest 404 or 500 in the log | A script, style or API call failed during render | Fix the missing file or endpoint |
| Change does not appear in the debug log | The generator caches responses per URL | Add `&preview=<new number>` on every request |
| Pages blank in Google only (older SCA) | Oracle troubleshooting topic: the stock `shopping.ssp` clears the `main` element on load, discarding prerendered content for crawlers that do not load every resource | Oracle publishes a patch (custom module override of `shopping.ssp`). It is an SSP change deployed with SCA customizations. Check whether your release already includes the fix before applying |
| Item URL is `/product/<internal id>` | URL Component empty on the item, or the field is not in the Search field set | Set the component on the item and add URL Component to the website Search field set |
| Error "reserved character string" on save | URL Component is `category` | Use another value |
| Old item URLs 404 after a component change | The previous value was not added as an alias | Add the old value on the URL Component Alias subtab, or create a redirect |
| Redirect never fires | Created on a secondary domain, not the Primary Web Site URL domain; or tested by in-app navigation | Create it on the primary domain; test by typing the full URL in the browser |
| Hash (`#`) URLs do not redirect | The browser does not send the fragment to the server (inference, Oracle does not address it) | Verify by testing; prefer descriptive URLs |
| Sitemap missing items | Display in Web Store off, Exclude from Sitemap on, item inactive, or malformed URL component | Check the three flags and the component text. Matrix children are not listed, only parents |
| Search engines do not find the sitemap | The `sitemap:` line was not added to robots.txt after the first generation | Add `sitemap: https://www.example.com/sitemap_www.example.com_Index.xml` using the real index file name from Sitemap Files |
| Sitemap generation Failed or Generated with errors | Status column links to the error report; the previous files stay in place | Open the report, fix, regenerate. Do not edit generated files |
| Sitemap odd with Catalog Segmentation, Gift Wrap or Add-on Items | Oracle says do not use the Sitemap Generator for sites with these customizations | Verify an alternative with the user |
| Thousands of near-duplicate facet URLs crawled | Facets in the URL path (default) | Switch to facets as URL parameters (Elbrus and later), or add robots.txt rules, then re-index |
| Canonical tag missing on a custom item or category page | Custom templates replaced the stock `<head>` additions | Add the canonical tag in the custom template; Oracle documents this for Site Builder templates, verify for your SuiteCommerce version |
| Wrong canonical for a category with several parents | Primary Parent not set | Set Primary Parent on the subcategory |
| Canonical shows a relative path (Vinson release) | Known Vinson behaviour | Oracle publishes a patch for absolute paths; check your release first |
| Meta description does not show | Meta Tag HTML holds plain text, not the tag | Enter the full `<meta name="description" content="...">` tag |
| JSON-LD missing | Markup Type is No Markup, theme older than the 2020.1 Base Theme, or a product list page | Enable JSON-LD on the Structured Data Markup subtab; markup is on product detail pages only |
| JSON-LD does not match the visible page | An extension changed the view data | Update the JSON-LD where the extension changes the view (Oracle names `modifyViewJsonLd` in the Extensibility API; verify in your release) |

## Order of evidence
1. `seodebug` log for the exact URL.
2. Search engine inspection tool for the same URL.
3. Account settings (fields above).
4. Search Console reports, which only the site owner can open.
