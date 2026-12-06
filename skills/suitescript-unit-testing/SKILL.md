---
name: suitescript-unit-testing
description: Sets up and writes Jest unit tests for SuiteScript 2.x with Oracle's SuiteCloud Unit Testing package (@oracle/suitecloud-unit-testing). Covers project layout, jest.config.js, stubbing N/ modules, custom stubs, testing entry points such as beforeSubmit and onRequest, enum handling, coverage, and what a local test cannot prove. Use when asked to "add unit tests to a SuiteScript", "mock N/record in Jest", "jest cannot find module N/search", or "how do I test a User Event script without NetSuite".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# SuiteScript Unit Testing

SuiteScript only runs inside NetSuite, so most scripts ship with no tests at all. Jest cannot resolve `N/record`, the script is wrapped in `define()`, and the real record behaviour (sourcing, validation, governance) is not available locally. Oracle's SuiteCloud Unit Testing package solves the first two: it maps every `N/` module to a stub and transforms the AMD script so Jest can load it. It does not solve the third. This skill sets the project up, writes tests that check your own logic, and says plainly what still needs a sandbox.

## When to use
- A SuiteScript project has no `__tests__` folder and the user wants one.
- Jest fails with "Cannot find module 'N/record'" or a `define is not defined` error.
- A script needs a regression test before a refactor.
- The user asks how to mock `search.create`, `record.load`, `runtime.getCurrentScript` or a script parameter.

## Workflow
1. **Inspect the project.** Find the SuiteCloud project root (the folder with `suitecloud.config.js` or `project.json`), the script folder (normally `src/FileCabinet/SuiteScripts`), and any existing `package.json`, `jest.config.js` or `__tests__`. Do not overwrite them.
2. **Check the runtime.** The package README (checked on 1.7.0) lists Node.js 22 LTS. Run `node --version` first. The npm registry showed 1.9.1 as latest when this skill was written. Pin an exact version in `package.json` and commit the lockfile.
3. **Install.** From the project root: `npm install --save-dev @oracle/suitecloud-unit-testing jest`. Projects created with SuiteCloud CLI for Node.js can opt in during `project:create`. Ask the user before running any install. Package 1.9.1 depends on `babel-jest` 30.5.1, so install a Jest 30 release to match it (Oracle's older tutorial pins Jest 27, verify in your account if you keep that).
4. **Configure.** Create `jest.config.js` from `templates/jest.config.js`. Set `projectFolder` to the folder that holds `FileCabinet` (the README examples use `src`) and `projectType` to `ACP` (Account Customization Project) or `SUITEAPP`. Add `"test": "jest"` to `package.json` scripts. Oracle's tutorial uses `jest --testPathPattern=__tests__ --coverage --collectCoverageFrom=src/FileCabinet/SuiteScripts/*`.
5. **Pick what to test.** Test your own decisions: branches, field values you compute, calls you make with the right arguments, errors you catch. Do not test that `record.save` saves. List the cases first (happy path, missing parameter, empty search, thrown error) before writing code.
6. **Write one test file per script** in `__tests__/`, using `templates/ue_example.test.js` as the pattern. Import the script, import the `N/` modules it uses, `jest.clearAllMocks()` in `beforeEach`, then Given / When / Then.
7. **Stub what is missing.** If a module is not in the package's `CORE_STUBS` list, write a custom stub and register it under `customStubs` in `jest.config.js` (see `references/stubbing-patterns.md`).
8. **Run and read coverage.** `npm test`. Oracle recommends at least 80 percent coverage of the script and says 100 percent is not always realistic. Coverage tells you which lines ran, not whether NetSuite would accept the result.
9. **State the gap.** End the handoff with the list of behaviours a local test cannot show (below) and the sandbox check that covers each.

## Rules
- Entry points are plain functions. Call them directly: `script.beforeSubmit(context)`. Build `context` as an object that mirrors the real one, for example `{ newRecord, type, UserEventType: { CREATE: 'create' } }`.
- Enums are not filled in for you. Oracle's page on enums says to define in the test file the enum members your script uses (for example `record.Type = { SALES_ORDER: 'salesorder' }`), or the test throws. Use the real string value NetSuite expects, not the key name, when the script passes it on.
- Imports in tests use the module path as NetSuite does: `import record from 'N/record'`. Record, script and similar instance objects have their own stub paths such as `N/record/instance` and `N/runtime/script`.
- ES `import` in test files works because the package's `jest.config.js` transforms every `.js` file, tests included, with `babel-jest`, `@babel/preset-env` and the AMD to CommonJS plugin (`SuiteCloudJestTransformer.js`). Keep the generated `transform` entry. If you replace it, switch the tests to `require()`.
- `jest.clearAllMocks()` in `beforeEach` stops one test's `mockReturnValue` leaking into the next. Oracle's tutorial does the same.
- Script parameters: mock `runtime.getCurrentScript` to return the script stub, then `Script.getParameter.mockImplementation(({ name }) => params[name])` so each test controls its own parameter values.
- Search results: build plain objects with `getValue` and `getText` functions. A test double for a result does not have to be a full `search.Result`.
- Test governance logic by mocking `getRemainingUsage` to return a low number, not by trying to burn units.
- Keep production code importable. A script that runs work at file load (outside any entry point) is hard to test. Move the work into a function.
- `jest.mock('N/record', factory, { virtual: true })` is standard Jest and works without Oracle's package, but then you also need your own AMD transform. Prefer Oracle's package for SuiteScript projects.
- Fix a missing stub with a custom stub in your repo first. The upstream repository takes pull requests only from contributors who signed the Oracle Contributor Agreement, so an upstream fix is slow at best.

## What a local test cannot show
Stubs return what you tell them to. So a green run does not prove any of these:
- Field sourcing, calculation and validation (these run on NetSuite, and differ between standard and dynamic mode).
- Governance cost and script type limits (a User Event, Map/Reduce and Suitelet each have their own).
- Role and permission behaviour, including Execute As Role on a deployment.
- Saved search and SuiteQL results against real data, and search filter semantics.
- Whether the script record, deployment, parameters and event types are configured right.
- Concurrency, locks and what happens when two scripts touch one record.
Cover each with a sandbox run before production. Never point a test at a production account.

## Output
1. Files added or changed: `package.json` scripts and devDependencies, `jest.config.js`, test files under `__tests__/`.
2. The case list and which cases are covered.
3. The `npm test` result and coverage figure, or "not run" with the reason.
4. The sandbox checks that remain, one line each.
5. Anything not verified.

## Example
Request: "Add tests to ue_set_credit_hold.js. It sets a field when the balance passes a limit read from a script parameter."

Answer shape: install and configure as above, then write four cases. Parameter missing throws the expected error. Balance under the limit sets nothing. Balance over the limit calls `setValue` once with the hold field id. A `getValue` that returns a string, as NetSuite can, is converted before the comparison. Report coverage, and list the sandbox checks: the field id on a real customer, the role the script runs under, and the field's behaviour when the record is saved through the UI.
