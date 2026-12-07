# Terminate Portfolio Component

> **Module:** `ssi_portfolio_management`\
> **Model:** `portfolio_component`\
> **Menu:** Portfolio Management > Portfolio > Components\
> **Actor:** user in group `Validator` (`portfolio_component_validator_group`)\
> **State:** `open` → `terminate`\
> **Requires:** `07-start`

## Pre-Condition

- **Record:** Status is **On Progress**.
- **Config:** An active `policy.template` for `portfolio_component` grants
  `terminate_ok` for state `open` to the actor's group.
- **Data:** At least one termination reason is available to the model.
- **Access:** User is in group `Validator` (`portfolio_component_validator_group`).

## Flow

1. Open the **Portfolio Management > Portfolio > Components** menu.
2. Open the component to terminate.
3. Click the **Terminate** button.
4. In the wizard that appears, select the **Termination Reason**.
5. Click **Confirm**.
6. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **Terminated**.
- The **Health** is cleared.
- The component can be restarted to **Draft** (see `12-restart`).
