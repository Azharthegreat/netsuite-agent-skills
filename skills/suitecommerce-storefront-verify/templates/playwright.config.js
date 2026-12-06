// Minimal config. Run from the folder that holds storefront-verify.spec.js:  npx playwright test
const { defineConfig } = require('@playwright/test');

module.exports = defineConfig({
    testDir: '.',
    testMatch: /.*\.spec\.js/,
    workers: 1,                 // one logged-in session at a time; avoids lockouts and noisy logs
    retries: 0,                 // a flaky storefront check should be looked at, not retried away
    reporter: [['list']],
    outputDir: 'evidence/results',
    use: {
        screenshot: 'only-on-failure',
        trace: 'retain-on-failure',   // traces can contain cookies; keep them out of git
        viewport: { width: 1280, height: 900 }
    }
});
