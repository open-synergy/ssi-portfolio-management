# Approve Portfolio

> **Module:** `ssi_portfolio_management`\
> **Model:** `portfolio`\
> **Menu:** Portfolio Management > Portfolio > Portfolios\
> **Actor:** active approver on the pending approval level\
> **State:** `confirm` → `open` (when all approval levels are fulfilled)\
> **Requires:** `04-confirm`

## Pre-Condition

- **Record:** Status is **Waiting for Approval**.
- **Record:** Every non-cancelled sub-portfolio is already **On Progress** or **Done**.
  A parent portfolio cannot be approved before its sub-portfolios.
- **Config:** An active `policy.template` for `portfolio` grants `approve_ok` — the
  standard template does not restrict this to a fixed group; it is granted per record.
- **Access:** User's id is listed in the record's active approvers
  (`active_approver_user_ids`) for the currently pending approval level. When the
  `approval.template` uses sequential approval, only the first unapproved level is
  pending.

## Flow

1. Open the **Portfolio Management > Portfolio > Portfolios** menu.
2. Open the portfolio to approve.
3. Click the **Approve** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- If there are still pending approval levels, status remains **Waiting for Approval**
  and the next level becomes pending.
- If all approval levels are fulfilled, the portfolio is opened directly: status changes
  to **On Progress**, the **Approve** and **Reject** buttons disappear, and the document
  number is assigned. There is no separate Start button.
- When a sub-portfolio is still **Draft** or **Waiting for Approval**, an error is shown
  and the portfolio stays **Waiting for Approval**.
