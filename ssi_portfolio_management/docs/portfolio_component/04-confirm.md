# Confirm Portfolio Component

> **Module:** `ssi_portfolio_management`\
> **Model:** `portfolio_component`\
> **Menu:** Portfolio Management > Portfolio > Components\
> **Actor:** user in group `User` (`portfolio_component_user_group`)\
> **State:** `draft` → `confirm`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Record:** When the **Progress Method** is **Milestones**, the weights of the
  milestones add up to 100. Otherwise the confirmation is rejected and the component
  stays in **Draft**, so the weights can still be corrected.
- **Config:** An active `policy.template` for `portfolio_component` grants `confirm_ok`
  for state `draft` to the actor's group.
- **Config:** An active `approval.template` for `portfolio_component` matches this
  record and has at least one approver level (the standard template routes approval to
  group `Validator`).
- **Access:** User is in group `User` (`portfolio_component_user_group`) or `Validator`.

## Flow

1. Open the **Portfolio Management > Portfolio > Components** menu.
2. Open the component to confirm.
3. Click the **Confirm** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **Waiting for Approval**.
- Approval records are created for each approver level defined by the matched
  `approval.template`.
