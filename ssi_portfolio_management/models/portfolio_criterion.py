# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class PortfolioCriterion(models.Model):
    """Represents one weighted scoring criterion of a portfolio.

    The criteria are the yardstick that the components of the portfolio
    are scored against in every decision cycle. They can be created,
    changed and deleted only while the portfolio is a draft, so the
    yardstick is fixed before any proposal is decided.
    """

    _name = "portfolio.criterion"
    _description = "Portfolio - Scoring Criterion"
    _order = "portfolio_id, sequence, id"

    portfolio_id = fields.Many2one(
        string="Portfolio",
        comodel_name="portfolio",
        required=True,
        ondelete="cascade",
        help="Portfolio that this criterion belongs to.",
    )
    sequence = fields.Integer(
        string="Sequence",
        default=10,
        help="Order of the criterion inside the portfolio.",
    )
    name = fields.Char(
        string="Name",
        required=True,
        help="Short name of the criterion.",
    )
    weight = fields.Float(
        string="Weight (%)",
        help="Share of the total score that this criterion carries. The "
        "weights of the criteria must add up to 100% before the "
        "portfolio can be confirmed.",
    )
    description = fields.Text(
        string="Description",
        help="How a component is scored against this criterion.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        """Create criteria, only in portfolios that are still drafts.

        :param vals_list: list of values of the new criteria
        :return: the created criteria
        :raises UserError: when the portfolio of a criterion is not a
            draft
        """
        portfolio_ids = {
            vals["portfolio_id"] for vals in vals_list if vals.get("portfolio_id")
        }
        portfolios = self.env["portfolio"].sudo().browse(portfolio_ids)
        portfolios._check_criteria_editable()
        return super().create(vals_list)

    def write(self, vals):
        """Change criteria, only in portfolios that are still drafts.

        :param vals: values to write
        :return: result of the parent ``write``
        :raises UserError: when the portfolio of a criterion is not a
            draft
        """
        self.sudo().mapped("portfolio_id")._check_criteria_editable()
        return super().write(vals)

    def unlink(self):
        """Delete criteria, only in portfolios that are still drafts.

        :return: result of the parent ``unlink``
        :raises UserError: when the portfolio of a criterion is not a
            draft
        """
        self.sudo().mapped("portfolio_id")._check_criteria_editable()
        return super().unlink()

    @api.constrains("weight")
    def _check_weight_positive(self):
        """Reject a criterion whose weight is not above zero.

        :raises ValidationError: when the condition method returns False
        """
        for criterion in self.sudo():
            if not criterion._check_weight_positive_condition():
                error_message = (
                    _(
                        """
Context: Create or update criterion
Database ID: %s
Problem: The weight of a criterion must be greater than zero.
Solution: Enter a weight above zero or delete the criterion
"""
                    )
                    % (criterion.id,)
                )
                raise ValidationError(error_message)

    def _check_weight_positive_condition(self):
        """Tell whether the weight is above zero.

        Extension point: override to relax or tighten the rule.

        :return: True when the weight is greater than zero
        """
        self.ensure_one()
        return self.weight > 0.0
