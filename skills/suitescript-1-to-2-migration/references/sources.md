# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- chapter_4752722762.html : SuiteScript 1.0 to SuiteScript 2.x API Map (parent)
- section_4752724744.html : API Map, Functions (nlapi)
- section_4752730521.html : API Map, Objects (nlobj)
- article_160098633600.html : SuiteScript 1.0 APIs Not Directly Mapped to a SuiteScript 2.x Module
- article_160098615298.html : Overview of the Differences Between SuiteScript 1.0 and SuiteScript 2.x (links to the three difference topics)
- article_82144604970.html : SuiteScript 1.0 and 2.1 Script Structure Differences
- article_41144604971.html : SuiteScript 1.0 and 2.1 API and Language Differences (reserved words log and util, enums, options objects, subrecords)
- article_160098628783.html : Differences Between SuiteScript 1.0 and SuiteScript 2.x Script Types
- article_51112557168.html : Processing and Installation script type differences (Scheduled, Mass Update, Bundle Installation)
- article_52112557168.html : UI and Record script type differences (User Event, Client, Suitelet, Portlet, Workflow Action)
- article_160098641577.html : Converting a SuiteScript 1.0 Script to a SuiteScript 2.x Script (steps, script type must match the record, API Version set to 2.1 on save)
- section_1524156901.html : SuiteScript 2.1 Standard and Dynamic Record Modes
- section_4273154686.html : Record.getValue(options) (Date object for date fields, array for multi-select)
- section_4273171484.html : Record.setCurrentSublistValue(options) (dynamic mode only)
- section_4273166777.html : Record.setSublistValue(options) (0-based line index)
- section_N3352288.html : Search Result Limits (1,000 and 4,000)
- section_4486596158.html : Search.runPaged(options) (page size 5 to 1,000, default 50, unique sort order, 5 units)
- section_457160888671.html, section_456010986327.html : ResultSet.each and ResultSet.getRange limits
- section_157072844224.html : SuiteScript 2.1 API Governance
- section_4243803203.html : error.create(options)
- section_4574548135.html : N/log Module (title 99 characters, details truncated at 3,999)
- section_158755248128.html : Differences Between SuiteScript 2.0 and SuiteScript 2.1 (runtime engine, behaviour change list, 2.1-only modules)
- article_0826084435.html : Transitioning from SuiteScript 2.0 to SuiteScript 2.1 (set @NApiVersion 2.1, optional account-level test)
- section_157960966997.html : Enabling SuiteScript 2.1 at the Account Level (the "Execute SuiteScript 2.0 Server Scripts as SuiteScript 2.1" preference)
- article_0827015351.html : Troubleshooting SuiteScript 2.1 Migration Issues (Execute As Version field, preference scope, runtime error causes)
- article_8161516336.html : SuiteScript 2.1 (standard version, 2028.2 release for updating 1.0 and 2.0/2.x scripts, client script restrictions, Scriptable Cart)
- article_0818030029.html : Updating Scripts Using the SuiteScript Agent Skill (listed by Oracle, not reviewed here)
- section_4460629231.html : beforeUninstall(params) (params.version, the version being uninstalled)

## Not verified

- Full row-level accuracy of the form, render, task and XML rows in `api-map.md`. They were condensed from long pages. Read the Oracle map for the exact method before relying on them.
- The RESTlet and client script entry point lists in `entry-point-map.md` are partly from general knowledge. Oracle's RESTlet and client script pages are the authority.
- Whether reverting a script record to a 1.0 file resets the SuiteScript API Version field. Oracle's page says it is set to 2.1 on save after the swap. Test the rollback in sandbox.
- Oracle's end-of-support dates for 1.0 and 2.0. The pages used state only the 2028.2 release for updating, not a support end date.
- Whether the 4,000-result figure for `ResultSet.each` is a per-call or total cap. Oracle's pages word it both ways. Use `runPaged` above 4,000.
- The Record.getValue, setCurrentSublistValue, setSublistValue, ResultSet.each, ResultSet.getRange and N/log pages were read through search excerpts, not in full.
