# Reset Document Number — Portfolio Component

> **Module:** `ssi_portfolio_management`\
> **Model:** `portfolio_component`\
> **Menu:** Portfolio Management > Portfolio > Components\
> **Actor:** user in group `Validator` (`portfolio_component_validator_group`)\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Config:** An active `policy.template` for `portfolio_component` grants
  `manual_number_ok` for state `draft` to the actor's group.
- **Access:** User is in group `Validator` (`portfolio_component_validator_group`).

## Flow

1. Open the **Portfolio Management > Portfolio > Components** menu.
2. Open the Draft component whose document number will be reset.
3. Click the **Reset Document Number** button (or edit the **Name** field and change it
   to **/**).
4. Click **OK** on the confirmation dialog (only when the button was used).

## Post-Condition

- Document number returns to **/**.
- The component receives an automatic number from the `sequence.template` when it is
  started (see `07-start`).
