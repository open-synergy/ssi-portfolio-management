# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, models
from odoo.exceptions import ValidationError


class PortfolioCycle(models.Model):
    _name = "portfolio_cycle"
    _inherit = [
        "portfolio_cycle",
        "mixin.single_operating_unit",
    ]

    # Extension of the decision cycle with a single operating unit. The
    # cycle takes the operating unit of its portfolio instead of the
    # default one of the user: on creation (unless the operating unit is
    # given explicitly) and when the portfolio changes on the form. When
    # both the cycle and its portfolio have an operating unit, the two
    # must be the same. The lines and the scores of the cycle have no
    # operating unit of their own: the record rules of this module scope
    # them through the operating unit of the cycle.

    @api.model_create_multi
    def create(self, vals_list):
        """Create cycles that take the operating unit of the portfolio.

        An operating unit given in the values is kept as is, so that the
        constraint of the cycle can judge it. Otherwise the cycle takes
        the operating unit of its portfolio instead of the default
        operating unit of the user who creates it.

        :param vals_list: list of dictionaries of values for ``create()``
        :return: the created cycles
        """
        for vals in vals_list:
            if vals.get("portfolio_id") and "operating_unit_id" not in vals:
                portfolio = self.env["portfolio"].browse(vals["portfolio_id"])
                vals["operating_unit_id"] = portfolio.operating_unit_id.id
        return super().create(vals_list)

    @api.onchange("portfolio_id")
    def onchange_operating_unit_id(self):
        """Fill the operating unit with the one of the portfolio."""
        self.operating_unit_id = self.portfolio_id.operating_unit_id

    @api.constrains("operating_unit_id", "portfolio_id")
    def _check_operating_unit_portfolio(self):
        """Reject a cycle whose operating unit differs from the portfolio.

        :raises ValidationError: when the condition method returns False
        """
        for record in self.sudo():
            if not record._check_operating_unit_portfolio_condition():
                error_message = (
                    _(
                        """
Context: Set the operating unit of a portfolio cycle
Database ID: %s
Problem: The operating unit of the cycle must be the operating unit """
                        """of its portfolio.
Solution: Select the operating unit of the portfolio, or change the """
                        """portfolio of the cycle
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_operating_unit_portfolio_condition(self):
        """Tell whether the operating unit matches the one of the portfolio.

        Extension point: override to relax or tighten the rule.

        :return: True when the cycle or its portfolio has no operating
            unit, or when both have the same operating unit
        """
        self.ensure_one()
        portfolio_unit = self.portfolio_id.operating_unit_id
        if not (self.operating_unit_id and portfolio_unit):
            return True
        return self.operating_unit_id == portfolio_unit
