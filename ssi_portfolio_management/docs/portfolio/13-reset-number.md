# Reset Document Number — Portfolio

> **Module:** `ssi_portfolio_management`\
> **Model:** `portfolio`\
> **Menu:** Portfolio Management > Portfolio > Portfolios\
> **Actor:** user in group `Validator` (`portfolio_validator_group`)\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Config:** An active `policy.template` for `portfolio` grants `manual_number_ok` for
  state `draft` to the actor's group.
- **Access:** User is in group `Validator` (`portfolio_validator_group`).

## Flow

1. Open the **Portfolio Management > Portfolio > Portfolios** menu.
2. Open the Draft portfolio whose document number will be reset.
3. Click the **Reset Document Number** button (or edit the **Name** field and change it
   to **/**).
4. Click **OK** on the confirmation dialog (only when the button was used).

## Post-Condition

- Document number returns to **/**.
- The portfolio receives an automatic number from the `sequence.template` when the final
  approval opens it (see `05-approve`).
