# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_164882052792.html : SuiteCloud Unit Testing with Jest (overview, points to the GitHub README)
- section_1025093934.html : Step One, set up your IDE for unit testing (project structure: src/, __tests__/, jest.config.js, package.json, coverage/)
- section_1025100538.html : Step Two, set up your unit test file (imports, beforeEach with jest.clearAllMocks, Given / When / Then)
- section_1025100646.html : Validate your tests (npm test script, devDependencies, 80 percent coverage target)
- subsect_71090852985.html : Mocking SuiteScript methods and objects in unit tests
- subsect_83100622627.html : Mocking method examples (mockReturnValue, mockImplementation)
- subsect_67091112583.html : Mocking entry point functions (context objects)
- subsect_18091051797.html : Handling enums in unit tests

Package and source:

- https://github.com/oracle/netsuite-suitecloud-sdk/tree/master/packages/unit-testing : README (Node.js 22 LTS, install, jest.config.js, customStubs, N/record and N/http examples, contributions welcome per the repository contribution guide)
- https://github.com/oracle/netsuite-suitecloud-sdk/blob/master/CONTRIBUTING.md : pull requests accepted from contributors who signed the Oracle Contributor Agreement
- https://github.com/oracle/netsuite-suitecloud-sdk/blob/master/packages/unit-testing/jest-configuration/SuiteCloudJestTransformer.js : babel-jest transformer with @babel/preset-env and babel-plugin-transform-amd-to-commonjs, applied to every .js file (ES import in tests)
- https://github.com/oracle/netsuite-suitecloud-sdk/blob/master/packages/unit-testing/package.json : version 1.9.1, babel-jest 30.5.1 dependency
- https://github.com/oracle/netsuite-suitecloud-sdk/blob/master/packages/unit-testing/jest-configuration/SuiteCloudJestConfiguration.js : CORE_STUBS, transform, moduleNameMapper
- https://registry.npmjs.org/@oracle/suitecloud-unit-testing/latest : version 1.9.1 and dependency list when this skill was written
- https://jestjs.io/docs/mock-function-api : Jest mock functions

## Not verified

- Exact `jest.config.js` code. The README was read through a summarising fetch, so the template follows its described shape (`SuiteCloudJestConfiguration.build`, `projectFolder`, `projectType`, `customStubs`). Compare with the README of the version you install.
- Whether `jest.mock('N/record')` is required in your version or the stubs are already Jest mocks. Oracle's IDE tutorial uses the stubs without it, the README example uses it.
- The stub module paths used in `templates/ue_example.test.js` (`N/runtime/script`, `N/record/instance`) are in `CORE_STUBS` on the master branch (1.9.1). Check them against your installed version.
- Oracle's tutorial pins `jest` ^27 and the package ^1.2.0. Package 1.9.1 ships `babel-jest` 30.5.1, so the skill recommends Jest 30. Running Jest 27 with that transformer was not tested.
- Behaviour of the custom stub format. Read an existing file under `node_modules/@oracle/suitecloud-unit-testing/stubs/` before writing one.
- "Cannot test locally" list. It follows from stubs returning scripted values. It is not a statement from an Oracle page.
