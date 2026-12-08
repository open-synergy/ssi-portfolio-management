# Create Portfolio

> **Module:** `ssi_portfolio_management_strategic_management`\
> **Extends:** ssi_portfolio_management — model `portfolio`, action `01-create`

## Additional Pre-Condition

- **Module:** `ssi_portfolio_management_strategic_management` is installed.
- **Data:** To tie the portfolio to the strategy, a **Plan** exists (see `strategy_plan`
  in `ssi_strategic_management`) whose period covers the period of the portfolio.

## Additional Fields

When this module is installed, the create form gains one field:

- **Plan**: Select the strategy plan that the portfolio serves. It can be changed only
  while the portfolio is a draft. The period of the portfolio must stay within the
  period of the plan. A sub-portfolio must serve the same plan as its parent portfolio.

The **Plan** column can be shown in the portfolio list, the list can be searched and
grouped by **Plan**, and the plan form lists the portfolios that serve it on its
**Portfolios** tab.

## Modified Validation

- Saving the portfolio fails **when** its **Date Start** or its **Date End** falls
  outside the period of its **Plan**. Change the period of the portfolio, or select
  another plan.
- Saving a sub-portfolio fails **when** its **Plan** is not the plan of its **Parent
  Portfolio**. Select the plan of the parent portfolio.
- A portfolio without a plan is not checked.
- Confirming a portfolio fails **when** the company setting **Portfolio Requires
  Strategy Plan** is on and the portfolio has no **Plan**. The portfolio stays a draft.
  Select the plan, then confirm again. The setting is off by default.
