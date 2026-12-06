---
name: oneworld-subsidiary-setup
description: Plan and review NetSuite OneWorld subsidiary setup: hierarchy, elimination subsidiaries, base currency, nexus, subsidiary restrictions on roles, entities, accounts and items, multi-subsidiary customers and vendors, and the basics of consolidated reporting. Use when someone says "add a subsidiary", "OneWorld hierarchy", "elimination subsidiary", "cannot change subsidiary currency", "customer shared between subsidiaries", "user can't see another subsidiary's records", "move a subsidiary under another parent", or "consolidated balance sheet doesn't balance".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite OneWorld subsidiary setup

Most OneWorld regret comes from choices made on the first subsidiary record: the parent, the
country, the base currency, whether an elimination subsidiary exists. Several of those fields
cannot be edited after the first save, and changing the hierarchy later is a risk Oracle itself
warns about in strong terms.

## When to use
- Designing a subsidiary tree, or adding a subsidiary to an existing one.
- A subsidiary was created with the wrong country, currency or parent.
- Users cannot see or select records for a subsidiary, or a customer or vendor must serve
  several subsidiaries.
- Intercompany eliminations or the consolidated balance sheet look wrong.

## Workflow
Creating, editing, inactivating or moving subsidiaries, and changing roles, are writes to a
foundational setup. Each stops for the user's yes, goes through a sandbox first, and a hierarchy
change gets its own written approval.

1. **Confirm the account is OneWorld.** Subsidiary menus appear under Setup > Company >
   Subsidiaries. Upgrading an existing account to OneWorld is one-time and cannot be reversed
   (Oracle). Do not suggest "trying" OneWorld in production.
2. **Draw the hierarchy first.** From the root subsidiary down, for each node write: legal name,
   country, base currency, nexus (tax jurisdiction), whether it has children. Create records
   top-down; every subsidiary except the root needs a parent. Limit is 250 subsidiaries including
   the root; inactive and elimination subsidiaries do not count (Oracle).
3. **Check the currency and tax prerequisites exist** before creating records: the currencies the
   subsidiaries use, and the nexuses and tax setup (Oracle's OneWorld nexus page says Advanced Taxes
   is required; an account on SuiteTax sets up nexuses through SuiteTax instead, verify in your
   account). Oracle advises creating nexuses at Setup > Accounting > Nexuses > New before the
   subsidiaries; a U.S. subsidiary needs a state nexus and a Canadian one a province nexus.
4. **Add an elimination subsidiary** as a child of every parent that has children, with the
   **Elimination** box checked, the parent's base currency and the same country as its direct
   parent. Only journal entries post to it (see `references/setup-decisions.md`).
5. **Set the restrictions** from `references/setup-decisions.md`: accounts (Subsidiaries field,
   Include Children), items (Subsidiary, Include Children), entities (primary subsidiary,
   multi-subsidiary), roles (Subsidiary Restrictions on the role, Allow Cross-Subsidiary Record
   Viewing), employees (subsidiary).
6. **Test with real roles.** Log in as a role with only one subsidiary and as one with all, in a
   sandbox. Create a transaction in each subsidiary, an intercompany transaction, and run the
   trial balance with Subsidiary Context set to a consolidated parent.
7. **Report what is fixed.** Name every field that cannot be edited later (see Rules) and get the
   user's confirmation before saving the first record.
8. **Ask before production.** Show the hierarchy diagram, field values for each new subsidiary
   and the test table. Create nothing in production until the user approves.

## Rules
- Each OneWorld subsidiary is a separate legal entity with its own nexus and base currency;
  transactions post to one subsidiary, except intercompany types (intercompany sales and
  purchases, inventory transfers, cross-subsidiary fulfillment and return, advanced intercompany
  journal entries) that post to two or more.
