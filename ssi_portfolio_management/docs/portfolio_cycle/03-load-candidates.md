# Load Candidates into Decision Cycle

> **Module:** `ssi_portfolio_management`\
> **Model:** `portfolio_cycle`\
> **Menu:** Portfolio Management > Portfolio > Decision Cycles\
> **Actor:** user in group `User` (`portfolio_cycle_user_group`)\
> **State:** `draft` → `draft`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Record:** A **Portfolio** is selected on the cycle.
- **Data:** The portfolio has components that are not **Cancelled** or **Terminated**.
- **Access:** User is in group `User` (`portfolio_cycle_user_group`).

## Flow

1. Open the **Portfolio Management > Portfolio > Decision Cycles** menu.
2. Open the draft cycle that needs its candidates.
3. On the **Decisions** tab, click the **Load Candidates** button.

## Post-Condition

- A line without a decision is added for every component of the portfolio that is not
  **Cancelled** or **Terminated** and is not yet listed in the cycle.
- Clicking the button again adds nothing for components that are already listed.
- Status remains **Draft**. The lines are then decided one by one on the **Decisions**
  tab.
