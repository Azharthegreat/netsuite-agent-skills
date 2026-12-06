# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/), read in full unless noted:

- chapter_N1445226.html : Accounting Period Management (permissions, rules, sub-topic list)
- section_N1445839.html : Manage Accounting Periods Page (columns, Allow Non-G/L Changes)
- section_N1446470.html : Setting Up Accounting Periods (single periods, naming, orphan adjustment periods)
- section_N1451780.html : Locking and Releasing Accounting Periods (lock modules, menu path)
- section_N1457300.html : Releasing locks on period transactions (effects, permissions, closed-period limit)
- section_N1452163.html : Locking Accounting Periods in NetSuite OneWorld
- section_N1451349.html : Rules for Future Accounting Periods (period window, locking rules)
- section_N1451595.html : Setting the Enable Accounting Period Window Preference
- section_N1452509.html : Accounting Period Close (closing, permissions, Quick Close)
- section_N1457543.html : Reopening a Closed Period
- section_N1457773.html : Year-End Closing
- section_N1452887.html : Non-Posting Transactions in Locked and Closed Periods
- section_4334084139.html : Transaction Edits in Closed, Locked Accounting Periods (Multi-Book cases)
- section_164201094029.html : Process Transactions for Locked Posting Period (payment processing, Override Period Restrictions steps)
- section_N1385293.html : General Accounting Preferences (Allow Transaction Date Outside of Posting Period), search result only
- section_N1455781.html : Using the Period Close Checklist

Community discussion threads on community.oracle.com about import period errors (search results only, not Oracle documentation). Used only for the two error phrases marked "community" in `period-errors.md`. No thread was read in full.

## Not verified

- Exact transaction types each lock module (A/R, A/P, Payroll, All) blocks. The page read says only that locking prevents GL-impacting posting.
- Exact error message text for locked-period and closed-period saves in the UI and in imports. Only community-reported strings are given and are marked.
- Whether Allow Non-G/L Changes lets non-GL edits through in a closed period. Oracle's pages word it differently.
- Whether a role without Allow Non G/L Changes can add non-posting transactions to a closed period.
- Whether locking a parent subsidiary locks its children in OneWorld.
- Which role a scheduled script or Map/Reduce uses for period checks. Assumed to be the deployment's Execute As Role, verify in your account.
- Accounting Period Setup details such as Set Up Full Year steps and fiscal calendars (not read).
- Rules for Year-End Closing with GL Audit Numbering, Period End Journals and Multi-Book.
- Quick Close reopen. Not described on the pages read.
