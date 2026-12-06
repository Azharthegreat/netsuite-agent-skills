# "The customer cannot log in": check in this order

Stop at the first mismatch. Markers: [Oracle], [community], [third-party], [inference], [not verified].

| # | Check | Fix | Source |
|---|---|---|---|
| 1 | Customer Access feature enabled (Access subtab exists) | Administrator enables it under Enable Features, Web Presence | [Oracle] |
| 2 | Email present on the customer or contact and typed correctly | Correct it, then reset the password | [Oracle] |
| 3 | Give Access ticked (individual) or Access ticked on the contact row | Tick and save. A saved record with Give Access cleared reads as deactivated | [Oracle], [community] |
| 4 | Role selected and the role is active | Pick Customer Center or the website copy. If the role is inactive, recreate or reactivate it | [Oracle], [third-party] |
| 5 | Customer and contact records not inactive | Clear the Inactive box. An inactive record gives a "access disabled" style message | [third-party] |
| 6 | Assigned Web Site matches the site being used | Empty it for multi-site login, or use the assigned site | [Oracle] |
| 7 | OneWorld: customer's subsidiary is online and tied to the website | Mark the subsidiary online, link it to the website | [Oracle], [third-party] |
| 8 | Password set: notification link used within 24 hours, or manual password set | Send a new notification email, or set a manual password | [Oracle] |
| 9 | Email recently changed on a customer that already had access | Set a new password; the change can prompt for one as if access were new | [community] |
| 10 | Same email on another customer or contact (duplicates) | Search customers and contacts for the address; merge or change one. Website customer email duplicate detection can list them | [Oracle] feature, [community] symptom |
| 11 | Wrong domain or site: customer registered elsewhere | Test on the assigned site | [Oracle] |
| 12 | Password expired after long inactivity | Use forgot password | [third-party] |
| 13 | 2FA, CAPTCHA, maintenance page on the storefront login | Not a NetSuite access problem; test a customer without them or ask the site owner | [inference] |

## Messages
- "Invalid login attempt" or "invalid email or password": a mismatch in 2, 3, 8 or 9 is most likely.
  [not verified] Exact text differs by release and theme.
- A duplicate-email error when saving access: no Oracle page with the exact wording was found. Treat
  it as check 10 and search all customers and contacts for that address. [not verified]
- No Access subtab: check 1. Or the customer form hides it; open the record with the standard form. [inference]
- Log in as customer link missing after save: reported in community threads without a resolution. [community, not verified]

## Contact logins
- Grant from the parent customer's Access subtab. Save the new customer first if contacts do not list. [Oracle]
- Large contact lists: one community admin reported timeouts when saving many contact access changes at once. Do small batches. [community]
- Merged web leads: one community report says to clear access, save, then re-tick it with a new password. [community]

## When to stop and escalate
Open a NetSuite support case with the exact steps, the time of attempt and the account type (production or sandbox) if
checks 1 to 12 all pass. Do not share passwords in the case.
