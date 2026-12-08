# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError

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

    @api.constrains("plan_id", "date_start", "date_end")
    def _check_period_within_plan(self):
        """Reject portfolios whose period leaves the period of the plan.

        :raises ValidationError: when the condition method returns False
        """
        for record in self.sudo():
            if not record._check_period_within_plan_condition():
                error_message = """
Context: Set portfolio period
Database ID: %s
Problem: Portfolio period must be within its plan period.
Solution: Change the portfolio period to fit the plan period
""" % (
                    record.id,
                )
                raise ValidationError(_(error_message))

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
                error_message = """
Context: Set portfolio plan
Database ID: %s
Problem: A sub-portfolio must serve the same plan as its parent portfolio.
Solution: Select the plan of the parent portfolio
""" % (
                    record.id,
                )
                raise ValidationError(_(error_message))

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
        error_message = """
Context: Confirm portfolio
Database ID: %s
Problem: The company requires a strategy plan for every portfolio.
Solution: Select the plan that the portfolio serves before confirming
""" % (
            self.id,
        )
        raise UserError(_(error_message))
