# Set Composition Target — Portfolio

> **Module:** `ssi_portfolio_management_strategic_management`\
> **Extends:** ssi_portfolio_management — model `portfolio`, action `18-set-composition-target`

## Additional Pre-Condition

- **Module:** `ssi_portfolio_management_strategic_management` is installed.
- **Data:** The portfolio has a **Plan** (see `01-create`), and that plan has at least
  one objective (see `strategy_objective` in `ssi_strategic_management`). A portfolio
  without a plan has no objective to aim at, so the objective targets cannot be filled
  in.

## Modified Flow

- Anchor: after step 6 of the base Flow (**Review Interval (months)**), the
  **Composition** tab also holds a list **Objective Composition Targets** below the Run
  and Improve blocks. Fill in the share per objective:
  - Click **Add a line**.
  - **Target (%)**: Enter the share of the allocation that should serve the objective,
    for example **50**. It must be between 0 and 100, and the targets of the portfolio
    cannot add up to more than 100. They do not have to add up to exactly 100.
  - **Objective**: Select an objective of the plan of the portfolio. Only the objectives
    of that plan are offered, and an objective can have one target only.
- Anchor: at step 7 of the base Flow, click **Save**. The list can be changed while the
  portfolio is a draft or in progress, and not in any other status.

## Additional Post-Condition

- The line is saved in the list **Objective Composition Targets** with its **Target
  (%)**.
- **Actual (%)** shows the share of the allocation of the latest completed decision
  cycle that serves the objective. Only the lines decided **Keep** or **Improve** count.
  The allocation of a component is divided equally over its objectives, and a component
  without an objective serves none of them but still counts in the total. Without a
  completed cycle, or while nothing is allocated, it is 0.
- **Deviation (points)** shows the gap between the target and the actual share, and
  **Off Objective Composition Target** is ticked when one of the gaps is above the
  **Composition Tolerance (points)**.
- Targets that add up to more than 100, a target outside 0 and 100, a second target for
  the same objective and an objective of another plan are rejected when saving.
