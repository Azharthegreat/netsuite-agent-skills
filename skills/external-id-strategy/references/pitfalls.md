# External ID pitfalls

| Pitfall | What happens | What to do |
|---|---|---|
| Same key on two record types in one group | The second write is rejected or matches the wrong record | Type prefix in the format, see `record-groups.md` |
| Case differences | `ABC` and `abc` are one key | Generate IDs in one case, treat the key as case-insensitive in your own database too |
| Pipe in the value | REST reads it as a multi-select delimiter | Avoid it. For existing ones use `?q=externalId IS "<value>"` |
| Two tools write the field (CSV and SOAP, or two integrations) | They overwrite each other | One writer per record type |
| Both IDs sent in an update | The internal ID is used and the external ID is ignored (SOAP). In REST batch the internal ID takes precedence | Send one |
| Using email or name as the key | Changes when the person changes it, causes a second record | Use the source system's primary key |
| Loading a child before its parent | Reference fails | Load parents first. Sequential batch mode |
| Retrying a failed create | Without a key you create a duplicate. With the key you upsert safely | Always send the key |
| Reusing a key after a delete | Oracle's pages read do not state what happens | Test in sandbox. Prefer never reusing keys |
| Assuming internal ID order is creation order | Wrong. Gaps are normal and groups interleave | Use Date Created or Date Modified |
| Hidden field | Nobody can see the key on the record | Add a saved search column or a custom display field |
| Unsupported record type | Upsert fails | Check the unsupported list in the skill |
| Inactive or deleted target | Reference to an external ID of a missing record fails the row | Check existence first, load missing parents |

## Migration pattern
1. Freeze the format and write it down.
2. Load reference data and parents (subsidiaries, items, customers) with external IDs.
3. Load transactions that reference them by external ID.
4. Keep the source-to-NetSuite key table (source key, external ID, internal ID) as the migration record. Export internal IDs after each load.
5. Rerun the same files in sandbox to prove the load is repeatable: row counts must not change on the second run.
6. In production, run a small batch first and ask the user before the full load.
