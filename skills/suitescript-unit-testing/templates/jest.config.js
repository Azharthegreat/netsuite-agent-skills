/**
 * jest.config.js for a SuiteCloud project with Oracle's SuiteCloud Unit Testing package.
 * Install first (ask the user before running installs):
 *   npm install --save-dev @oracle/suitecloud-unit-testing jest
 *
 * build() also sets the transform (babel-jest, @babel/preset-env, AMD to CommonJS) that lets tests use
 * ES import and lets Jest load define() scripts. Do not override `transform` here.
 *
 * Check the exact shape against the README of the version you install:
 *   https://github.com/oracle/netsuite-suitecloud-sdk/tree/master/packages/unit-testing
 */
const SuiteCloudJestConfiguration = require('@oracle/suitecloud-unit-testing/jest-configuration/SuiteCloudJestConfiguration');

module.exports = SuiteCloudJestConfiguration.build({
    // Folder that contains FileCabinet. The README examples use 'src'.
    projectFolder: 'src',

    // ACP = Account Customization Project, SUITEAPP = SuiteApp.
    projectType: SuiteCloudJestConfiguration.ProjectType.ACP,

    // Only for modules the package does not stub. One entry per module.
    // The stub file defines the module with define(), see references/stubbing-patterns.md.
    // customStubs: [
    //     { module: 'N/http', path: '<rootDir>/customStubs/http.js' }
    // ]
});
