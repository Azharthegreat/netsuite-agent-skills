/**
 * Example service for a SuiteCommerce extension (SuiteScript 2.x).
 * Location: Workspace/<Extension>/Modules/Example/SuiteScript2/Acme.Example.Service.ss
 * Do not add @NScriptType: it is not allowed in .ss files.
 *
 * @NApiVersion 2.x
 * @NModuleScope Public
 */
define(['./Acme.Example.Model', 'N/runtime', 'N/log'], function (model, runtime, log) {
    'use strict';

    // Anonymous visitors have id 0. Oracle's tutorial also rejects role 17 (named as Shopper there).
    // Verify the role id in your account before relying on it.
    function isLoggedIn() {
        var user = runtime.getCurrentUser();
        return user.id > 0 && String(user.role) !== '17';
    }

    function service(context) {
        var result = {};

        try {
            if (!isLoggedIn()) {
                result = { type: 'error', message: 'You must be logged in to use this service.' };
            } else {
                switch (context.request.method) {
                    case 'GET':
                        result = model.get(context.request);
                        break;
                    case 'POST':
                        result = model.post(context.request);
                        break;
                    case 'PUT':
                        result = model.put(context.request);
                        break;
                    case 'DELETE':
                        result = model.delete(context.request);
                        break;
                    default:
                        result = { type: 'error', message: 'Method not supported.' };
                }
            }
        } catch (e) {
            log.error({ title: 'Acme.Example.Service', details: e });
            result = { type: 'error', message: 'The request could not be completed.' };
        }

        // Without stringify the client receives "[object Object]".
        context.response.write(JSON.stringify(result));
    }

    return { service: service };
});
