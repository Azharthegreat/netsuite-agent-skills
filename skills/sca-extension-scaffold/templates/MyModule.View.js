/**
 * View for the example module. The pattern below is the Backbone.View form Oracle documents for
 * releases before 2020.2. From SCA/SuiteCommerce 2020.2 Oracle asks you to extend SCView instead:
 * copy the import and base class from the "Create a View" and Extensibility API pages for your
 * release (the exact SCView import was not verified here).
 *
 * File: Modules/MyModule/Javascript/MyModule.View.js
 * AMD name: keep the Vendor.Extension.Module prefix.
 */
define('Acme.MyExtension.MyModule.View', [
    'Backbone',
    'acme_myextension_mymodule.tpl'
], function (Backbone, acme_myextension_mymodule_tpl) {
    'use strict';

    return Backbone.View.extend({
        template: acme_myextension_mymodule_tpl,

        getContext: function getContext() {
            return {
                message: 'Hello from MyModule'
            };
        }
    });
});
