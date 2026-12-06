# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- chapter_3987870163.html : Custom GL Lines Plug-in Overview
- section_4211909641.html : Custom GL Lines Plug-in Process Flow
- section_4097647398.html : Transaction Types Supported By Custom GL Lines Plug-in
- section_4229148151.html : Custom GL Lines Plug-in Guidelines and Best Practices (validations, balance, 1,000 units, line 0)
- section_4072803104.html : customizeGlImpact(transactionRecord, standardLines, customLines, book) (1.0 signature)
- article_8102434206.html : customizeGlImpact(context) (2.x signature, sample)
- article_1122556834.html : Plug-in Implementation Script File Creation for SuiteScript 2.0
- section_48095106414.html : StandardLines (2.x)
- section_95095135857.html : StandardLine (2.x), property list (accountId, debitAmount, creditAmount and the rest, all read-only)
- section_7095141731.html : CustomLines (2.x)
- section_97094831021.html : CustomLine (2.x)
- section_4072822491.html : Common StandardLine and CustomLine Object Methods (1.0 getters)
- section_3989534344.html : Custom GL Lines Plug-in Implementation Development
- section_3996453801.html : Adding the Plug-in Implementation
- section_3996554772.html : Configuring the Custom GL Lines Plug-in Implementation
- section_3996454261.html : Test the Plug-in Implementation
- section_158288618977.html : Custom GL Lines Plug-ins as XML Definitions
- article_1114080428.html : Enabling SuiteGL Features
- section_N1481077.html : GL Impact Page
- section_4298138426.html and section_4387502858.html : Custom Lines on Reports and in Searches, Searches for Custom GL Lines (read through a search summary only)

## Not verified
- Whether `@NApiVersion 2.1` is accepted for the customglplugin script type. Oracle's 2.x sample uses 2.x. The skill's template follows the sample.
- Behaviour on edit and delete, and ordering when several implementations match one transaction. Oracle's process flow page does not cover them.
- Whether `scriptid` must equal the script file name. Oracle's XML page says so. Test your deploy.
- Whether a plug-in can adjust a standard line other than by adding offsetting custom lines.
- The Setup path for the Custom GL Lines feature label: Oracle's SuiteGL page says Custom GL Lines. A development page says Custom GL Lines Plug-in. Use whichever your Enable Features page shows.
