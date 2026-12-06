/**
 * Backend model for the example service. Keep it in the same folder as the service.
 * Placeholders: customrecord_example, custrecord_example_owner, custrecord_example_value.
 * Every read and write is limited to records owned by the current user.
 * request.body is used in Oracle's tutorial. request.parameters is the usual SSP request property for query
 * string values: verify both on your release before relying on them.
 *
 * @NApiVersion 2.x
 * @NModuleScope TargetAccount
 */
define(['N/record', 'N/search', 'N/runtime'], function (record, search, runtime) {
    'use strict';

    var RECORD_TYPE = 'customrecord_example';

    function currentUserId() {
        return runtime.getCurrentUser().id;
    }

    function parseBody(request) {
        var data = JSON.parse(request.body);
        if (!data || typeof data.value !== 'string' || data.value.length === 0 || data.value.length > 300) {
            throw new Error('Invalid value');
        }
        return data;
    }

    // Returns true only when the record belongs to the current user.
    function ownedByCurrentUser(id) {
        var rows = search.create({
            type: RECORD_TYPE,
            filters: [
                ['internalid', 'anyof', id], 'AND',
                ['custrecord_example_owner', 'anyof', currentUserId()]
            ],
            columns: ['internalid']
        }).run().getRange({ start: 0, end: 1 });
        return rows.length === 1;
    }

    return {
        get: function (request) {
            var filters = [['custrecord_example_owner', 'anyof', currentUserId()]];
            var id = request.parameters && request.parameters.internalid;
            if (id) {
                filters.push('AND', ['internalid', 'anyof', id]);
            }
            var rows = search.create({
                type: RECORD_TYPE,
                filters: filters,
                columns: ['internalid', 'custrecord_example_value']
            }).run().getRange({ start: 0, end: 100 });

            var out = rows.map(function (row) {
                return {
                    internalid: row.getValue('internalid'),
                    value: row.getValue('custrecord_example_value')
                };
            });
            // A frontend model cannot accept an array for a single record, so return one object when there is one.
            return out.length === 1 && id ? out[0] : out;
        },

        post: function (request) {
            var data = parseBody(request);
            var rec = record.create({ type: RECORD_TYPE });
            rec.setValue({ fieldId: 'custrecord_example_owner', value: currentUserId() });
            rec.setValue({ fieldId: 'custrecord_example_value', value: data.value });
            return rec.save();
        },

        put: function (request) {
            var data = parseBody(request);
            if (!data.internalid || !ownedByCurrentUser(data.internalid)) {
                throw new Error('Not allowed');
            }
            var rec = record.load({ type: RECORD_TYPE, id: data.internalid });
            rec.setValue({ fieldId: 'custrecord_example_value', value: data.value });
            return rec.save();
        },

        'delete': function (request) {
            var id = request.parameters && request.parameters.internalid;
            if (!id || !ownedByCurrentUser(id)) {
                throw new Error('Not allowed');
            }
            return record.delete({ type: RECORD_TYPE, id: id });
        }
    };
});
