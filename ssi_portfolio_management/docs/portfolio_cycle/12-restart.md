# Restart Decision Cycle

> **Module:** `ssi_portfolio_management`\
> **Model:** `portfolio_cycle`\
> **Menu:** Portfolio Management > Portfolio > Decision Cycles\
> **Actor:** user in group `Validator` (`portfolio_cycle_validator_group`)\
> **State:** `cancel` | `reject` → `draft`\
> **Requires:** `10-cancel`

## Pre-Condition

- **Record:** Status is **Cancelled** or **Rejected**.
- **Config:** An active `policy.template` for `portfolio_cycle` grants `restart_ok` for
  that state to the actor's group.
- **Access:** User is in group `Validator` (`portfolio_cycle_validator_group`).

## Flow

1. Open the **Portfolio Management > Portfolio > Decision Cycles** menu.
2. Open the cycle to restart.
3. Click the **Restart** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- Status returns to **Draft**.
- All approval records are removed and `approval_template_id` is cleared. A later
  Confirm starts the approval process from the beginning.
- The lines of the cycle can be edited again.
