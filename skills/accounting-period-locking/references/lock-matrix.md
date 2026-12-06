# Who can do what in each period state

From Oracle's Accounting Period Management, Accounting Period Close, the lock-release page for period transactions, Non-Posting Transactions in Locked and Closed Periods, and Locking Accounting Periods in OneWorld. "GL-impacting" means the change alters the general ledger (amount, account, tax code, date into another period and so on).

## Matrix

| Action | Open | Locked | Locked + Override Period Restrictions | Locked, Allow Non-G/L Changes box on, with Allow Non G/L Changes | Closed |
|---|---|---|---|---|---|
| Create posting transaction | Yes | No | Yes | No | No |
| Edit GL-impacting field on posting transaction | Yes | No | Yes | No | No, reopen first |
| Edit non-GL field (for example memo) on posting transaction | Yes | No | Yes | Yes | See note 1 |
| Add or edit non-posting transaction (sales order, purchase order, estimate) | Yes | Yes | Yes | Yes | Yes (note 2) |
| Select the period in Posting Period | Yes | Hidden | Yes | Hidden | Not selectable |
| Post journal pending approval into the period | Yes | Only with override | Yes | Only with override | Not selectable |
| Change an address on a transaction | Yes | No | Yes | per note 3 | No |

Notes:
1. Oracle's Accounting Period Close page says the Allow Non-G/L Changes box allows non-GL changes where the period allows it. The Reopening page and the lock-release page tie the permission to locked periods and the closed-period page to periods where the box is checked. Verify in your account whether non-GL edits work in a closed period with the box checked.
2. Oracle says non-posting transactions need no special permission in locked or closed periods. A search summary of Oracle's pages said a role without Allow Non G/L Changes cannot enter non-posting transactions into a closed period even with the box checked. The pages conflict. Verify in your account.
3. Oracle says address changes are not allowed in a closed period. Behaviour in a locked period with the non-GL box is not stated. Verify.

Always-non-posting transaction types (Oracle): Estimate, Liability Adjustment, Opportunity, Payroll Adjustment, Purchase Order, Return Authorization, Revenue Arrangement, Sales Order, Transfer Order, Vendor Return Authorization, Work Order. Others are non-posting while awaiting approval.

## Permissions

| Permission | Where | Effect |
|---|---|---|
| Manage Accounting Periods | Setup | View to see. Edit or Full to set up, edit, lock and reopen |
| Override Period Restrictions | Setup | Add and edit posting transactions in a locked period. Required for most close checklist tasks |
| Allow Non G/L Changes | Setup | Edit non-GL fields on posting transactions where the period box is checked |
| Period Closing Management | Setup | Needed (with the Allow Quick Close preference) for Quick Close |
| Set Up Accounting | Setup | Needed with Period Closing Management to see and set the Quick Close preference |
| Enable Features | Setup | Turn on Accounting Periods (Setup > Company > Enable Features, Accounting subtab) |

To add a permission to a role: Setup > Users/Roles > Manage Roles > Customize > Permissions tab > Setup subtab > choose the permission > Add > Save. Do this in sandbox first, document who got it, and remove it after the job. Use `netsuite-role-permission-audit` to review.

## Where each lock sits

| Lock | Effect on users without override |
|---|---|
| A/P Transactions | Cannot post A/P transactions in the period |
| A/R Transactions | Cannot post A/R transactions in the period |
| Payroll Transactions (Payroll feature only) | Cannot post payroll transactions |
| All G/L Transactions | Cannot post any GL-impacting transaction |

Releasing: Setup > Accounting > Manage G/L > Manage Accounting Periods, Checklist icon, then the lock task (Lock A/R, Lock A/P, Lock Payroll or Lock All) and its reverse option. In OneWorld, select the parent or subsidiary first. The lock and release page notes you must release each module to release the whole period. Releasing A/R also releases All G/L Transactions.

## OneWorld locks

- Locked per subsidiary. Subsidiaries subtab, Lock box, Submit. The task shows partially done once at least one subsidiary is locked.
- Locked periods vanish from the Posting Period list for that subsidiary.
- System Notes record every lock change with the subsidiary. Build a saved search on system notes for lock history.
- Locking a module for a subsidiary can open the next future period for all subsidiaries when the period window is on.
- The page does not say whether locking a parent locks its children. Verify in your account.

## Period window

- Setup > Accounting > Preferences > Accounting Preferences > General subtab: Enable Accounting Period Window, Minimum Period Window Size.
- Window is measured from the system date. Size 3 on June 15 keeps June, July and August open.
- Locking a future period locks all future periods to its right. Locking a past period locks all past periods to its left. Releasing a period releases everything between it and the "period wall" (end of the current period).
- You cannot lock inside the minimum window.
- Clearing the preference and saving releases all future periods.
