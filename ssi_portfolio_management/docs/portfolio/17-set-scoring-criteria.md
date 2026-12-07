# Set Scoring Criteria — Portfolio

> **Module:** `ssi_portfolio_management`\
> **Model:** `portfolio`\
> **Menu:** Portfolio Management > Portfolio > Portfolios\
> **Actor:** user in group `User` (`portfolio_user_group`)\
> **State:** `draft` → `draft`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**. The criteria are the yardstick of the scores, so they
  are locked as soon as the portfolio leaves **Draft**.
- **Access:** User is in group `User` (`portfolio_user_group`) or the higher `Validator`
  group, which includes it.

## Flow

1. Open the **Portfolio Management > Portfolio > Portfolios** menu.
2. Open the draft portfolio that needs scoring criteria.
3. Click the **Edit** button.
4. Open the **Scoring Criteria** tab.
5. Click **Add a line** and fill in the criterion:
   - **Name** _(required)_: Enter a short name, for example **Strategic Fit**.
   - **Weight (%)** _(required)_: Enter the share of the total score that the criterion
     carries. It must be greater than zero.
   - **Description**: Explain how a component is scored against the criterion.
6. Repeat step 5 for every criterion. The weights must add up to 100.
7. Click **Save**.

## Post-Condition

- The criteria are listed on the **Scoring Criteria** tab of the portfolio, in the order
  of their sequence.
- Status remains **Draft**.
- The portfolio can only be confirmed when the weights of its criteria add up to 100. A
  portfolio without criteria is confirmed as before and its cycles are not scored.
- Once the portfolio leaves **Draft**, the criteria can no longer be added, changed or
  deleted.
