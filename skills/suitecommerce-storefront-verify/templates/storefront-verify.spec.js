// Generic SuiteCommerce / SCA storefront check. Node, @playwright/test.
// Credentials and URLs come from environment variables only. Nothing is hard-coded.
//
// Required env:  STORE_URLS (comma separated base URLs, or STORE_URL for one),
//                STORE_LOGIN_PATH, STORE_ACCOUNT_PATH, STORE_USER, STORE_PASSWORD
// Optional env:  STORE_PATH_PREFIXES (comma separated, default "" for one run without a prefix),
//                STORE_EMAIL_SELECTOR, STORE_PASSWORD_SELECTOR, STORE_SUBMIT_SELECTOR,
//                STORE_LOGGED_IN_SELECTOR, STORE_IGNORE_ERRORS (regex), EVIDENCE_DIR
//
// Edit CASES (and LOGGED_OUT_CASES) below. Paths are examples only.

const { test, expect } = require('@playwright/test');
const fs = require('fs');
const path = require('path');

// ---- Cases to edit ---------------------------------------------------------------------------
// Each case: name (file-safe), path, and at least one of expectSelector or expectText.
const CASES = [
    { name: 'home', path: '/', expectSelector: 'body' },
    { name: 'product-example', path: '/example-product-url', expectText: 'Example Product' }
];
// Cases to repeat as a guest (names must exist in CASES).
const LOGGED_OUT_CASES = ['home'];
// ----------------------------------------------------------------------------------------------

function env(name, fallback) {
    const value = process.env[name];
    if (value !== undefined && value !== '') return value;
    if (fallback !== undefined) return fallback;
    throw new Error('Missing required environment variable: ' + name);
}

function list(value) {
    return value.split(',').map((s) => s.trim());
}

const BASE_URLS = list(process.env.STORE_URLS || env('STORE_URL')).filter(Boolean);
const PREFIXES = process.env.STORE_PATH_PREFIXES === undefined ? [''] : list(process.env.STORE_PATH_PREFIXES);
const EVIDENCE_DIR = process.env.EVIDENCE_DIR || 'evidence';
const IGNORE = process.env.STORE_IGNORE_ERRORS ? new RegExp(process.env.STORE_IGNORE_ERRORS) : null;

function safe(text) {
    return text.replace(/[^a-z0-9._-]+/gi, '_');
}

function shotPath(base, prefix, label) {
    const dir = path.join(EVIDENCE_DIR, safe(new URL(base).host + (prefix || '')));
    fs.mkdirSync(dir, { recursive: true });
    return path.join(dir, safe(label) + '.png');
}

// Collects console errors, page errors, failed requests and same-origin HTTP errors.
function watchErrors(page, origin) {
    const found = [];
    const add = (kind, text) => {
        if (IGNORE && IGNORE.test(text)) return;
        found.push(kind + ': ' + text);
    };
    page.on('console', (msg) => {
        if (msg.type() === 'error') add('console', msg.text());
    });
    page.on('pageerror', (err) => add('pageerror', String(err)));
    page.on('requestfailed', (req) => add('requestfailed', req.url() + ' ' + (req.failure() || {}).errorText));
    page.on('response', (res) => {
        if (res.status() >= 400 && res.url().startsWith(origin)) add('http ' + res.status(), res.url());
    });
    return found;
}

async function runCase(page, base, prefix, c, errors, label) {
    errors.length = 0;
    await page.goto(new URL(prefix + c.path, base).toString());
    if (c.expectSelector) await expect(page.locator(c.expectSelector).first()).toBeVisible();
    if (c.expectText) await expect(page.getByText(c.expectText).first()).toBeVisible();
    await page.screenshot({ path: shotPath(base, prefix, label), fullPage: true });
    expect(errors, 'new console or network errors').toEqual([]);
}

for (const base of BASE_URLS) {
    for (const prefix of PREFIXES) {
        const where = base + (prefix || '');

        test.describe('logged in: ' + where, () => {
            test.describe.configure({ mode: 'serial' });
            let context;
            let page;
            let errors;

            test.beforeAll(async ({ browser }) => {
                context = await browser.newContext(); // fresh context: empty browser cache
                page = await context.newPage();
                errors = watchErrors(page, new URL(base).origin);
            });

            test.afterAll(async () => {
                await context.close();
            });

            test('login session is confirmed', async () => {
                const user = env('STORE_USER');
                const password = env('STORE_PASSWORD');
                const loginPath = env('STORE_LOGIN_PATH');
                const accountPath = env('STORE_ACCOUNT_PATH');

                await page.goto(new URL(prefix + loginPath, base).toString());
                const loginUrl = page.url();

                const emailBox = process.env.STORE_EMAIL_SELECTOR
                    ? page.locator(process.env.STORE_EMAIL_SELECTOR).first()
                    : page.getByLabel(/e-?mail/i).first();
                const passwordBox = process.env.STORE_PASSWORD_SELECTOR
                    ? page.locator(process.env.STORE_PASSWORD_SELECTOR).first()
                    : page.getByLabel(/password/i).first();
                const submit = process.env.STORE_SUBMIT_SELECTOR
                    ? page.locator(process.env.STORE_SUBMIT_SELECTOR).first()
                    : page.getByRole('button', { name: /log ?in|sign ?in/i }).first();

                await emailBox.fill(user);
                await passwordBox.fill(password);
                await page.screenshot({ path: shotPath(base, prefix, '00-login-form-filled-password-hidden') });
                await submit.click();

                // Check (a): the page left the login URL.
                await expect(page).not.toHaveURL(loginUrl);
                // Check (b): a logged-in-only control is visible (theme dependent, override if needed).
                const loggedIn = process.env.STORE_LOGGED_IN_SELECTOR
                    ? page.locator(process.env.STORE_LOGGED_IN_SELECTOR).first()
                    : page.getByRole('link', { name: /log ?out|sign ?out/i }).first();
                await expect(loggedIn).toBeVisible();
                await page.screenshot({ path: shotPath(base, prefix, '01-logged-in-control') });

                // Check (c): the account page does not bounce back to the login page.
                await page.goto(new URL(prefix + accountPath, base).toString());
                await expect(page).not.toHaveURL(new RegExp(loginPath.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')));
                await page.screenshot({ path: shotPath(base, prefix, '02-account-page') });
            });

            for (const c of CASES) {
                test('case: ' + c.name, async () => {
                    await runCase(page, base, prefix, c, errors, 'loggedin-' + c.name);
                });
            }
        });

        test.describe('logged out: ' + where, () => {
            test.describe.configure({ mode: 'serial' });
            let context;
            let page;
            let errors;

            test.beforeAll(async ({ browser }) => {
                context = await browser.newContext();
                page = await context.newPage();
                errors = watchErrors(page, new URL(base).origin);
            });

            test.afterAll(async () => {
                await context.close();
            });

            for (const c of CASES.filter((x) => LOGGED_OUT_CASES.includes(x.name))) {
                test('guest case: ' + c.name, async () => {
                    await runCase(page, base, prefix, c, errors, 'guest-' + c.name);
                });
            }
        });
    }
}
