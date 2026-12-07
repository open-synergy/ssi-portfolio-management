# Score Components — Decision Cycle

> **Module:** `ssi_portfolio_management`\
> **Model:** `portfolio_cycle`\
> **Menu:** Portfolio Management > Portfolio > Decision Cycles\
> **Actor:** user in group `User` (`portfolio_cycle_user_group`)\
> **State:** `draft` → `draft`\
> **Requires:** `03-load-candidates`\
> **Inline Actions:** `action_load_scores` (Load Scores)

## Pre-Condition

- **Record:** Status is **Draft**. The scores are locked as soon as the cycle leaves
  **Draft**.
- **Record:** The cycle has lines, one for each component to decide on (see
  `03-load-candidates`).
- **Data:** The portfolio of the cycle has scoring criteria (see
  `docs/portfolio/17-set-scoring-criteria.md`).
- **Access:** User is in group `User` (`portfolio_cycle_user_group`) or the higher
  `Validator` group, which includes it.

## Flow

1. Open the **Portfolio Management > Portfolio > Decision Cycles** menu.
2. Open the draft cycle that needs its scores.
3. Click the **Edit** button.
4. Open the **Scoring** tab.
5. When a line was added by hand and does not have a score for every criterion yet,
   click **Load Scores** to give it a score of 0 for each criterion it is missing. Lines
   that came from **Load Candidates** already have them, so this step can be skipped.
6. Click the line of the component to score. A dialog opens with the criteria of the
   portfolio.
7. Click the **Score** of each criterion and enter a score from 0 to 100.
8. Click **Save** on the dialog.
9. Repeat steps 6 to 8 for every line.
10. Click **Save**.

## Post-Condition

- Every line shows its **Total Score**, the sum of each score multiplied by the weight
  of its criterion divided by 100.
- The lines are ranked on the **Scoring** tab from the highest total score. A tie goes
  to the smaller requested amount.
- **Cumulative Requested** adds up the requested amounts down the ranking. A line whose
  cumulative amount fits in the envelope of the portfolio is **Above Envelope Line**,
  the others are **Below Envelope Line**.
- Status remains **Draft**. The decision on each line is still taken by hand: the rank
  only helps to prioritise.
- A cycle of a portfolio with criteria cannot be confirmed while a line has no score for
  a criterion.
