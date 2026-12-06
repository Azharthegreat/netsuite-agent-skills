# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- article_163040353694.html : Know When to Use SuiteFlow and SuiteScript
- subsect_163040404806.html : SuiteFlow vs. SuiteScript (what each is for, exclusive SuiteScript features)
- section_1540490044.html : SuiteFlow Best Practices (combine workflows, filter by context and event type, replace scheduled workflows, choose the context)
- chapter_4103088279.html : Workflow Administration (points to script type usage unit limits)
- section_4077993199.html : SuiteFlow Trigger Execution Model (trigger order, actions before transitions)
- section_4080797941.html : Workflow Initiation (event-based, schedule-based, SuiteScript, Initiate Workflow action)
- section_4460429314.html : SuiteScript 2.x Workflow Action Script Type (return value, sublists)
- section_1513354324.html : Sublist Action Groups (transaction records only, server triggers only, Set Field Value, Create Record, Send Email, Return User Error, per-line conditions)
- section_N2807069.html : Storing a Return Value from a Custom Action Script in a Workflow Field
- section_N3351480.html : Script Type Usage Unit Limits (Workflow Action 1,000 per state, User Event 1,000, Client 1,000, Scheduled 10,000)
- chapter_N3361671.html : Scheduled Script Best Practices (use Map/Reduce for multiple records, no yield in 2.1)
- section_4480364878.html : Map/Reduce Governance
- chapter_N3361453.html : User Event Script Best Practices (about 5 seconds, execution context filtering)
- section_1512409310.html : How User Event Scripts are Executed (no chaining)
- section_4387798404.html : SuiteScript 2.x Client Script Type (edit mode only)
- section_N355760.html and section_4676525683.html : CSV import preference
- section_157960811083.html : Execution Context Types (SOAP preference note)

## Not verified

- Workflow governance figures other than the Custom Action limit.
- Scheduled workflow throughput.
- Whether workflows initiated by a Custom Action save fire User Events.
- Whether Sublist Action Groups cover loops or totals across lines. Oracle's page lists only four actions with per-line conditions, so the skill sends anything beyond that to a Custom Action or a script.
