# Verifying a storefront change as a logged-in test customer

Administrators and anonymous visitors see different pages from logged-in customers: price
levels, tax, shipping, saved addresses, order history, restricted items and customer-specific
content all depend on the customer record. A storefront fix tested as an administrator, or only
as a guest, has not been tested.

## Prepare a test customer (sandbox only)
1. Confirm sandbox email routing is safe first (`netsuite-sandbox-refresh-checklist`). Do this
   before any customer access email can be generated.
2. Create a customer record that exists only for testing, with an obviously fake name and an email
   address you control (example: `qa-customer-1@example.com`). Do not reuse a real customer.
3. On the customer's Access subtab (it appears when customer access is enabled in Setup >
   Company > Enable Features, Web Presence), tick Give Access, assign the password manually, and
   leave "Send New Access Notification Email" unticked. Choose the role that real customers have
   (Oracle: one role per customer, usually Customer Center or your customised copy). Password
   rules: at least eight characters. Do not paste the password in tickets; keep it in the
   team's password manager.
4. Set the attributes your change depends on: price level, currency, subsidiary, tax
   registration, category or item restrictions, payment terms. One test customer per variant you
   need, named for what it tests (`qa-customer-eur`, `qa-customer-taxexempt`).
5. After a sandbox refresh, assign the customer role again: Customer Center role assignments for
   customer users are not copied.

## Run the checks
For each table row:
1. Use a private window (no old cache and no admin session in the same browser profile).
2. Open the sandbox web store domain. Domains are not copied by a refresh, so confirm the
   domain is set up and that you are on the sandbox, not production (read the host name).
3. Log in as the test customer. Confirm the logged-in state in the page (name, My Account).
4. Reproduce the row steps. Capture:
   - Screenshot with the full URL and a visible time (taskbar clock or a timestamp overlay).
   - For prices, tax, totals and stock: the same values from the back office record (sales order,
     cart, customer record) so UI and data agree.
   - Browser console (errors) and the network request that returns the data when the bug was
     in data, not display.
5. Confirm the deployed code is the code running: open the page source or network tab and check
   the loaded script or bundle against what you deployed (file name, version string or
   modified time). If it is the old file, you are testing the old code. Wait for caches or
   re-activate per your site's process before concluding anything.
6. Repeat as: logged-out guest, a second customer variant, and the back-office view where the
   feature has a back-office side.
7. Check mobile width in the browser's device mode for layout changes.
8. Log out and back in, reload, and repeat the key row to check persistence.

## Evidence names
`TC-05_cart_eur_2026-03-01T1432.png`. Include row ID, subject and time. Keep files in the ticket.
Never include a real customer's name or address in evidence.

## Common false results
- Seeing the old page because of a cached asset or a different domain.
- Passing as an administrator because an admin session bypasses the restriction.
- Failing because the test customer has no role assigned after a refresh.
- Passing because the test customer lacks the attribute that triggers the bug (for example no
  tax code on the shipping address).
- Testing against production by accident. Read the host name every time.