- **Cannot be edited after the first save** (parent subsidiary record): Country, Elimination
  state, Currency, Edition, Legal Name, Return Email Address, Fax, URL, logos, identification and
  tax numbers, Enable Period End Journal Entries state. For a child subsidiary the list is
  Country, Elimination, Currency, Edition and Period End Journal Entries state. To change one,
  delete the record and recreate it.
- Base currency can change only if the subsidiary has no transactions, and then through the
  delete-and-recreate procedure Oracle documents (delete the nexus, delete the subsidiaries
  linked to it, recreate both). Do not run it without the user's yes.
- Moving a subsidiary under another parent is off by default. It needs the general preference
  Allow Subsidiary Hierarchy to be Modified and the Subsidiary Hierarchy Modification permission.
  Oracle warns of lost financial statements, recalculated consolidated and budget exchange rates,
  changed Include Children sets, changed role restrictions, wrong reports across the change date
  and failing scripts, and says support does not cover the consequences. Test in a sandbox first.
- Elimination subsidiaries: only journal entries post to them; they cannot be selected on bank,
  credit card or item records; the consolidated exchange rate to the direct parent must be 1.
- Shared accounts: select the root subsidiary and check Include Children. Bank and credit card
  accounts are limited to one subsidiary.
- Items must be linked to a subsidiary before they can be added to a transaction for it.
  Include Children adds the children of each selected subsidiary. A shared inventory item needs
  income and asset accounts available to all its subsidiaries. In OneWorld you cannot enter initial
  on-hand quantity on the new item; save it, then use an inventory adjustment.
- Vendor: the Primary Subsidiary is required for transactions and cannot be changed after save.
  Sharing needs each subsidiary added one by one; child subsidiaries do not inherit it. Tax agency
  vendors, project-resource vendors and Intercompany Management vendors cannot be shared.
- Customer sharing is the Multi-Subsidiary Customer feature (Setup > Company > Enable Features,
  Company subtab, ERP General). It cannot be enabled while an incompatible feature is on (Oracle's
  limitations page names EU One Stop Shop). Turning it off needs all secondary
  subsidiary transactions reversed or deleted and the secondary subsidiaries removed. Some data
  (Customer Center, bank account, communication records) follows only the primary subsidiary.
- Role restriction values: All, Active, User Subsidiary (default), Selected. Users must log out
  and in for a change to apply. Allow Cross-Subsidiary Record Viewing shows, but does not allow
  editing, records outside the role's subsidiaries.
- Consolidated reports use the Subsidiary Context footer, "(Consolidated)" includes children and
  elimination subsidiaries and reports in the parent's base currency, translated by the
  Consolidated Exchange Rates table. Some reports do not consolidate: restrict the view to one
  subsidiary under Home > Set Preferences > Restrict View to run them.
- A consolidated balance sheet uses a Cumulative Translation Adjustment account to balance because
  accounts use different rate types (Current, Average, Historical). That is expected, not an error.
- Removing a nexus from a subsidiary is blocked while transactions use it.
- Do not paste real subsidiary names, tax ids or legal names into tickets or this repo.

## Output
- The hierarchy diagram (text tree) with country, base currency, nexus and elimination child.
- A table of locked fields and the value chosen for each, confirmed by the user.
- The restriction plan: accounts, items, entities, roles, employees.
- A test table: role or case, action, expected, actual, PASS, FAIL or Not verified.
- A list of anything not verified in the user's account.

## Example
Request: "Add a Germany subsidiary under the UK parent and share our main customers with it."

Answer shape: Germany needs country, base currency (EUR) and nexus decided now since Country and
Currency cannot be edited after the first save. UK already has children, so its elimination
subsidiary exists or must be created in UK's currency. Sharing customers means enabling
Multi-Subsidiary Customer: check for incompatible features first, and note that Customer Center and
communication records stay with the primary subsidiary. Subsidiaries below Germany would not
inherit sharing. Sandbox plan: create Germany, assign two test customers, create a sales order
in each subsidiary, run the trial balance for "UK (Consolidated)". Ask: "Create Germany in
the sandbox now?"
