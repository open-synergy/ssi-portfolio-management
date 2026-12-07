# Create Portfolio

> **Module:** `ssi_portfolio_management`\
> **Model:** `portfolio`\
> **Menu:** Portfolio Management > Portfolio > Portfolios\
> **Actor:** user in group `User` (`portfolio_user_group`)\
> **State:** `—` → `draft`

## Pre-Condition

- **Data:** When the portfolio is a sub-portfolio, its parent portfolio already exists,
  belongs to the same company, and its period and envelope can contain the
  sub-portfolio.
- **Access:** User is in group `User` (`portfolio_user_group`) or the higher `Validator`
  group, which includes it.

## Flow

1. Open the **Portfolio Management > Portfolio > Portfolios** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Title** _(required)_: Enter a short title that identifies the portfolio. It is
     shown next to the document number in the document name.
   - **Date Start** _(required)_: Enter the first day covered by the portfolio.
   - **Date End** _(required)_: Enter the last day covered by the portfolio.
   - **Responsible**: automatically filled with the current user. Change if needed.
4. Optionally fill in the other fields:
   - **Owner**: Select the employee who is accountable for the portfolio.
   - **Department**: Select the department that is responsible for the portfolio.
   - **Parent Portfolio**: Select the portfolio that contains this portfolio. The period
     of this portfolio must stay within the period of the parent portfolio.
   - **Intake Deadline**: Enter the last day on which proposals are accepted.
   - **Envelope**: Enter the funding envelope. The total envelope of the sub-portfolios
     cannot exceed it.
   - On the **Health Thresholds** tab, adjust the **At-Risk Threshold (%)** and the
     **Off-Track Threshold (%)**. The at-risk threshold cannot exceed the off-track
     threshold.
5. Click **Save**.

## Post-Condition

- The record is listed under its title, and the title is searchable. Once a number is
  assigned, the name shows **number - title**.
- A new Portfolio record is created in **Draft** status.
- The document number (**Name**) still shows **/** — it is only assigned when the
  portfolio is approved and opened (see `05-approve`).
- When a **Parent Portfolio** is selected, the portfolio is listed on the
  **Sub-Portfolios** tab of the parent portfolio and counts toward its **Sub-Portfolio
  Envelope**.

## Related Views

- The **Cycles** smart button (`action_view_cycle`) opens the list of the decision
  cycles of the portfolio. It only navigates and changes nothing. Decision cycles are
  documented in `docs/portfolio_cycle/`.
