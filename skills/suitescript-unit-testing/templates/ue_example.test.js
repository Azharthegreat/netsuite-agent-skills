/**
 * Jest test for a User Event script. Pattern: Given / When / Then.
 * Put this file in __tests__/ and the script under src/FileCabinet/SuiteScripts/.
 *
 * Script under test (src/FileCabinet/SuiteScripts/ue_example_credit_hold.js), shown for context:
 *
 *   define(['N/runtime', 'N/log'], (runtime, log) => {
 *       const beforeSubmit = (context) => {
 *           const limit = Number(runtime.getCurrentScript().getParameter({ name: 'custscript_example_limit' }));
 *           if (!limit) { throw new Error('MISSING_LIMIT'); }
 *           const balance = Number(context.newRecord.getValue({ fieldId: 'balance' }));
 *           if (balance > limit) {
 *               context.newRecord.setValue({ fieldId: 'custentity_example_hold', value: true });
 *           }
 *       };
 *       return { beforeSubmit };
 *   });
 *
 * Module paths (N/runtime, N/runtime/script) follow Oracle's tutorial pages and are in CORE_STUBS
 * in package 1.9.1. If an import fails, check the list in your installed package version.
 *
 * ES import works here only because SuiteCloudJestConfiguration.build() sets a transform that runs
 * babel-jest with @babel/preset-env and the AMD to CommonJS plugin on every .js file, this test
 * included. Use templates/jest.config.js unchanged. Without that transform, use require() instead.
 */
import script from '../src/FileCabinet/SuiteScripts/ue_example_credit_hold';

import runtime from 'N/runtime';
import Script from 'N/runtime/script';

jest.mock('N/runtime');
jest.mock('N/runtime/script');

/** Plain object that mirrors the parts of newRecord the script uses. */
const makeNewRecord = (balance) => ({
    getValue: jest.fn(({ fieldId }) => (fieldId === 'balance' ? balance : null)),
    setValue: jest.fn()
});

const givenLimit = (limit) => {
    runtime.getCurrentScript.mockReturnValue(Script);
    Script.getParameter.mockImplementation(({ name }) =>
        name === 'custscript_example_limit' ? limit : null);
};

beforeEach(() => {
    jest.clearAllMocks();
});

describe('beforeSubmit credit hold', () => {
    it('throws when the limit parameter is missing', () => {
        // given
        givenLimit(null);
        const context = { newRecord: makeNewRecord(500) };

        // when / then
        expect(() => script.beforeSubmit(context)).toThrow('MISSING_LIMIT');
        expect(context.newRecord.setValue).not.toHaveBeenCalled();
    });

    it('does nothing when the balance is under the limit', () => {
        // given
        givenLimit(1000);
        const context = { newRecord: makeNewRecord(999) };

        // when
        script.beforeSubmit(context);

        // then
        expect(context.newRecord.setValue).not.toHaveBeenCalled();
    });

    it('sets the hold field once when the balance is over the limit', () => {
        // given: NetSuite can return numbers as strings, so pass one
        givenLimit('1000');
        const context = { newRecord: makeNewRecord('1500.25') };

        // when
        script.beforeSubmit(context);

        // then
        expect(context.newRecord.setValue).toHaveBeenCalledTimes(1);
        expect(context.newRecord.setValue).toHaveBeenCalledWith({
            fieldId: 'custentity_example_hold',
            value: true
        });
    });
});
