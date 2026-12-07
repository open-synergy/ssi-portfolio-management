# Copy Run Components

> **Module:** `ssi_portfolio_management_operating_unit`\
> **Extends:** ssi_portfolio_management — model `portfolio`, action `16-copy-run-component`

## Additional Post-Condition

- Each component created by the **Copy Run Components** button takes the **Operating
  Unit** of the portfolio that receives it, not the operating unit of the source
  component and not the default operating unit of the user who pressed the button. A Run
  component of a portfolio of operating unit A, copied into a portfolio of operating
  unit B, becomes a component of operating unit B.
