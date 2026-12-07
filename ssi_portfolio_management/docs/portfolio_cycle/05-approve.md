# Approve Decision Cycle

> **Module:** `ssi_portfolio_management`\
> **Model:** `portfolio_cycle`\
> **Menu:** Portfolio Management > Portfolio > Decision Cycles\
> **Actor:** active approver on the pending approval level\
> **State:** `confirm` → `done` (when all approval levels are fulfilled)\
> **Requires:** `04-confirm`

## Pre-Condition

- **Record:** Status is **Waiting for Approval**.
- **Config:** An active `policy.template` for `portfolio_cycle` grants `approve_ok` —
  the standard template does not restrict this to a fixed group; it is granted per
  record.
- **Access:** User's id is listed in the record's active approvers
  (`active_approver_user_ids`) for the currently pending approval level. When the
  `approval.template` uses sequential approval, only the first unapproved level is
  pending.

## Flow

1. Open the **Portfolio Management > Portfolio > Decision Cycles** menu.
2. Open the cycle to approve.
3. Click the **Approve** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- If there are still pending approval levels, status remains **Waiting for Approval**
  and the next level becomes pending.
- If all approval levels are fulfilled, the cycle is completed directly: status changes
  to **Done**, the **Approve** and **Reject** buttons disappear, and the document number
  is assigned with the prefix **PCY/**. There is no separate Done button.
- The lines of the cycle can no longer be added, changed or deleted.
- Each component listed in the cycle shows the decision of this cycle in **Portfolio
  Decision**, unless a cycle with a later decision date already decided it. A component
  decided **Keep** or **Improve** can then be started.
