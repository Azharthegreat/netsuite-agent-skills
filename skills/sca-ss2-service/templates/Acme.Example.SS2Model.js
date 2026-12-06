// Frontend model that calls the SuiteScript 2 service.
// Location: Workspace/<Extension>/Modules/Example/JavaScript/Acme.Example.SS2Model.js
// Start from the *.SS2Model.js the extension tools generated and change only urlRoot if it differs.
// Pattern follows Oracle's "Models in an Extension" and "Create a Baseline Extension" pages
// (SCModel requires SuiteCommerce or SCA 2020.1 or later; earlier SCA releases use Backbone, verify).
define(
  'Acme.Example.SS2Model',
  [
    'SCModel',
    'Utils'
  ],
  function (SCModelModule, Utils) {
    'use strict';

    var SCModel = SCModelModule.SCModel;

    function AcmeExampleSS2Model() {
      SCModel.call(this);

      // The second argument true marks a SuiteScript 2.x service. Omit it for SuiteScript 1.0 services.
      // Do not hardcode the deployed path: it is resolved after deploy and activation.
      this.urlRoot = function () {
        return Utils.getAbsoluteUrl(
          getExtensionAssetsPath('Modules/Example/SuiteScript2/Acme.Example.Service.ss'),
          true
        );
      };
    }

    AcmeExampleSS2Model.prototype = Object.create(SCModel.prototype);
    AcmeExampleSS2Model.prototype.constructor = AcmeExampleSS2Model;

    return AcmeExampleSS2Model;
  }
);
