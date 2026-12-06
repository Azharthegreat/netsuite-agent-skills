# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- article_5143710889.html : Formulas in Searches (variables, 1,000 character limit context, aggregate rule, Formula (Text) versus (HTML))
- section_N2833020.html : SQL Expressions (supported functions, syntax and examples, CASE, DECODE, NULLIF, analytic functions)
- section_N661334.html : Using a Formula in Search Results (formula types, samples, 1,000 character limit)
- section_N661053.html : Using a Formula in Search Criteria (Date, Numeric, Text only, Quantity and integer notes)
- section_N660895.html : Using a Custom Formula Field in a Search (Store Value)
- section_N2832369.html : Creating Formula Fields (error messages Field Not Found and Invalid Formula)
- bridgehead_N2832533.html : Referencing Related Records in Formula Fields (`{field.field}` and search joins)
- bridgehead_N663183.html : Using Joined Search Field Values (`{vendor.creditlimit}`)
- bridgehead_N663130.html : Referencing Field IDs (`{field_name.ID}`)
- bridgehead_N663159.html : Avoiding Divide By Zero Errors (NULLIF)
- bridgehead_N663440.html : Comparing Summed Amounts Across Two Fiscal Years for Transactions (DECODE with Sum)
- bridgehead_N663290.html : Displaying the Percentage Variance between Custom Record Values
- section_N662868.html : Search Formula Examples and Tips (index, use internal IDs)
- section_4054298146.html : Using Formula Tags in Search Results (`{usercurrency}` and the other tags)
- article_0403035152.html : Evaluating Code in Saved Searches Using Formula(HTML) Fields (feature, permission, affected searches list)

Oracle Database documentation:

- https://docs.oracle.com/en/database/oracle/oracle-database/19/sqlrf/Analytic-Functions.html : Analytic Functions ("analytic functions can appear only in the select list or ORDER BY clause", the reason recipe 35 is a results column, not criteria)

Community (Oracle NetSuite community, not Help Center), read through search summaries only:

- SQL Essentials: why RANK and DENSE_RANK can't be used in saved search criteria (community.oracle.com/netsuite/english/discussion/4512267)
- SuiteTip: avoid invalid expression error by using the correct formula field type
- Threads on CASE WHEN with SUM giving "Invalid Expression" (aggregate and non-aggregate mixing)

## Not verified

- No recipe was run in a live account. Field IDs (`salesrep`, `duedate`, `quantitybilled`, `hiredate` and others) are common ones and must be checked against the search type.
- LISTAGG: not on Oracle's supported function list. Its behaviour in saved searches is unconfirmed.
- Which Summary Type to pair with a formula that contains aggregate functions. Oracle's rule on mixing is documented, the pairing is not.
- The `KEEP (DENSE_RANK LAST ...)` pattern with a summary search. Oracle lists KEEP but shows no full example.
- The release in which Formula (Text) HTML stopped rendering. Search summaries mention 2023.2: not checked on an Oracle page.
- The behaviour of Formula (HTML) in exports, PDF and scheduled email (community reports only).
- Whether `{status}` returns display text or an ID on a given search type. Oracle only says labels can change with language.
- The two community pages for the SuiteTip and formula error threads could not be fetched in full.
