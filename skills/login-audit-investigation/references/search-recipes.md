# Login Audit Trail search recipes

Menu: Setup > Users/Roles > View Login Audit Trail (some Help Center pages write it as Setup >
Users/Roles > User Management > View Login Audit Trail: use the path your account shows). The page
also opens from Reports > New Search. Simple search for quick looks, Use Advanced Search for
columns, formulas, sorting and grouping. Create Saved Search turns the current filters into a
saved search. Export saves a .csv.

Oracle lists these Criteria fields for advanced search: Date, Formulas, IP Address, Role, User,
Employee fields, Role fields, and Customer, Partner or Vendor fields in some cases. Results
fields: Date, Email Address, Formulas, IP Address, Request URI, Role, Security Challenge, Status,
User, User Agent, Employee fields, Role fields, the token-based fields (Detail, Token-based Access
Token Name, Token-based Application Name) and Customer, Partner or Vendor fields in some cases.
Field labels differ slightly by account: read the dropdowns.

## Recipe 1: all failures in a window
Criteria: Date within last 7 days (or a custom range), Status is Failure.
Results: Date, User, Email Address, Role, IP Address, User Agent, Request URI, Detail.
Sort: Date descending.
Read: Detail first for integration failures. A wrong 2FA code is also a Failure (Oracle).

## Recipe 2: failures per user (who is being hit)
Same criteria. Results with summary types: User (Group), Count of Date, Min of Date, Max of Date.
Run Recipe 3 for the addresses.
Sort: count descending.
Read: one user with 5 or more in an hour is a lockout candidate (five consecutive wrong
passwords lock a user per Oracle). Many users with 1 or 2 each from one IP is password spraying.

## Recipe 3: failures per IP address
Results: IP Address (Group), Count of Date, Count of distinct User (use a Formula (Numeric)
column or add User as Group in a second pass), Min and Max of Date.
Read: one IP, many users: spraying or a shared office or VPN address. Compare with the
company's known egress addresses and with your IP Address Rules, if used.

## Recipe 4: failure then success
Criteria: Date range, no Status filter (Either).
Results: Date, User, IP Address, Status, Detail, sorted by User then Date.
Read: a run of Failure rows followed by Success from the same IP, outside normal hours, is the
pattern to escalate. Remove logout rows (Detail ExplicitLogout, RoleSwitchLogout,
SAMLIdPInitiatedLogout) so they do not look like logins.

## Recipe 5: new IP for a user
Criteria: User is the person, Date within last 90 days, Status is Success.
Results: IP Address (Group), Count of Date, Min of Date, Max of Date.
Read: an address whose first and last time are both recent and whose count is 1 or 2.
Geolocation is not in NetSuite: use the address only as a lead and look it up outside, taking care
what you send out (see Privacy below).

## Recipe 6: off-hours logins
Add a Formula (Text) column that extracts the hour from the Date field, for example
`TO_CHAR({date}, 'HH24')`, and group by it. Verify the formula and the field id in your account;
the Date column is a date and time value, shown in the user's time zone setting.
Read: logins at hours a person never works. Weigh time zone and shifts before concluding.

## Recipe 7: roles in use
Criteria: Status is Success, Date range. Results: Role (Group), User (Group), Count.
Read: an administrator-level role used by someone who normally uses a narrow role, or a role
that nobody should be using. Cross-check with Setup > Users/Roles > Manage Roles.

## Recipe 8: integrations and tokens
Criteria: Token-based Application Name is not empty (or Request URI contains `restlet.nl`,
`wslogin.nl`, as in Oracle's Request URI examples), Date range.
Results: Token-based Application Name, Token-based Access Token Name, User, Role, IP Address,
Status, Detail, Count.
Read: failures by application show which integration broke and why (Detail names in
`detail-messages.md`). Success from an application nobody recognises means an unknown token or
integration record: list under Setup > Users/Roles > User Management > Access Tokens and Setup >
Integration > Manage Integrations.

## Recipe 9: dormant accounts (access review)
Run Recipe 7 for 90 days, then compare with the active employee list. Users with Give Access and
no successful login in the window are candidates for review. Do not disable from this list
alone.

## Saved searches and alerts
Oracle's overview says saved searches on the trail support audiences and emailed results. If
you want a standing alert (for example more than N failures per user per day), build it as a
saved search with the summary filter and test the email in a sandbox. Whether a scheduled email
is available for this search type was not confirmed: verify in your account. An alert is a
persistent configuration in the account: ask before creating it.

## Privacy
- The trail holds names, email addresses and IP addresses. Limit who holds the View Login Audit
  Trail permission and who can see saved searches on it (audiences).
- Do not upload an export to a public service or a general-purpose AI chat. If a review needs
  help from outside, hash or drop the email column and generalise IPs first, and only with the
  user's approval.
- The Login Notification feature (Setup > Company > Enable Features, Company subtab, Access
  section, then Company Information) shows a message every user must acknowledge at login, and
  the acknowledgment is recorded in the trail. A policy notice there supports monitoring
  transparency: confirm wording with HR or legal.
- Keep exports only as long as the case needs. Retention of the trail itself is not stated on the
  Oracle pages read.
