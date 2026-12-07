# Set Composition Target — Portfolio

> **Module:** `ssi_portfolio_management_analytic_budget`
>
> **Extends:** ssi_portfolio_management — model `portfolio`, action
> `18-set-composition-target`

## Additional Fields

When this module is installed, the **Composition** tab gains two blocks. In the **Cost
Category Target** block, fill in the share of the allocation that the portfolio should
spend on each cost category of its components:

- **Target Core Service (%)**: Enter the share that should go to **Core Service**
  components, for example **60**.
- **Target Quality Improvement (%)**: Enter the share that should go to **Quality
  Improvement** components, for example **30**.
- **Target New Development (%)**: Enter the share that should go to **New Development**
  components, for example **10**.

The three targets must add up to 100. Leave all three at 0 to set no cost category
target. The targets can be changed only while the portfolio is in **Draft** or **On
Progress** status. The base **Composition Tolerance (points)** field also applies to the
cost category composition.

## Additional Post-Condition

- The three cost category targets are saved in the **Cost Category Target** block of the
  **Composition** tab.
- The **Cost Category Actual** block shows **Actual Core Service (%)**, **Actual Quality
  Improvement (%)** and **Actual New Development (%)**: the share of the allocation of
  the latest completed decision cycle that goes to components of each cost category.
  Only the lines decided **Keep** or **Improve** count, and all three shares are 0 while
  nothing is allocated.
- **Cost Composition Deviation (points)** shows the largest gap between a target and the
  matching actual share, and **Off Cost Composition Target** is ticked when the gap is
  above the **Composition Tolerance (points)**. Without a cost category target the
  deviation is 0.
- Targets that do not add up to 100 are rejected when saving.
