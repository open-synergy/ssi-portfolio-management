# Finish Portfolio Component

> **Module:** `ssi_portfolio_management`\
> **Model:** `portfolio_component`\
> **Menu:** Portfolio Management > Portfolio > Components\
> **Actor:** user in group `User` (`portfolio_component_user_group`)\
> **State:** `open` → `done`\
> **Requires:** `07-start`

## Pre-Condition

- **Record:** Status is **On Progress**.
- **Config:** An active `policy.template` for `portfolio_component` grants `done_ok` for
  state `open` to the actor's group.
- **Access:** User is in group `User` (`portfolio_component_user_group`) or `Validator`.

## Flow

1. Open the **Portfolio Management > Portfolio > Components** menu.
2. Open the component to finish.
3. Click the **Done** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **Done**.
