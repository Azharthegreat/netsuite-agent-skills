---
name: suitecommerce-storefront-verify
description: Verify a SuiteCommerce or SCA storefront change in a real browser with Playwright: log in as a test customer first, prove the session is logged in, then run each test case with screenshots, console and network error checks, cache awareness, and multiple domains or languages. Use when a user says "verify the storefront", "test my extension on the site", "check it logged in", "take screenshots of the change", or "it works for me but not for the customer".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Verify a SuiteCommerce storefront change with Playwright

The pain: a change is declared done after one look at a logged-out page, or after a page that
silently redirected to the login form. Prices, My Account, checkout and many extensions behave
differently for a logged-in customer, and caches hide a deploy that did not land. This skill makes
"verified" mean: logged in, proven, each case captured, no new errors, right domain, right language.

## When to use
- After an extension, theme, configuration or item change reaches a sandbox, development domain or production.
- A customer reports something you cannot reproduce logged out.
- Not for load testing, and never against a store you were not given permission to test.

## Workflow
1. Collect inputs from the user: store URL(s), the login page path, a TEST customer account created for
   testing, the cases to check (page, expected text or element), and which languages or domains matter.
   Credentials go into environment variables only (`STORE_USER`, `STORE_PASSWORD`). Never ask the
   user to paste a password into chat, never write it to a file, a script, a log or a report.
   Never use a real customer's login. If no test customer exists, the user creates one (see
   `netsuite-customer-web-access`).
2. Copy `templates/` into a scratch folder outside the repo (or a gitignored folder). Run
   `npm init -y`, `npm i -D @playwright/test`, `npx playwright install chromium`.
3. Check the setup before testing: has the change been deployed AND activated AND the cache
   invalidated for this domain? If not, fix that first (`sca-extension-deploy-checklist`). Testing
   an old version proves nothing.
4. Log in first. Run the login test. It must pass three checks before any other case runs:
   (a) the login form submitted and the page left the login URL, (b) a logged-in-only control is
   visible (by default a log out or sign out link; override the selector for your theme), and
   (c) a My Account URL loads without being redirected back to login. Screenshot all three.
   If any check fails, stop and report; do not continue to the cases. See `references/login-state-checks.md`.
5. Run each case, one at a time, in the same logged-in session: navigate, wait for the expected
   element or text (not a fixed sleep), assert it, take a full-page screenshot named after the case.
6. Check errors per case. The template records `console` errors, uncaught `pageerror`s, failed
   requests and same-origin responses with status 400 or more, and fails the case on new ones. Known
   noise goes in `STORE_IGNORE_ERRORS` (a regex), with a written reason.
7. Repeat logged out for the cases that matter to guests (`LOGGED_OUT_CASES`), then for each domain
   and language the user listed. A fresh browser context starts with an empty cache, so Playwright
   itself does not hide a deploy; the CDN and NetSuite caches can.
8. Report with PASS or FAIL per case, screenshot paths, console and network findings, and what was
   not tested. Do not claim a fix until the logged-in case passed on the target domain.

## Rules
- Prove login, do not assume it. A successful form submit is not proof. The check is a visible
  logged-in control plus an account page that stays on the account URL.
- Prefer visible, user-level checks (roles, labels, text) over internal flags. A community report
  says `SC.ENVIRONMENT.siteSettings.is_logged_in` returned false for a logged-in shopper in one
  release; treat page globals as a hint and verify in your release. The Extensibility API's
  `UserProfile.getUserProfile()` returns a promise with visitor data and is meant for extension code, not for a Playwright script.
- Wait for conditions (selector visible, text present), never a blind `waitForTimeout`.
- Invalidating the cache clears CDN and internal caches, not the visitor's browser cache. Use a
  new context per run and, for a change you suspect is cached, add a visible version marker to the
  extension (a data attribute or text) and assert it in the case.
- Query-string cache busting is not documented in the Oracle pages used here; do not rely on it. Verify on your domain before using it.
- First activation on a domain needs a cache invalidation request before testing (Oracle).
- Different domains can have different themes, extensions and site settings. Test each domain
  you ship to, and note which was tested in the report.
- Languages and currencies depend on how the site exposes them (path prefix, parameter, or a
  switcher). Ask; do not guess URLs. The template takes a list of path prefixes.
- Do not place orders, change passwords, save addresses or submit forms that write to the account
  unless the user asks for that case on a sandbox. Stop and ask before any write.
- Screenshots can show customer data. Use the test account, keep screenshots out of git, and scrub before sharing.
- Do not commit `.env`, `evidence/`, `playwright/.auth/` or traces. Saved auth state contains session cookies.

## Output
- Table: case, domain, language, logged in (yes or no), PASS or FAIL, screenshot file, error summary.
- Login proof: the three login checks with screenshots.
- Not verified list (cases skipped, domains skipped, cache state unknown).

## Example
Request: "Check that the new stock badge shows on product pages for logged-in customers on the dev domain."
Answer shape: ask for the dev URL, login path, a test account in env vars and two product paths;
confirm the extension is activated and the cache invalidated; run login test (URL left login page,
log out link visible, account page stayed put, 3 screenshots); run the two product cases, assert the
badge text, screenshot each; collect console and network errors; repeat logged out to confirm the
badge rule for guests; report PASS or FAIL per case and that production was not tested.
