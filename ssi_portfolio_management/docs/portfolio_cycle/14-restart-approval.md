# Restart Approval Process — Decision Cycle

> **Module:** `ssi_portfolio_management`\
> **Model:** `portfolio_cycle`\
> **Menu:** Portfolio Management > Portfolio > Decision Cycles\
> **Actor:** user in group `Validator` (`portfolio_cycle_validator_group`)\
> **Requires:** `04-confirm`

## Pre-Condition

- **Record:** Status is **Waiting for Approval**.
- **Record:** No `approval.template` is currently assigned to the cycle
  (`approval_template_id` is empty) — for example when the cycle got stuck in **Waiting
  for Approval** because no template matched when it was confirmed.
- **Config:** An active `policy.template` for `portfolio_cycle` grants
  `restart_approval_ok` for state `confirm` to the actor's group, under the condition
  above.
- **Config:** An active `approval.template` for `portfolio_cycle` exists to be matched.
- **Access:** User is in group `Validator` (`portfolio_cycle_validator_group`).

## Flow

1. Open the **Portfolio Management > Portfolio > Decision Cycles** menu.
2. Open the cycle whose approval process needs to be (re)prepared.
3. Click the **Restart Approval Process** button in the header.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- Any existing approval records for this cycle are removed.
- A matching `approval.template` is (re-)assigned to `approval_template_id`, and new
  approval records are created for each approver level defined by that template —
  without changing the cycle's status.
