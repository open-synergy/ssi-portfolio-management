# Create Portfolio Component

> **Module:** `ssi_portfolio_management_operating_unit`\
> **Extends:** ssi_portfolio_management — model `portfolio_component`, action `01-create`

## Additional Pre-Condition

- **Module:** `ssi_portfolio_management_operating_unit` is installed.

## Additional Fields

When this module is installed, the create form gains one field, visible only when the
_Multiple Operating Unit_ feature is available to the user (group **Multiple Operating
Unit**):

- **Operating Unit**: Automatically filled with the operating unit of the selected
  **Portfolio**, not with the default operating unit of the acting user. It is filled
  again every time another **Portfolio** is selected. The operating unit of the
  component must be the operating unit of its portfolio.

The **Operating Unit** column can be shown in the component list, and the list can be
grouped by **Operating Unit**.

## Modified Validation

- Saving the component fails **when** both the component and its portfolio have an
  operating unit and the two are different. Select the operating unit of the portfolio,
  or change the portfolio of the component.
- A component without an operating unit, or a component of a portfolio without an
  operating unit, is not checked.

## Modified — Record Visibility

- The component list is now filtered by operating unit (record rule): a user in the
  group **Operating Unit** (`portfolio_component_ou_group`) only sees the components of
  the operating units the user is assigned to. This is not a Flow step.
