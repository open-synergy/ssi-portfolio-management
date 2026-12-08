# Create Strategy Plan

> **Module:** `ssi_portfolio_management_strategic_management_analytic_budget`\
> **Extends:** ssi_strategic_management — model `strategy_plan`, action `01-create`

## Additional Pre-Condition

- **Module:** `ssi_portfolio_management_strategic_management_analytic_budget` is
  installed. It is installed automatically when both
  `ssi_portfolio_management_strategic_management` and
  `ssi_portfolio_management_analytic_budget` are installed.
- **Access:** To see the new tab, the user is in the analytic budget viewer group
  (`analytic_budget_budget_viewer_group`).

## Additional Fields

When this module is installed, the plan form gains one tab, **Cost**, placed after the
**Portfolio Components** tab. It shows six read-only figures, computed from the
portfolio components that serve the plan:

- **Planned Cost: Core Service** and **Cost Realization: Core Service**
- **Planned Cost: Quality Improvement** and **Cost Realization: Quality Improvement**
- **Planned Cost: New Development** and **Cost Realization: New Development**

Nothing is entered in this tab: each figure is the sum of the planned cost, or of the
cost realization, of the components of the plan whose **Cost Category** is the one named
in the label. Components that are cancelled or rejected are left out. A plan without
components, or whose portfolios have no components, shows 0 in every figure. The
components of a portfolio that has no plan are not counted in any plan.

## Additional Post-Condition

- The **Cost** tab of the saved plan lists the six figures. They stay at 0 until
  components that serve the plan exist and are funded by analytic budgets.
