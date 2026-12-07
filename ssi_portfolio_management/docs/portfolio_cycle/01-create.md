# Create Decision Cycle

> **Module:** `ssi_portfolio_management`\
> **Model:** `portfolio_cycle`\
> **Menu:** Portfolio Management > Portfolio > Decision Cycles\
> **Actor:** user in group `User` (`portfolio_cycle_user_group`)\
> **State:** `—` → `draft`

## Pre-Condition

- **Record:** The portfolio the cycle decides on exists and is **On Progress**.
- **Access:** User is in group `User` (`portfolio_cycle_user_group`) or the higher
  `Validator` group, which includes it.

## Flow

1. Open the **Portfolio Management > Portfolio > Decision Cycles** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Portfolio** _(required)_: Select the portfolio the cycle decides on. Only
     portfolios that are **On Progress** can be selected.
   - **Decision Date** _(required)_: Enter the date on which the decisions are taken.
     The latest decision date wins when a component is decided by more than one cycle.
4. Optionally fill in the other fields:
   - **Title**: Enter a short title that identifies the cycle.
   - **Cycle Type**: Select **Regular** for the planned cycle or **Review** for a cycle
     that revises earlier decisions.
5. On the **Decisions** tab, add a line for each component to decide on:
   - **Component** _(required)_: Select a component of the portfolio. A component can be
     listed only once in a cycle.
   - **Decision**: Select **Keep**, **Improve**, **Merge**, **Defer** or **Stop**.
   - **Amount Requested**: Enter the amount the component asks for.
   - **Amount Allocated**: Enter the amount granted to the component.
   - **Reason**: Enter the reason for the decision.
6. Click **Save**.

## Post-Condition

- A new Decision Cycle record is created in **Draft** status.
- The document number (**Name**) still shows **/** — it is only assigned when the cycle
  is approved and completed (see `05-approve`).
- The **Allocated** total shows the sum of the allocated amounts of the lines.
