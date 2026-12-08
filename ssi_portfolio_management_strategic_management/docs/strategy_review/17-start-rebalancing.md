# Start Rebalancing — Strategy Review

> **Module:** `ssi_portfolio_management_strategic_management`\
> **Extends:** `ssi_strategic_management`\
> **Model:** `strategy_review`\
> **Menu:** Strategic Management > Monitoring > Reviews\
> **Actor:** user in group `User` of the decision cycle (`portfolio_cycle_user_group`)\
> **Requires:** `04-confirm`

## Pre-Condition

- **Module:** `ssi_portfolio_management_strategic_management` is installed.
- **Record:** Status is **Waiting for Approval** or **Done**. In **Draft** the button is
  not shown, and calling the action anyway is rejected with an error.
- **Data:** The plan of the review has at least one portfolio that is **On Progress**.
  When the review has a **Department**, only the portfolios of that department count.
- **Access:** User is in group `User` of the decision cycle
  (`portfolio_cycle_user_group`) or the higher `Validator` group, which includes it.

## Flow

1. Open the **Strategic Management > Monitoring > Reviews** menu.
2. Open the review to follow up.
3. Click the **Start Rebalancing** button.

## Post-Condition

- The list of the new decision cycles opens. There is one cycle of the type **Periodic
  Review / Rebalancing** for every portfolio that is **On Progress** and serves the plan
  of the review (and the department of the review, when it has one). Each cycle is a
  draft dated today, carries the review in its **Strategy Review** field and starts from
  the latest decisions of its portfolio, so only the changes have to be entered.
- A portfolio that already has a cycle tied to this review gets no second one, so
  clicking the button again creates nothing.
- On the review, the **Cycles** smart button (`action_view_cycle`) shows the number of
  cycles tied to it and opens them.
- The earlier cycles of the portfolio stay as they were.
