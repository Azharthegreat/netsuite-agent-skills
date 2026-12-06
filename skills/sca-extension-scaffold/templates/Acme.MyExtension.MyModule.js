/**
 * Entry point for the example module. Rename Acme / MyExtension / MyModule to your own names
 * and keep the three parts in every AMD module name so nothing collides with core or another extension.
 *
 * The same entry point is loaded in Shopping, MyAccount and Checkout, so every component can be null.
 * List this file under javascript.entry_points and javascript.application.<app>.files in manifest.json.
 */
define('Acme.MyExtension.MyModule', [
    'Acme.MyExtension.MyModule.View'
], function (MyModuleView) {
    'use strict';

    // Replace with a real placeholder id from the page you are extending. Verify it in your release.
    var PLACEHOLDER_ID = '<placeholder-id>';

    return {
        mountToApp: function mountToApp(container) {
            var pdp = container.getComponent('PDP');

            if (!pdp) {
                // Not the product page (or the component is unavailable in this release).
                return;
            }

            // Short syntax: appends the child view to the PDP main view.
            pdp.addChildView(PLACEHOLDER_ID, function myViewConstructor() {
                return new MyModuleView();
            });
        }
    };
});
