# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class PortfolioCycle(models.Model):
    _name = "portfolio_cycle"
    _inherit = ["portfolio_cycle"]

    # Extension of the decision cycle with the strategy review that it
    # follows up: a rebalancing cycle opened from a review points back to
    # that review. The review has to be a review of the plan of the
    # portfolio.

    plan_id = fields.Many2one(
        string="Plan",
        comodel_name="strategy_plan",
        related="portfolio_id.plan_id",
        readonly=True,
        help="Strategy plan that the portfolio of this cycle serves.",
    )
    review_id = fields.Many2one(
        string="Strategy Review",
        comodel_name="strategy_review",
        ondelete="set null",
        copy=False,
        domain="[('plan_id', '=', plan_id)]",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Strategy review that this cycle follows up. It must be a "
        "review of the plan of the portfolio.",
    )

    @api.constrains("review_id", "portfolio_id")
    def _check_review_plan(self):
        """Reject a review of another plan than the plan of the portfolio.

        :raises ValidationError: when the plan of the review is not the
            plan of the portfolio
        """
        for record in self.sudo().filtered(lambda r: r.review_id):
            if record.review_id.plan_id != record.portfolio_id.plan_id:
                raise ValidationError(
                    _(
                        """
Context: Set cycle strategy review
Database ID: %s
Problem: The review must be a review of the plan of the portfolio.
Solution: Select a review of the plan that the portfolio serves
"""
                    )
                    % (record.id,)
                )
