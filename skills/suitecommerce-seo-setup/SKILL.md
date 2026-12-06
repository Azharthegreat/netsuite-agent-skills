---
name: suitecommerce-seo-setup
description: Set up and troubleshoot SEO on a SuiteCommerce or SuiteCommerce Advanced store: SEO Page Generator (server-side rendering for crawlers) and the seodebug=T check, item URL components and aliases, page title and meta description fields on items and categories, canonical tags, URL redirects, Sitemap Generator, robots.txt, facets as URL parameters, and JSON-LD structured data. Use when a user says "my SuiteCommerce pages are not indexed", "Google shows an empty page", "set up the sitemap", "robots.txt for facets", "item URL has the internal id", "title or meta description not showing", "redirect old URLs", or "add structured data".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# SuiteCommerce SEO setup

The pain: a SuiteCommerce store is a single-page application, so what a visitor sees is not what a crawler gets
unless the SEO Page Generator renders it. Meanwhile the fields that matter (URL component, page title, meta
description, preferred category) sit on different records, and facets can multiply crawlable URLs. This skill
checks the crawler's view first, then the setup in the order that fixes the most with the least risk.

## When to use
- New store launch, domain move or replatform SEO checklist.
- Pages missing from Google, blank or "three dots" content in view-source, wrong or missing title and description.
- Item URLs showing `/product/<internal id>`, duplicate content, facet URL explosion.
- Not for browser regression checks (use `suitecommerce-storefront-verify`) and not for extension code.

## Workflow
Read-only checks first. Anything that saves to NetSuite (field edits, sitemap generation, redirects, mass
updates, cache invalidation) stops and asks the user, on a sandbox or development domain first.

1. Pin the target: product (SuiteCommerce or SuiteCommerce Advanced), release, domain, theme. Placeholders in
   this skill use `www.example.com`.
2. See what the crawler sees. Use a fresh session (private window). The generator does not run for logged-in
   or recognized visitors. Open `view-source:https://www.example.com/<item-url>?seodebug=T` (use `&` if the URL
   already has parameters). Read the `<!-- Debug output:` comment at the bottom. Add `&preview=<new number>` each
   time, because responses are cached. On sites that have not moved to SEO Page Generator V2, preview it with
   `seodebug=V2`. Check that the title, meta description, canonical, H1 and JSON-LD are present in the HTML.
3. Interpret the log (see `references/indexing-problems.md`): console errors, subrequest 404 or 500 codes, a
   `bypassSeoGeneratorForRecognizedOrLoggedIn=true` line, or `<div id="main" class="main">` with no content.
4. Cross-check with a search engine tool (Google URL Inspection shows the HTML Google fetched) before blaming
   NetSuite. Index state is not changed by anything here.
5. Audit the setup in this order, fixing the highest-impact gap first:
   a. Item URLs: URL Component set, and the field added to the Search field set.
   b. Titles and descriptions: item Page Title and Meta Tag HTML; category Page Title and Meta Description.
   c. Canonical: preferred category on items, primary parent on categories, canonical tag in any custom template.
   d. Facets: parameters or path, and robots.txt for the path case.
   e. Redirects for any URL that changed.
   f. Sitemap: generate, add the index file to robots.txt, schedule.
   g. Structured data: JSON-LD markup type enabled.
6. For each change, state the exact record, field and menu path, the current value, the new value, and the
   expected result in the debug log. Apply only after the user says yes.
7. After changes, clear the cache (a facet change can take 30 to 60 minutes to show because of caching, per
   Oracle), re-run step 2 for a product, a category and a facet page, and report PASS or FAIL per page type.
8. Hand off with anything that cannot be confirmed from the account (for example a Search Console report).

