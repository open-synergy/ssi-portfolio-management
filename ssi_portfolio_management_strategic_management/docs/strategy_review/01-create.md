# Create Strategy Review

> **Module:** `ssi_portfolio_management_strategic_management`\
> **Extends:** ssi_strategic_management — model `strategy_review`, action `01-create`

## Additional Pre-Condition

- **Module:** `ssi_portfolio_management_strategic_management` is installed.
- **Data:** To review the components, the plan of the review has portfolio components
  (see `portfolio_component`), and those of the chosen department when the review has a
  department.

## Modified Flow

- Anchor: at step 6 of the base Flow (**Take Snapshot** on the **Snapshot** tab), the
  button also adds one line of the type **Portfolio Component** for every component of
  the plan, after the lines of the objectives and of the KPIs. When the review has a
  **Department**, only the components of that department are listed. Every line shows
  the **Component**, its **Progress** and its **Health**. Click the button again to
  refresh the snapshot — the existing lines are replaced.
- Anchor: at step 7 of the base Flow, the **Corrective Actions** button of a component
  line opens the actions of the line, and an action created there is tied to the
  component of the line.

## Additional Post-Condition

- The **Progress** and the **Health** of a component line are the values at the time of
  the snapshot. They do not change when the component moves on afterwards.
