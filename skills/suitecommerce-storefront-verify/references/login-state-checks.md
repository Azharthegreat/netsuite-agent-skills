# Confirming a storefront session is logged in

Run these in order. All must pass before any case counts as "verified while logged in".

| Check | How | Why it can mislead |
|---|---|---|
| Left the login page | After submit, wait for the URL to stop matching the login path | A failed login can keep the URL, but a redirect can also land on a "login required" page |
| Logged-in control visible | A log out or sign out link or menu item is visible | Wording and placement differ per theme; set `STORE_LOGGED_IN_SELECTOR` |
| Account page stays | Open the My Account path; the URL must not change to the login page | A cached page can look logged in; the account page needs a real session |
| Guest control absent | The log in or register link is not visible in the header | Some themes show both in menus; use only if your theme hides it |

## Common reasons the login check fails
- The customer has no web access, the record is inactive, or the Assigned Web Site does not match this
  site. See the `netsuite-customer-web-access` skill.
- Wrong domain: the customer is assigned to a different website, so login works on one domain only.
- A first-time or reset password flow shows a "change password" page instead of the store.
- The site is in a maintenance or password-protected state.
- Two-factor or CAPTCHA on the form. Do not bypass these. Ask the user for a test customer without them, or stop.

## Page globals and APIs
- Extension code can call `container.getComponent('UserProfile')` then `getUserProfile()`, which returns
  a promise with read-only visitor data (the amount of data depends on whether the visitor is logged in).
  Field names were not verified here; read the Extensibility API reference for your release.
- `SC.ENVIRONMENT.siteSettings.is_logged_in` and `SC.ENVIRONMENT.PROFILE` are used in older SCA code. A
  community thread reports `is_logged_in` being false for a logged-in user in one release and `PROFILE`
  being empty until a later load. Do not make them the only proof.

## Selector overrides
Set these environment variables when the defaults do not match your theme:
`STORE_EMAIL_SELECTOR`, `STORE_PASSWORD_SELECTOR`, `STORE_SUBMIT_SELECTOR`, `STORE_LOGGED_IN_SELECTOR`
(CSS selectors). Defaults use accessible names and are best-effort.