## Where each setting lives
| Item | Location (verify the path in your release) |
|---|---|
| Item URL Component | Lists > Accounting > Items > Edit > Web Store subtab > Search Engine and Feeds > URL Component |
| URL Component in the Search field set | Commerce > Websites > Website List > Edit > Field Sets subtab > Search |
| URL Component Alias | Same item, URL Component Alias subtab (feature must be enabled) |
| Item Page Title | Item > Web Store subtab > Page Title (300 character limit) |
| Item meta description | Item > Web Store subtab > Meta Tag HTML (full `<meta>` tag, see template) |
| Preferred category (canonical) | Item > Web Store (store) subtab, Preferred Category column |
| Category title, description, URL | Commerce > Content Management > Catalog & Categories > Commerce Categories: Page Title, Meta Description, Meta Keywords, URL Fragment, Primary Parent, Sitemap Priority |
| Redirects | Commerce > Hosting > Redirects > New |
| Sitemap Generator | Commerce > Marketing > SEO > Sitemap Generator |
| robots.txt | Documents > Files > File Cabinet > Web Site Hosting Files > Live Hosting Files |
| Structured data | Commerce > Websites > Configuration > Shopping Catalog tab > Structured Data Markup subtab |
| Facet URL form | SuiteCommerce Configuration, Facets subtab (Search Settings) |

## Rules
- Item URL: the component is used when set. If blank, the internal id is used (`/product/<id>` style). Oracle
  calls descriptive URLs better for SEO.
- URL Component restrictions: the word `category` is reserved. These extensions are unsupported: nl, nlqs, f, xls,
  doc, jws. Avoid special symbols; the Sitemap Generator silently drops badly formatted URLs.
- Changing a component: enter the new one, then add the previous value as an alias so old URLs keep working.
  Disabling the alias feature deletes all existing aliases. Aliases are ignored on Site Builder sites.
- Category URL Fragment is case sensitive. Use lowercase, no slashes.
- Page titles: Oracle suggests about 55 characters, unique per page, key phrase first. Meta descriptions: usually
  155 characters. The item field takes the whole tag, not plain text.
- Canonical: built from the preferred category of the item; with none selected NetSuite picks the most
  prominent category or tab. For subcategories with several parents the primary parent builds the canonical tag.
  Custom item or category templates can lose the tag.
- Redirects: relative paths in both fields for same-domain moves; `*` wildcard in the From field passes
  parameters through; a wildcard cannot redirect one descriptive URL to another. Oracle states search engines
  treat NetSuite redirects as 301. Create the redirect on the Primary Web Site URL domain, or it may never fire.
  Server-side redirects fire for URLs requested from the browser, not for internal single-page navigation.
- Sitemap: includes homepage, published commerce categories and subcategories, and items with Display in Web
  Store on, Exclude from Sitemap off and Inactive off. Matrix: only parents. One index file per 50,000 URLs.
  Out-of-stock items stay in. First generation needs a manual `sitemap:` line in robots.txt. Do not hand-edit
  generated files. Each domain needs its own robots.txt when domains share a root.
- Facets as URL parameters (Elbrus and later) are ignored by the page generator and need no robots.txt rule.
  Facets in the path create many indexable URLs and need robots.txt rules. Changing facet fields needs a re-index.
- Page generator best practices: no continuous polling (chat widgets), asynchronous AJAX, GET over POST for public
  data, no JavaScript errors, ES2024 syntax at most. Exclude browser-only code with
  `Environment.isPageGenerator()` in an extension, or `SC.isPageGenerator()` where the extensibility API is
  unavailable.
- JSON-LD: product detail pages only, SuiteCommerce 2020.1 or later with a theme based on the 2020.1 or
  later Base Theme. Oracle's sample is not valid JSON (single quotes, missing comma). Validate any markup.
- SuiteCommerce Rehydration (2026.1 and later) changes first-load rendering. It does not replace the checks above.
- Never promise rankings or an indexing date. Report configuration facts and the crawler's view.

## Output
- Crawler-view result per page type (home, category, facet, product): title, description, canonical, H1, JSON-LD,
  errors, with the `seodebug` URL pattern used (placeholder domain).
- A change list: record, field, old value, new value, menu path, risk.
- A robots.txt proposal and a redirect map if URLs change (see `templates/`; the CSV is a planning sheet, use the template from
  NetSuite's "Importing Website Redirects" assistant for the real import).
- Items not verified.

## Example
Request: "Google shows our product pages as blank. We use SuiteCommerce 2024.1."
Answer shape: ask for one product URL; fresh session `view-source` with `?seodebug=T&preview=1001`; report that
the log shows a console `TypeError` from an extension file and a 404 on a font subrequest; the extension calls an
analytics script synchronously, so propose wrapping it in `Environment.isPageGenerator()`; propose nothing else
until the re-test; after the fix, retest with `preview=1002`, confirm title, description, canonical and JSON-LD,
and tell the user to request re-indexing in Search Console themselves.
