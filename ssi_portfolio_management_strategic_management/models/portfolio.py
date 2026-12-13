# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools import float_compare

from odoo.addons.ssi_decorator import ssi_decorator


class Portfolio(models.Model):
    _name = "portfolio"
    _inherit = ["portfolio"]

    # Extension of the portfolio with the strategy plan that it serves.
    # The period of the portfolio stays within the period of the plan and
    # a sub-portfolio serves the same plan as its parent portfolio. The
    # plan is not required: a portfolio can also exist without a plan,
    # which keeps the portfolio data of a database without strategy
    # intact (see the adoption hook).

    plan_id = fields.Many2one(
        string="Plan",
        comodel_name="strategy_plan",
        ondelete="restrict",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Strategy plan that this portfolio serves. The period of "
        "the portfolio must stay within the period of the plan.",
    )

    objective_target_ids = fields.One2many(
        string="Objective Composition Targets",
        comodel_name="portfolio.objective_target",
        inverse_name="portfolio_id",
        readonly=True,
        states={
            "draft": [("readonly", False)],
            "open": [("readonly", False)],
        },
        help="Share of the allocation that the portfolio aims to spend "
        "on each objective of its plan. They can be changed while the "
        "portfolio is a draft or in progress, and they cannot add up to "
        "more than 100%.",
    )
    is_objective_composition_off = fields.Boolean(
        string="Off Objective Composition Target",
        compute="_compute_is_objective_composition_off",
        compute_sudo=True,
        help="Ticked when the actual share of an objective differs from "
        "its target by more than the composition tolerance.",
    )

    @api.depends("objective_target_ids.deviation", "composition_tolerance")
    def _compute_is_objective_composition_off(self):
        """Flag an objective whose deviation is above the tolerance."""
        for record in self:
            result = False
            for target in record.objective_target_ids:
                if (
                    float_compare(
                        target.deviation,
                        record.composition_tolerance,
                        precision_digits=2,
                    )
                    > 0
                ):
                    result = True
            record.is_objective_composition_off = result

    def _get_objective_actual_percent(self, objective):
        """Return the share of the allocation that serves one objective.

        The total is the allocation of the lines decided Keep or Improve
        in the latest completed cycle. The allocation of a component is
        divided equally over its objectives, so a component without an
        objective serves none of them but still counts in the total.

        :param objective: ``strategy_objective`` record to look at
        :return: percentage between 0 and 100, 0 when nothing is allocated
        """
        result = 0.0
        for record in self:
            lines = record._get_latest_done_cycle().line_ids.filtered(
                lambda r: r.decision in ("keep", "improve")
            )
            total = sum(lines.mapped("amount_allocated"))
            part = 0.0
            for line in lines:
                objectives = line.component_id.objective_ids
                if objective in objectives:
                    part += line.amount_allocated / len(objectives)
            if total:
                result = part * 100.0 / total
        return result

    def _check_objective_target_editable(self):
        """Reject changing the targets of portfolios that are closed.

        The targets can be changed while the portfolio is a draft or in
        progress only.

        :raises UserError: when a portfolio is neither a draft nor open
        """
        for record in self:
            if record.state not in ("draft", "open"):
                raise UserError(
                    _(
                        """
Context: Change objective composition targets
Database ID: %s
Problem: The targets can only be changed while the portfolio is a draft or open.
Solution: Restart the portfolio to draft before changing its targets
"""
                    )
                    % (record.id,)
                )

    @api.constrains("plan_id")
    def _check_objective_target_plan(self):
        """Reject a plan that does not fit the objectives of the targets.

        :raises ValidationError: when a target of the portfolio is about
            an objective that is not an objective of the new plan
        """
        self.sudo().mapped("objective_target_ids")._check_objective_plan()

    @api.constrains("plan_id", "date_start", "date_end")
    def _check_period_within_plan(self):
        """Reject portfolios whose period leaves the period of the plan.

        :raises ValidationError: when the condition method returns False
        """
        for record in self.sudo():
            if not record._check_period_within_plan_condition():
                error_message = (
                    _(
                        """
Context: Set portfolio period
Database ID: %s
Problem: Portfolio period must be within its plan period.
Solution: Change the portfolio period to fit the plan period
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_period_within_plan_condition(self):
        """Tell whether the period is inside the period of the plan.

        Extension point: override to relax or tighten the rule.

        :return: True when there is no plan or the period of the
            portfolio is inside the period of the plan
        """
        self.ensure_one()
        plan = self.plan_id
        if not plan:
            return True
        return self.date_start >= plan.date_start and self.date_end <= plan.date_end

    @api.constrains("plan_id", "parent_id")
    def _check_plan_parent(self):
        """Reject sub-portfolios that serve another plan than the parent.

        Both the changed portfolios and their sub-portfolios are
        checked, so that changing the plan of a parent is rejected when
        a sub-portfolio would serve another plan.

        :raises ValidationError: when the condition method returns False
        """
        for record in (self | self.mapped("child_ids")).sudo():
            if not record._check_plan_parent_condition():
                error_message = (
                    _(
                        """
Context: Set portfolio plan
Database ID: %s
Problem: A sub-portfolio must serve the same plan as its parent portfolio.
Solution: Select the plan of the parent portfolio
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_plan_parent_condition(self):
        """Tell whether the plan is the plan of the parent portfolio.

        Extension point: override to relax or tighten the rule.

        :return: True when there is no parent portfolio or the plan is
            the plan of the parent portfolio
        """
        self.ensure_one()
        if not self.parent_id:
            return True
        return self.plan_id == self.parent_id.plan_id

    @ssi_decorator.pre_confirm_check()
    def _30_check_plan_required(self):
        """Reject confirming a portfolio without plan when it is required.

        The company decides through ``portfolio_plan_required``. The
        check runs in the ``pre_confirm_check`` slot, so a rejected
        portfolio stays a draft.

        :raises UserError: when the company requires a plan and the
            portfolio has none
        """
        self.ensure_one()
        if not self.company_id.portfolio_plan_required or self.plan_id:
            return
        error_message = (
            _(
                """
Context: Confirm portfolio
Database ID: %s
Problem: The company requires a strategy plan for every portfolio.
Solution: Select the plan that the portfolio serves before confirming
"""
            )
            % (self.id,)
        )
        raise UserError(error_message)
