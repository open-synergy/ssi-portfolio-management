# Start Portfolio Component

> **Module:** `ssi_portfolio_management`\
> **Model:** `portfolio_component`\
> **Menu:** Portfolio Management > Portfolio > Components\
> **Actor:** user in group `User` (`portfolio_component_user_group`)\
> **State:** `confirm` → `open`\
> **Requires:** `05-approve`

## Pre-Condition

- **Record:** Status is **Waiting for Approval** and every approval level is approved.
- **Record:** The **Portfolio Decision** of the component is **Keep** or **Improve**.
  The decision comes from the latest **Done** decision cycle of its portfolio that lists
  the component (see `portfolio_cycle/05-approve`). A component without a completed
  cycle, or decided **Merge**, **Defer** or **Stop**, cannot be started.
- **Record:** When the **Progress Method** is **Milestones**, the weights of the
  milestones add up to 100.
- **Config:** An active `policy.template` for `portfolio_component` grants `open_ok` for
  state `confirm` to the actor's group once the component is approved.
- **Config:** An active `sequence.template` exists for `portfolio_component` — the
  document number is generated at this transition.
- **Access:** User is in group `User` (`portfolio_component_user_group`) or `Validator`.

## Flow

1. Open the **Portfolio Management > Portfolio > Components** menu.
2. Open the component to start.
3. Click the **Start** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **On Progress**.
- When the component has no **Keep** or **Improve** decision, an error is shown and the
  status stays **Waiting for Approval**.
- The document number (**Name**) is assigned from the `sequence.template` configured for
  this model, replacing the placeholder **/**, with the prefix **PC/**.
- The **Health** is calculated: **On Track**, **At Risk** or **Off Track**, from the gap
  between the share of the period that has elapsed and the progress, compared with the
  thresholds of the portfolio.
