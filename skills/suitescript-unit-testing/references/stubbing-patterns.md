# Stubbing patterns

Every pattern here is Jest plus the stub behaviour Oracle documents. Where a detail depends on your installed package version, it says so.

## What the package gives you

- Stubs for SuiteScript 2.x modules, listed as `CORE_STUBS` in `jest-configuration/SuiteCloudJestConfiguration.js` (record, search, runtime, email, file, format, https, log, error, task, ui/serverWidget, currentRecord and many more). Read that list in your installed copy before assuming a module is covered.
- `moduleNameMapper` entries that point each `N/...` import at its stub, and a mapping for `SuiteScripts/...` imports to the project's FileCabinet folder.
- A transform that lets Jest load AMD `define()` scripts. The npm manifest lists `babel-jest`, `@babel/preset-env` and `babel-plugin-transform-amd-to-commonjs` as dependencies.

## Method mocks (Oracle's examples)

```javascript
import runtime from 'N/runtime';
import Script from 'N/runtime/script';

runtime.getCurrentScript.mockReturnValue(Script);
Script.getParameter.mockImplementation(options =>
    options.name === 'custscript_example_test' && 15);
```

## Record load and save

```javascript
import record from 'N/record';
import Record from 'N/record/instance';

jest.mock('N/record');
jest.mock('N/record/instance');

record.Type = { SALES_ORDER: 'salesorder' };   // enums are yours to define
record.load.mockReturnValue(Record);
Record.getValue.mockReturnValue('F');

// act, then:
expect(record.load).toHaveBeenCalledWith({ type: 'salesorder', id: 123 });
expect(Record.save).toHaveBeenCalledTimes(1);
```

The README example for `N/record` uses `jest.mock("N/record")` and `jest.mock("N/record/instance")`. Oracle's IDE tutorial imports the same paths without the explicit `jest.mock` call. If your version needs one or the other, the error will say so.

## A search with results

Build result doubles by hand. The script only needs the methods it calls.

```javascript
import search from 'N/search';
jest.mock('N/search');

const row = (values) => ({
    id: values.id,
    getValue: ({ name }) => values[name],
    getText: ({ name }) => values[name + '_text']
});

const run = jest.fn().mockReturnValue({
    each: (cb) => { [row({ id: '1', email: 'a@example.com' })].every(cb); }
});
search.create.mockReturnValue({ run });
```

For `runPaged`, return `{ count, pageRanges: [{ index: 0 }], fetch: () => ({ data: [row(...)] }) }`. Mirror only what the script reads.

## Entry point arguments

Oracle's tutorial models the entry point parameter as an object:

```javascript
const context = { UserEventType: { CREATE: 'CREATE', EDIT: 'EDIT', VIEW: 'VIEW' } };
const scriptContext = { request: { parameters: { record_id: 14 } } };
```

Use the real string values NetSuite passes (`context.type` is `'create'`, `'edit'`, `'view'` and so on). Check the entry point page for the script type.

## Custom stub for a missing module

`customStubs` in `jest.config.js` maps a module name to your own file. The stub defines the module with `define()` and exposes the methods you need as functions Jest can mock. Oracle's README example does this for `N/http` with a `get` method. Write the stub in the same style as the files under `node_modules/@oracle/suitecloud-unit-testing/stubs/`, and register it in `customStubs`.

## Without Oracle's package

Plain Jest can mock a module that does not exist on disk with `jest.mock('N/record', factory, { virtual: true })`. You must then also handle the `define()` wrapper (an AMD to CommonJS transform, or a `global.define` shim). This is standard Jest behaviour, not an Oracle-documented route. Use it only when the package cannot be installed.
