# Copy Run Components — Portfolio

> **Module:** `ssi_portfolio_management`\
> **Model:** `portfolio`\
> **Menu:** Portfolio Management > Portfolio > Portfolios\
> **Actor:** user in group `User` (`portfolio_user_group`)\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft** or **On Progress**.
- **Record:** The **Previous Portfolio** field is filled in. It is on the header of the
  form and lists the portfolios of the same company, except the portfolio itself.
- **Data:** The previous portfolio has components whose **Portfolio Mode** is **Run**
  and whose status is neither **Cancelled** nor **Terminated**. Components that were
  already copied into this portfolio are skipped.
- **Access:** User is in group `User` (`portfolio_user_group`) or the higher `Validator`
  group, which includes it.

## Flow

1. Open the **Portfolio Management > Portfolio > Portfolios** menu.
2. Open the portfolio that receives the components.
3. Open the **Components** tab.
4. Click **Copy Run Components**.

## Post-Condition

- Every qualifying component of the previous portfolio is listed on the **Components**
  tab as a new component in **Draft** status. Its milestones and logic lines are copied
  with it, the milestones are not marked as done, and its period is the period of this
  portfolio.
- Each new component remembers the component it was copied from (**Copied From**), and
  its **Proposal Date** shows today.
- Clicking the button again does not create duplicates: components that were already
  copied are skipped.
- The previous portfolio and its components are not changed.
