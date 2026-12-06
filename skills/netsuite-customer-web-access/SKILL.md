---
name: netsuite-customer-web-access
description: Grant or fix web store and Customer Center login access for a NetSuite customer or one of its contacts, from the parent customer's Access subtab, with the right role, website assignment and password method, and diagnose "customer cannot log in" cases. Use when a user says "give this customer web access", "contact cannot log in to the store", "Give Access is greyed out", "no Access subtab", "customer center login", or "reset a storefront customer's login".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Grant customer and contact web access

The pain: login access for a web store looks like a field on the contact, then silently does
nothing. The switch that matters lives on the parent customer's Access subtab, and a login also
depends on an email address, a role, a website assignment, an active record and a password method.
This skill walks those in order and tells you which statements are Oracle documented and which are field experience.

## When to use
- A B2C customer or a B2B company contact needs to log in to SuiteCommerce My Account or Customer Center.
- A user can not log in although "access was given".
- Creating a test customer for storefront verification (then use `suitecommerce-storefront-verify`).
- Not for employees, vendors or partners, and not for SSO or role design (see `netsuite-role-permission-audit`).

## Workflow
Every step that saves a record is a write to the account. Do it in a sandbox first and get the user's
yes before changing a production customer. Never grant access to an address you cannot tie to a known customer (Oracle warns about this).

1. Confirm the feature. Setup > Company > Setup Tasks > Enable Features > Web Presence subtab >
   Customer Access (Administrator only). If it is off, customer records have no Access subtab.
2. Confirm the role to assign. The standard role is Customer Center. Stores usually use a customized
   copy (Setup > Users/Roles > Manage Roles > Customize next to Customer Center, for example named
   Website Customer Center, with the website's subsidiary). Anyone holding the role can use the store. See `references/access-model.md`.
3. Open the parent customer: Lists > Relationships > Customers > Edit. Make sure the customer's
   Email field is filled in. For an individual customer the email is the login ID.
4. Open the Access subtab.
   - Individual customer: tick Give Access, pick the Role, and optionally Assigned Web Site.
   - Company customer, login for a person: on the same Access subtab find the contacts list and
     tick Access next to that contact. Each contact needs an email address. If the customer is new,
     save it first or the contacts may not appear. Oracle's SuiteCommerce page also describes assigning the role through the contact on this subtab.
5. Choose how the password is set, one of:
   - Notification: tick Send New Access Notification Email (contacts: Notify). The email carries a
     link for the user to set a password. The link expires after 24 hours by default (the
     administrator can change User Registration Link Expiration In Hours). The email never contains the password.
   - Manual: leave the notification box unticked, tick Manually Assign or Change Password (contacts:
     Manually Assign Password), enter and confirm a password of at least 8 characters. The NetSuite password policy is not applied to Customer Center users or website shoppers.
     Give the user the Customer Center Login URL (Setup > Company > Company Information). Never send the password by email or chat.
6. Save. After saving, the Access subtab shows a Log in as customer link for previewing the account with that role.
7. Test (see Test below), then report what was changed.

## Why contact-record-only access may not work
Oracle documents contact access only from the customer's Access subtab, through its contacts list.
A contact is a child of the customer for this purpose, and the role, password and website settings are
managed from the parent. Setting it from the contact record alone may therefore not take effect, but
I found no Oracle page that states this or explains why (not verified), so the rule is: grant access
from the parent customer's Access subtab, and verify in your account before promising anything else.
Also check that the contact is attached to the right company, has an email, and is active.

## Rules
- Role: one role per customer or contact entry. Lowering a permission on the role removes that My Account feature
  for everyone with the role (for example Generate Statements to None).
- Assigned Web Site (customer record, System Information subtab, also shown on Access): once set, login works only on that site.
  Empty means any site. A customer cannot be assigned to two sites. OneWorld: the customer's subsidiary must be online and linked to the website.
- Changing a customer's email can trigger a password prompt as if access were new (community report). Reset the password after an email change.
- Clearing Give Access revokes login. Saving a customer with Give Access cleared makes the login unusable, which looks like "the customer was deactivated".
- A person who registers on two websites becomes two customer records. The Detect Duplicate Customer Email feature helps find them.
- To fully retire someone who is also a vendor, partner or employee, revoke access and inactivate those records too.
- Do not send credentials in tickets, chat, screenshots or logs. For tests use a dedicated test customer.
- Bulk grants through CSV import exist (Oracle topic "Use CSV Import to Provide Access to Multiple Customers"). It was not read for this skill; stop and ask before any bulk change.

## Test
1. On the customer, click Log in as customer and confirm the role shows the expected Customer Center pages.
2. On the real storefront, in a clean browser session, log in with the email and the password you set. Use the site named in Assigned Web Site.
3. Confirm the session: a log out control is visible and My Account loads without returning to the login page.
4. Log in once as a different contact of the same company to confirm each contact has its own login.
5. If it fails, walk `references/access-troubleshooting.md` top to bottom and stop at the first mismatch.

## Output
- The exact path used per step, and the record fields changed (name the customer by placeholder or the user's own label, never invent ids).
- What was documented by Oracle and what is field experience, using the markers in the troubleshooting table.
- A test result and anything not verified.

## Example
Request: "Our buyer at a business customer cannot log in to the store."
Answer shape: check Customer Access enabled; open the parent company customer; Access subtab: the
buyer's contact has no tick, no email typo found, role blank; ask permission, then tick Access, set
the Website Customer Center role, use notification email, save; Log in as customer preview; then a
clean-session storefront login on the assigned website; report that the password link expires in 24 hours.
