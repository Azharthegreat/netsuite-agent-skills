# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_1501860247.html : Entering Name and Display Settings (Name 40 characters, Include Name Field, Show ID, owner options)
- section_1501860092.html : Specifying Permission and UI Settings (Access Type, Allow UI Access side effects, Allow Mobile Access)
- section_1501859705.html : Defining Search and Edit Settings (Allow Quick Search, Allow Quick Add, Enable Inline Editing, Optimistic Locking, Include in Search Menu)
- section_1501859968.html : Configuring File and Child Record Settings (Records are Ordered, Show Remove Link, Allow Child Record Editing, Allow Delete, 10,000 line limit)
- bridgehead_N2879432.html : Define the Permission Model for a Custom Record Type (three models, defaults, owner exception, external levels)
- subsect_0816050536.html : Changes to 'No Permission Required' Access on Custom Record Types
- section_N2878042.html : Numbering Custom Record Types (settings, limits, Name versus ID criterion)
- section_N2885788.html : Parent-Child Record Relationships (parent saved first, transformation limitation)
- section_N2878340.html : Adding Fields to Custom Record Types (Fields subtab after save, cseg fields)
- article_162428958352.html : Conventions for Naming Custom Objects (prefixes and character limits, Change ID)
- section_N2852109.html : Custom Lists (1,000 value guidance, 25,000 import limit)
- section_1526908548.html : Custom Record Types as XML Definitions (element list and sample)
- SDFxml_372451363.html : customrecordtype element reference (defaults, manifest features, scriptid up to 40)
- section_4731157695.html : Custom Record Type Object Permissions (permittedlevel, restriction)
- section_1530728133.html : Custom Record Type Object Custom Fields (isparent, parentsubtab, rolerestrict, record ids)
- subsect_1537555588.html : SDF Custom Object File Structure (file naming rules)

## Not verified

- Whether the `customrecord` prefix counts toward the 28 character limit. The naming table says 28 and the SDF reference says 40.
- The pairing of `externalrolepermissionlevel` and `publicpermissionlevel` with External Roles Access and Unauthenticated Users Access. Inferred from names.
- The pairing of `enabledle`, `allowinlineediting`, `allowinlinedeleting`, `allowinlinedetaching`, `enablekeywords` with their UI labels. Inferred.
- The "must have full access for all users" message when saving a Record is Parent field. Reported in Oracle community threads, not in an Oracle documentation page read here.
- Whether custom record permissions restrict search access to the data, and the exact behaviour when a record type is tied to a custom segment (reported: the Permissions subtab is not available and permissions are set on the segment). Verify in your account.
- `parentsubtab` values for a custom parent record.
- Any element not shown in Oracle's sample XML.
