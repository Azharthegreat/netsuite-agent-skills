# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_N418118.html : Journal Entry Import and Intercompany Journal Entry Import (import path, 10,000 line limit, Multi-Book fields)
- section_1534489651.html : Journal Entry CSV Files (identifier, one row per line, 2 and 4 line minimums, sublist names, intercompany example)
- section_1534492479.html : Journal Entry and Intercompany Journal Entry Header Fields Table
- section_1534492737.html : Journal Entry and Intercompany Journal Entry Line-Level Fields Table
- section_1534489954.html : Journal Entry Import Supported Fields
- section_1534489333.html : Permissions for Importing Journal Entries with the Import Assistant (read through a search summary only)
- section_N433632.html : Single Journal Entry Import (permissions, short names, defaults for Date and Entry No.)
- section_1534490251.html : Using Journal Entry Import for Updates (line sublist not keyed, Overwrite Sublists, payment application warning)
- section_3866066117.html : Importing a Statistical Journal Entry
- section_4570029068.html : Journal Entry Import Errors
- section_4570011199.html : General Transaction Import Errors
- section_N1471271.html : Journal Entry Approval Overview (Require Approvals preference, Approval Routing, reversals, periods)
- section_N1471552.html : Reversing Journal Entries (Reversal Date, Defer Entry)
- chapter_N3924743.html : CSV Import FAQ (25,000 record limit, read through a search summary only)

Community post, not Oracle documentation: community.oracle.com discussion 4512008, about journal line sublists becoming keyed in 2026.1.

## Not verified
- Which date format the CSV Import Assistant expects. Oracle says "preferred date format" only.
- What a blank Posting Period does on import.
- Whether Defer Entry and Reversal Date behave on import exactly as in the UI.
- Whether the Journal Entry - Line sublist is keyed in your release (the Updates page says no; a community post says 2026.1 changes it).
- The 25,000 record cap and the permission list for the Import Assistant were read through search summaries, not the page body.
- Whether statistical journals must balance. The checker does not test them.
