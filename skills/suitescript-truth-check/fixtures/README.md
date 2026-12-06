# Fixtures

Two small samples to try the checker on. Run the commands from the skill folder.

## agent_written: a small SDF project with the usual agent mistakes

```
python -B scripts/ss_check.py fixtures/agent_written --out truth-check-out
```

Expected: exit code 2, 11 invalid, 1 unverified. `fixtures/expected/` holds the report this command
produces (`TRUTH-CHECK.md` and `findings.json`), so you can read the output before running anything.

| File | What is wrong | Rule |
|---|---|---|
| `src/FileCabinet/SuiteScripts/ue_set_memo.js` | `@NApiVersion 2.0` with arrow functions and `const` | ST008 |
| | Three dependencies, two parameters, and `currentRecord` is used without being bound | ST009 |
| | `N/currentRecord` loaded in a User Event | ST004 |
| | `record.loadRecord(...)`, which does not exist | ST002 |
| | `search.Operator.EQUALS`, which does not exist | ST003 |
| | `record.Type.SALESORDER`: the listed value is `SALES_ORDER` | ST003 |
| | `order.setFieldValue(...)` on a record from `record.load` | ST010 |
| | Entry point `beforeSave` (real name `beforeSubmit`), and no allowed entry point returned | ST005 |
| | `order.getSublistLineCount(...)`: reported as unverified, closest `Record.getLineCount`. Look it up before changing it | ST010 |
| `src/Objects/customscript_ue_set_memo.xml` | `scriptfile` is `[/SuiteScripts/UE_Set_Memo.js]`, the file is `ue_set_memo.js` | ST012 |

All names, ids and field ids in the fixture are made up for the example.

## valid: a User Event that passes

```
python -B scripts/ss_check.py fixtures/valid
```

Expected: exit code 0, nothing invalid, nothing unverified. The file has wrong names inside a comment
and a string on purpose, to show that those are ignored.
