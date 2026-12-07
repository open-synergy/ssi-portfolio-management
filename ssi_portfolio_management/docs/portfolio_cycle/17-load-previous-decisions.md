# Load Previous Decisions into Review Cycle

> **Module:** `ssi_portfolio_management`\
> **Model:** `portfolio_cycle`\
> **Menu:** Portfolio Management > Portfolio > Decision Cycles\
> **Actor:** user in group `User` (`portfolio_cycle_user_group`)\
> **State:** `draft` → `draft`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Record:** **Cycle Type** is **Periodic Review / Rebalancing**. The button is not
  shown on a regular cycle.
- **Data:** The portfolio of the cycle has a completed cycle. Without one the button
  adds nothing.
- **Access:** User is in group `User` (`portfolio_cycle_user_group`) or the higher
  `Validator` group, which includes it.

## Flow

1. Open the **Portfolio Management > Portfolio > Decision Cycles** menu.
2. Open the draft review cycle that needs the earlier decisions.
3. On the **Decisions** tab, click the **Load Previous Decisions** button.

## Post-Condition

- A line is added for every line of the latest completed cycle of the portfolio whose
  component is not **Cancelled**, **Terminated** or **Done** and is not yet listed in
  the cycle. The **Decision**, **Requested**, **Allocated** and **Reason** are copied,
  and so are the scores of the criteria of the portfolio. A criterion that the earlier
  line did not score starts at 0.
- Clicking the button again adds nothing for components that are already listed.
- The earlier cycle is never changed: editing a copied line only changes this cycle.
- Status remains **Draft**. The decisions are then reviewed line by line on the
  **Decisions** tab.
