# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_N3433806.html : External IDs Overview (SOAP: unsupported record types, uniqueness, case, single owner, SuiteScript note, upsert)
- section_N3436356.html : Shared Internal and External IDs (record groups, uniqueness across a group)
- section_N3432681.html : Using Internal IDs, External IDs, and References (record type plus ID, internal IDs never reused, case-insensitive, RecordRef internalId wins)
- section_156334828635.html : Using External IDs (REST: eid prefix, allowed characters, pipe workaround, subresources)
- section_156335203191.html : Using the Upsert Operation (REST PUT with eid in URL)
- article_0127092747.html : Batch Operations (100 records, async, PUT upsert by external ID only, internal ID precedence)
- section_N349594.html : Select Reference Types (CSV: External ID, Internal ID, Name, Script ID, when each is preferred)
- section_N345294.html : Choose Data Handling for Import (Update versus Add or Update)

## Not verified

- Whether an external ID can be reused after the record that held it is deleted. Not stated in the pages read.
- Maximum length of an external ID. Not stated in the pages read.
- Whether SuiteScript can set and search `externalid` on each record type. Oracle's pages disagree.
- Whether custom record instances accept External ID in CSV import and REST in your account. A search summary of an Oracle page says custom record instances can use it as a key when enabled, while the Select Reference Types page says custom records do not support External IDs as reference types.
- The exact error text for a duplicate or colliding external ID. Not documented on the pages read.
- The error `INVALID_RCRD_TYPE` on SOAP upsert for an unsupported type. Seen in a search summary only.
- The community explanation for the CSV error "Could not find record with External ID". Not from Oracle documentation.
- REST batch limits in your account (SuiteCloud Plus and governance).
