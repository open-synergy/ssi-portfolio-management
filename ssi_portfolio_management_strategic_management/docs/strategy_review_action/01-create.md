# Create Strategy Review Corrective Action

> **Module:** `ssi_portfolio_management_strategic_management`\
> **Extends:** ssi_strategic_management — model `strategy_review.action`, action `01-create`

## Additional Pre-Condition

- **Module:** `ssi_portfolio_management_strategic_management` is installed.
- **Data:** When the action is about a component, that **Portfolio Component** exists
  (see `portfolio_component`).

## Additional Fields

When this module is installed, the create form gains the field **Component** and the
**Type** selection gains three values:

- **Component**: Select the portfolio component that the action is about. It is required
  for the types **Revise Component** and **Stop Component**.
- **Type**: **Revise Component**, **Stop Component** and **New Component** are added to
  **Revise Target**, **Revise KPI** and **Other**.

The **Component** column is shown in the corrective action list.

## Modified Validation

- Saving the action fails **when** its **Type** is **Revise Component** or **Stop
  Component** and **Component** is empty. Select the component of the action.
- The type **New Component** needs no component.
