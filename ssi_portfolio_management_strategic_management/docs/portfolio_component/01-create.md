# Create Portfolio Component

> **Module:** `ssi_portfolio_management_strategic_management`\
> **Extends:** ssi_portfolio_management — model `portfolio_component`, action `01-create`

## Additional Pre-Condition

- **Module:** `ssi_portfolio_management_strategic_management` is installed.
- **Data:** To tie the component to the strategy, its **Portfolio** serves a **Plan**,
  and that plan has the objectives, KPIs and outcomes that the component is meant to
  move (see `strategy_plan` in `ssi_strategic_management`).

## Additional Fields

When this module is installed, the create form gains the field **Plan** next to the
**Department**, and a **Strategy** tab after the **Progress** tab:

- **Plan**: Automatically filled with the plan of the selected **Portfolio**, and filled
  again every time another portfolio is selected. Only the portfolios of the same plan
  are offered, and a portfolio of a department is offered only when it belongs to the
  department of the component or to a department above it.
- **Strategy** tab, filled while the component is a draft:
  - **Objectives**: Select the objectives of the plan that the component is meant to
    move.
  - **KPIs**: Select the KPIs of those objectives that the component is meant to move.
  - **Outcomes**: Select the outcomes of those objectives that the component leads to.
  - **Capabilities**: Select the capabilities of the organization that the component
    builds.
  - **Contribution Status**: Defaults to **Hypothesis**. Change it to **Candidate**,
    **Proven** or **Rejected** as the evidence grows. It can be changed after the
    component has started.
  - **Contribution Evidence**: Describe the evidence that supports or refutes the
    contribution of the component.
- **Logic Model** tab, every line gains **KPI** and **Outcome** columns. The **KPI**
  list offers only the **KPIs** of the component, and the **Outcome** list offers only
  the **Outcomes** of the component, both selected in the **Strategy** tab. Select the
  KPIs and outcomes in the **Strategy** tab first, or in the same save: one save is
  enough for new KPIs and outcomes together with the lines that use them.
- **Progress** tab, every milestone gains an **Evidence Level** column.

## Modified Validation

- Saving the component fails **when** its **Plan** is not the plan of its **Portfolio**.
  Select the plan of the portfolio, or change the portfolio.
- Saving a logic line fails **when** its **KPI** is not one of the **KPIs** of the
  component, or **when** its **Outcome** is not one of the **Outcomes** of the
  component. An outcome of an objective of the component is not enough: it has to be
  selected in the **Outcomes** field of the **Strategy** tab.
- Saving the component fails **when** a **KPI** or **Outcome** is removed from the
  **Strategy** tab while a logic line still uses it. The message names the line. Select
  another KPI or outcome in that line, or clear it, and then remove the KPI or outcome
  from the component.
- Starting the component fails **when** its plan is not in progress, in addition to the
  decision of the portfolio cycle. Start the plan first. A component without a plan is
  not checked.

## Additional Post-Condition

- The component is listed on the **Portfolio Components** tab of its plan, and on the
  **Portfolio Components** tab of every capability that it builds.
