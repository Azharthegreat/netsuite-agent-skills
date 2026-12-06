---
name: feature-enablement-impact
description: Assess what turning on a NetSuite feature at Setup > Company > Enable Features will change, which features cannot be turned off again, what they depend on, and what to test first in a sandbox. Use when someone says "can we enable multiple currencies", "can I turn this feature off again", "enable features is irreversible", "what breaks if we enable multi-location inventory", "feature dependency error in SDF", "Enable the feature before enabling the feature", or "before we switch on OneWorld features".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite feature enablement impact

A check box on the Enable Features page is a one-click change with long consequences. Some
features can be turned off again, some only until the first real record exists, some never.
Enabling one adds fields to forms, sublists to transactions, accounts to the chart and
validation to saves, and scripts, saved searches and integrations written before the change may
meet data they were not built for.

## When to use
- Someone wants to enable a feature in production.
- Someone asks whether a feature can be turned off again.
- A feature was enabled in a sandbox and things broke, or an SDF deploy reports a feature error.
- Planning a release that depends on a feature being present in the target account.

## Workflow
Enabling or disabling a feature changes the account configuration. It stops for the user's yes
in any account, and in production only after a sandbox run. Reading the feature state is safe.

1. **Name the feature exactly** as it appears on Enable Features, with its subtab, and the
   reason it is wanted. Setup > Company > Enable Features (some help pages show the path as
   Setup > Company > Setup Tasks > Enable Features). It needs the Enable Features permission
   (ADMI_ENABLEFEATURES, Full).
2. **Classify reversibility** using `references/one-way-features.md`: reversible, reversible
   only with conditions, irreversible, or unknown. When the table has no row, search Oracle's page
   for that feature for "disable" and record the quote. If nothing is stated, write "verify in your
   account" and treat it as irreversible until a sandbox proves otherwise.
3. **List dependencies both ways.** What must be on first (for example Multiple Currencies before
   Currency Exchange Rate Types), and what is on that this feature is incompatible with (for
   example Multi-Subsidiary Customer cannot be enabled while an incompatible feature, such as EU One
   Stop Shop, is on). SDF reports a missing prerequisite as "Enable the X feature before enabling
   the Y feature".
4. **Find the blast radius.** For the feature, list what appears or changes: new fields,
   subtabs and sublists on forms, new accounts or records the system creates, new required fields,
   changed save validation. Then search the codebase and account for what reads those
   objects: scripts (`getValue`, `getSublistValue`, saved search columns, SuiteQL), custom forms
   with hidden or required fields, integrations that map transaction fields, CSV import maps,
   reports. Use `references/blast-radius.md` for the questions to ask per feature type.
5. **Test in a sandbox first.** Refresh or use a recent sandbox, enable the feature there, run
   the regression list from step 4 and the account's key flows (order to cash, procure to pay,
   period close). A sandbox does not prove production data is ready: write down what production
   data could differ (existing transactions, existing periods).
6. **Prepare the exit.** If the feature is irreversible, there is no exit: say so in the plan
   and get written approval. If reversible, note the exact conditions and the clean-up order.
7. **Fill the checklist** in `templates/feature-change-checklist.md` and attach it to the ticket.
8. **Ask the user** before enabling in production: state feature, reversibility, dependencies,
   test evidence, and the window. Enable it yourself only if the user says so.
9. **After enabling,** re-run the smoke tests, check scripts' error logs for an hour, and record
   the date, user and Enable Features subtab in the change log. Terms of Service prompts (SuiteCloud
   features, Currency Exchange Rate Integration notice) are accepted by an administrator, not by
   you.

## Rules
- Do not guess reversibility from the feature name. Some features that sound optional are
  permanent once used; some that sound big are reversible.
- Reversibility often depends on use: a feature may be switchable until the first transaction,
  period or item exists. Test what "used" means in the sandbox.
- Subsidiary-specific features: once enabled for at least one subsidiary, they cannot be
  disabled on Enable Features (Oracle).
- Some features need a Terms of Service agreement and cannot be enabled or disabled through an
  SDF `features.xml` (Oracle lists Mail Merge, Web Services, Token-based Authentication, Custom
  Records, Advanced PDF/HTML Templates, SuiteFlow, Server SuiteScript, Custom Transactions, Custom
  Segments, Client SuiteScript and others). Enable those in the account by hand before deploying.
- SDF `features.xml` can enable features in the target account on deploy. Treat a deploy with a
  features file as an Enable Features change and run the same checklist.
- Production enablement does not follow a sandbox automatically, and a sandbox refresh copies
  production, so a feature only in the sandbox is lost on refresh.
- "Contact Customer Support" appears in Oracle's text for some reversals (Multi-Location
  Inventory after items are distributed). That is a case, not a self-service step.
- Never disable a feature to "reset" a problem in production.

## Output
- Feature, subtab, reversibility class with the Oracle page it comes from, dependencies and
  incompatibilities.
- Blast-radius list: scripts, forms, searches, integrations, imports checked, with results.
- Sandbox test table: step, expected, actual, PASS, FAIL or Not verified.
- The completed checklist, and a one-line recommendation: enable, enable later, or do not.

## Example
Request: "Turn on Multi-Location Inventory for the new warehouse."

Answer shape: Items & Inventory subtab; also needs Locations, Inventory, Advanced Shipping and
Advanced Receiving enabled. Oracle: after enabling and distributing items you cannot turn it off
without contacting Customer Support, and it creates system-generated Transfer Orders and Inventory
In Transit accounts. So it is effectively one-way once used. Blast radius: scripts that read
single `quantityonhand` on items, item search columns, integrations that push stock levels, inventory
adjustment CSV maps now needing a location. Sandbox plan: enable, adjust opening stock by location,
run sales order to fulfillment, check the inventory sync. Ask: "Approve production enablement in the
window agreed after the sandbox passes?"
