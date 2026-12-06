# Feature change checklist

Account: TSTDRV1234567 (production or sandbox name here)  
Feature (exact label and subtab):  
Requested by / reason:  
Date and window:  

## 1. Reversibility
- [ ] Class: reversible / reversible with conditions / irreversible / unknown
- [ ] Oracle page and quote:
- [ ] Conditions to turn it off again (records, periods, transactions):
- [ ] Customer Support needed to reverse: yes / no / unknown ("verify in your account")
- [ ] Written approval for an irreversible change from: (name placeholder)

## 2. Dependencies
- [ ] Must be on first:
- [ ] Incompatible with (currently on?):
- [ ] SDF `features.xml` involved: yes / no
- [ ] Feature needs Terms of Service acceptance (cannot be set by SDF): yes / no

## 3. Blast radius (from references/blast-radius.md)
| Area | Checked how | Finding | Owner |
|---|---|---|---|
| Custom forms | | | |
| Scripts and workflows | | | |
| Saved searches, reports, Workbooks | | | |
| Integrations and payload maps | | | |
| CSV import maps | | | |
| Roles and permissions | | | |

## 4. Sandbox test
- [ ] Sandbox and date of last refresh:
- [ ] Feature enabled in sandbox by:

| Test | Expected | Actual | PASS / FAIL / Not verified |
|---|---|---|---|
| Order to cash | | | |
| Procure to pay | | | |
| Period close step | | | |
| Each integration | | | |
| Each affected script | | | |

## 5. Production
- [ ] Count of existing records affected:
- [ ] Users told, support cover arranged
- [ ] User said yes to production enablement (name, date)
- [ ] Enabled by, date, time, subtab
- [ ] Smoke tests after enablement, script error log checked after one hour

## 6. Not verified
List anything untested and why.
