# How web access fits together

Markers: [Oracle] stated on an Oracle Help Center page, [community] Oracle community post,
[third-party] partner blog, [inference] reasoning not confirmed by a source.

## Pieces
| Piece | Where | Notes |
|---|---|---|
| Customer Access feature | Setup > Company > Setup Tasks > Enable Features > Web Presence | [Oracle] Administrator only. Off means no Access subtab on customers |
| Email | Customer or contact Email field | [Oracle] The login ID. Required |
| Give Access | Customer > Access subtab | [Oracle] Must be ticked to log in. Clear it to revoke |
| Contact Access | Customer > Access subtab, contacts list | [Oracle] Tick Access per contact. Contact needs an email. New customer may need saving first |
| Role | Access subtab Role field | [Oracle] Customer Center, or a customized copy. One role per customer |
| Assigned Web Site | Customer > System Information subtab | [Oracle] Restricts login to that site. Empty means any site. Not more than one site |
| Subsidiary online (OneWorld) | Subsidiary record | [Oracle] Must be online and tied to the website, else login fails |
| Password | Notification email link or manual | [Oracle] Link expires after 24 hours by default (User Registration Link Expiration In Hours) |
| Default role for new customers | Setup > Company > General Preferences | [Oracle] Use your website Customer Center role so self-registered customers get My Account |
| Assign New Customers to this Web Site | Website record, Shopping subtab | [Oracle] Applies to new customers only |
| Customer Center login URL | Setup > Company > Company Information, Customer Center Login | [Oracle] For manual-password users |
| Email template | Setup > Company > System Email Templates > Standard Customer Center Access Email | [Oracle] Customizable |

## Website Customer Center role
[Oracle] Setup > Users/Roles > Manage Roles > Customize next to Customer Center. Name it, pick the
subsidiary of the website, then adjust Level on the Transactions, Lists and Setup subtabs and set Preferred
forms on the Forms subtab. Standard levels that drive My Account: Estimate View, Generate Statements Create,
Invoice View, Return Authorization Create, Sales Order Edit, Issues View, Cases Edit. Lower a level to remove a feature.
Pending invoices are hidden in My Account if Approval Routing is on. Files show only on records the role can access or files marked Company-Wide Usage or Available Without Login.

## Contacts and the parent customer
- [Oracle] Contact logins are created from the customer's Access subtab.
- [Oracle] For company customers the SuiteCommerce page assigns the role through a contact on that subtab.
- [inference] The parent customer owns the contact's access row, which is why a contact can look configured but not log in
  when the contact is on the wrong company, inactive or has no email.
- [not verified] Whether the contact record itself exposes the same access fields in every account configuration.

## Passwords
- [Oracle] Notification email carries a link, never the password. Manual path sets it in the Access subtab and needs the login URL given separately.
- [Oracle] The NetSuite password policy is not applied to users with a Customer Center role or to customers who register on the website; the minimum length for Customer Center roles is eight characters (Oracle "Password Settings That Can Be Modified", section_1534873888). The Password Expiration in Days setting is not affected by that policy; verify expiry behaviour in your account.
- [third-party] Web store passwords can expire for customers who have not logged in for three years; the customer uses the forgot-password flow. Verify in your account.
