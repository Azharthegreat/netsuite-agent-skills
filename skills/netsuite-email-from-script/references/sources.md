# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_4358552361.html : N/email Module (methods, bounceback difference, Vicarious Email, records shared across types)
- section_4358681681.html : email.send(options) (parameters, limits, relatedRecords rules, errors, governance 20)
- section_4358667505.html : email.sendBulk(options) (governance 10, bulk server, no bounceback)
- section_0303024311.html : N/email Module Script Sample (author placeholder -515, undefined variables)
- section_157072844224.html : SuiteScript 2.1 API Governance (email.send 20, email.sendBulk 10, file.load 10)
- section_N3351480.html : Script Type Usage Unit Limits
- chapter_N2999459.html : Creating Script Parameters (List/Record type, script id rules)
- section_4296359529.html : N/runtime Module (getParameter)
- chapter_N3361453.html : User Event Script Best Practices (post-processing in afterSubmit)

## Not verified

- Meaning of `author: -5`. It appears in Oracle's `sendBulk` and Map/Reduce samples with no explanation. The skill does not rely on it.
- A maximum recipient count for `sendBulk`. Oracle's page does not state one.
- Whether an inactive Employee is accepted as `author`. Not covered in the pages used.
- Whether `File.size` is reliably populated for every `file.load`. Verify in your account before relying on the size check in the template.
- Sandbox email delivery restrictions. Check your account's email preferences before testing.
- The exact Vicarious Email permission name: Oracle's pages spell it two ways (`ADMI_VICARIOUS_EMAIL` and `ADMI_VICARIOUS_EMAILS`). The skill calls it "Vicarious Email".
