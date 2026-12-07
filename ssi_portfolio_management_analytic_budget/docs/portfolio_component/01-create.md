# Create Portfolio Component

> **Module:** `ssi_portfolio_management_analytic_budget`
>
> **Extends:** ssi_portfolio_management — model `portfolio_component`, action
> `01-create`

## Additional Fields

When this module is installed, the create form gains two fields:

- **Analytic Account**: Select the analytic account whose budgets fund the component. It
  is on the left side of the form header, below **Department**. It can be changed only
  while the component is in **Draft** status. The budgets of the child accounts of the
  selected account are counted as well.
- **Cost Category** _(required)_: automatically defaulted to **Core Service**. It is on
  the left side of the form header, below **Analytic Account**. Choose **Quality
  Improvement** or **New Development** instead if the component spends another kind of
  cost. It can be changed only while the component is in **Draft** status.

The required fields of the base module must also be filled in before the component can
be saved.

## Additional Post-Condition

- Once an analytic account is selected, the **Budget** tab shows the planned cost, the
  cost realization and the budget absorption of the analytic budgets of that account
  that are open or done and whose period overlaps the period of the component. The tab
  is visible to users of the analytic budget viewer group, and all its figures are
  read-only.
- On the form of the portfolio that owns the component, the **Cost** tab shows the
  planned cost and the cost realization of the portfolio, in total and for each cost
  category: **Core Service**, **Quality Improvement** and **New Development**. Each
  figure is the sum of the figures of the components of the portfolio; cancelled and
  rejected components are not counted. The tab is visible to users of the analytic
  budget viewer group, and all its figures are read-only.
- While the component is in progress, a budget absorption that is ahead of the progress
  lowers the **Health** of the component by the same rules as a schedule that is behind.
