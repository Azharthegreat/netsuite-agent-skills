# How the record was saved: what runs

Sources are Oracle Help Center pages listed in `sources.md`. Where Oracle does not state a behaviour it is marked.

| Save path | Execution context (Oracle name) | User Event runs? | What to check |
|---|---|---|---|
| User creates or edits in the UI | User Interface | Yes: `create`, `edit` | Deployment status, audience, Applies To |
| User changes a field inline (list or record view) | User Interface | `xedit`: `beforeSubmit` and `afterSubmit` get only the edited fields | Event Type on deployment includes Xedit, or is blank. Code must not assume the full record |
| Mass update (UI) | Custom Mass Update | Context must be selected | Context Filtering |
| CSV import | CSV Import | Only if "Run Server SuiteScript and Trigger Workflows" is on for that import | Setup > Import/Export > CSV Import Preferences sets the company default; the import can override it; admins can restrict which roles may change it |
| SOAP web services | SOAP Web Services | Only if the Disable Server SuiteScript and Workflow Triggers preference is off | Setup > Integration > SOAP Web Services Preferences. A request-level `runServerSuiteScriptAndTriggerWorkflows` header overrides the company preference, and setting it needs a high permission level (Oracle: otherwise `INSUFFICIENT_PERMISSION`) |
| REST web services | REST Web Services | Context must be selected | Context Filtering. Oracle's context list names this context; preference names for REST were not found |
| Scheduled script saves a record | Scheduled Script | Yes | Context Filtering must include it |
| Map/Reduce saves a record | Map/Reduce | Yes. Oracle says User Events triggered by a Map/Reduce script do not count toward its limits | Context Filtering |
| Suitelet or portlet saves a record | Suitelet, Portlet | Yes (Oracle names Suitelets, portlets, scheduled scripts) | Context Filtering |
| User Event saves another record | User Event Script | No. Oracle: User Event scripts cannot be triggered by other User Event scripts or by workflows with Context User Event Script | Move shared logic into a module both call. Use a scheduled or Map/Reduce follow-up if the second record needs its own User Event |
| `record.submitFields` from a script | context of the calling script | Not stated on Oracle's submitFields page. Oracle defines `xedit` as inline edit; community reports say submitFields behaves like one | Verify with the probe. Do not rely on fields outside the submitted ones |
| Workflow Custom Action saves a record | Workflow | Not stated in the pages used. Verify with the probe | |
| Webstore checkout | Web Store | Context is excluded by default | Select Web Store on Context Filtering; async `afterSubmit` works only here |
| Inbound email case capture creating a Message | Email Capture | Only `beforeLoad` and `afterSubmit` | `beforeSubmit` never runs |

## Event types seen by `beforeSubmit` / `afterSubmit`

Oracle lists: `create`, `edit`, `xedit`, `delete`, `approve`, `cancel`, `reject`, `pack`, `ship`, `markcomplete`, `reassign`, `editforecast` (beforeSubmit), plus `dropship`, `specialorder`, `orderitems`, `paybills` (afterSubmit). Some apply only to certain record types. `context.UserEventType` also holds `COPY`, `VIEW`, `EMAIL`, `QUICKVIEW`, `TRANSFORM`, `PRINT`, `CHANGEPASSWORD` and others used by `beforeLoad`.

## Client script side

- Runs only in the browser, only in edit mode. CSV, web services and server scripts never run it.
- Form-level scripts are attached on the form's Custom Code subtab. Record-level deployments have Applies To, Status, Audience, Event Type and Context Filtering like a User Event.
- A form-attached script ignores `log.*`. Use `console.log`.
- After changing a form-level script file, hard refresh (Ctrl+Refresh) to clear the browser cache. Oracle gives this advice for testing.
