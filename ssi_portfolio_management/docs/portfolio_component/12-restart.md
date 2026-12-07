# Restart Portfolio Component

> **Module:** `ssi_portfolio_management`\
> **Model:** `portfolio_component`\
> **Menu:** Portfolio Management > Portfolio > Components\
> **Actor:** user in group `Validator` (`portfolio_component_validator_group`)\
> **State:** `cancel` | `reject` | `terminate` → `draft`\
> **Requires:** `10-cancel`

## Pre-Condition

- **Record:** Status is **Cancelled**, **Rejected** or **Terminated**.
- **Config:** An active `policy.template` for `portfolio_component` grants `restart_ok`
  for that state to the actor's group.
- **Access:** User is in group `Validator` (`portfolio_component_validator_group`).

## Flow

1. Open the **Portfolio Management > Portfolio > Components** menu.
2. Open the component to restart.
3. Click the **Restart** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- Status returns to **Draft**.
- All approval records are removed and `approval_template_id` is cleared. A later
  Confirm starts the approval process from the beginning.
