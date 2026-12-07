# Cancel Decision Cycle

> **Module:** `ssi_portfolio_management`\
> **Model:** `portfolio_cycle`\
> **Menu:** Portfolio Management > Portfolio > Decision Cycles\
> **Actor:** user in group `Validator` (`portfolio_cycle_validator_group`)\
> **State:** `draft` | `confirm` → `cancel`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft** or **Waiting for Approval**.
- **Config:** An active `policy.template` for `portfolio_cycle` grants `cancel_ok` for
  that state to the actor's group.
- **Data:** At least one cancellation reason is available to the model.
- **Access:** User is in group `Validator` (`portfolio_cycle_validator_group`).

## Flow

1. Open the **Portfolio Management > Portfolio > Decision Cycles** menu.
2. Open the cycle to cancel.
3. Click the **Cancel** button.
4. In the wizard that appears, select the **Cancellation Reason**.
5. Click **Confirm**.
6. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **Cancelled**.
- The lines of the cycle cannot be changed until the cycle is restarted.
