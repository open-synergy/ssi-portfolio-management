# Create Portfolio

> **Module:** `ssi_portfolio_management_operating_unit`\
> **Extends:** ssi_portfolio_management — model `portfolio`, action `01-create`

## Additional Pre-Condition

- **Module:** `ssi_portfolio_management_operating_unit` is installed.

## Additional Fields

When this module is installed, the create form gains one field, visible only when the
_Multiple Operating Unit_ feature is available to the user (group **Multiple Operating
Unit**):

- **Operating Unit**: Automatically filled with the default operating unit of the acting
  user. Change if needed. A sub-portfolio can belong to another operating unit than its
  parent portfolio, because the scope of an organization can cross operating units.

The **Operating Unit** column can be shown in the portfolio list, and the list can be
grouped by **Operating Unit**.

## Modified — Record Visibility

- The portfolio list is now filtered by operating unit (record rule): a user in the
  group **Operating Unit** (`portfolio_ou_group`) only sees the portfolios of the
  operating units the user is assigned to. This is not a Flow step.
