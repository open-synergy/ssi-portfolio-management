# Set Composition Target — Portfolio

> **Module:** `ssi_portfolio_management`\
> **Model:** `portfolio`\
> **Menu:** Portfolio Management > Portfolio > Portfolios\
> **Actor:** user in group `User` (`portfolio_user_group`)\
> **State:** `draft` → `draft`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft** or **On Progress**. The composition fields are locked
  in every other status.
- **Access:** User is in group `User` (`portfolio_user_group`) or the higher `Validator`
  group, which includes it.

## Flow

1. Open the **Portfolio Management > Portfolio > Portfolios** menu.
2. Open the portfolio that needs a composition target.
3. Click the **Edit** button.
4. Open the **Composition** tab.
5. Fill in the target:
   - **Target Run (%)**: Enter the share of the allocation that should go to Run work,
     for example **60**.
   - **Target Improve (%)**: Enter the share that should go to Improve work, for example
     **40**. The two targets must add up to 100. Leave both at 0 to set no target.
   - **Composition Tolerance (points)**: Enter how many percentage points the actual
     composition may differ from the target. It is **5** by default.
6. Fill in the periodic review:
   - **Review Interval (months)**: Enter the number of months between two reviews, for
     example **6**. Leave it at **0** for a portfolio without a review schedule.
7. Click **Save**.

## Post-Condition

- The targets, the tolerance and the review interval are saved on the **Composition**
  tab.
- Status remains the same as before.
- **Actual Run (%)** and **Actual Improve (%)** show the share of the allocation of the
  latest completed decision cycle that goes to Run and Improve components. Only the
  lines decided **Keep** or **Improve** count, and both shares are 0 while nothing is
  allocated.
- **Composition Deviation (points)** shows the largest gap between the target and the
  actual shares, and **Off Composition Target** is ticked when the gap is above the
  tolerance. Without a target the deviation is 0.
- **Last Decision Date** shows the decision date of the latest completed cycle, and
  **Next Review Date** adds the review interval to it. It stays empty without a review
  interval or without a completed cycle. The **Review Due** filter of the portfolio list
  finds the open portfolios whose next review date has come.
- Targets that do not add up to 100 are rejected when saving.
