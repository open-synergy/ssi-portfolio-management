# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

#: Decisions that can be taken on a component in a cycle.
DECISION_SELECTION = [
    ("keep", "Keep"),
    ("improve", "Improve"),
    ("merge", "Merge"),
    ("defer", "Defer"),
    ("stop", "Stop"),
]


class PortfolioCycleLine(models.Model):
    """Represents the decision taken on one component in a cycle.

    A line holds the decision, the amount requested and the amount
    allocated for one component. The lines are the history of the
    decisions of the portfolio: they can be created, changed and deleted
    only while their cycle is a draft, so the decisions of a cycle that
    went on can never be overwritten.
    """

    _name = "portfolio_cycle.line"
    _description = "Portfolio Cycle - Decision Line"
    _order = "cycle_id, id"

    cycle_id = fields.Many2one(
        string="Cycle",
        comodel_name="portfolio_cycle",
        required=True,
        ondelete="cascade",
        help="Cycle that this decision belongs to.",
    )
    component_id = fields.Many2one(
        string="Component",
        comodel_name="portfolio_component",
        required=True,
        ondelete="restrict",
        domain="[('state', 'not in', ['cancel', 'terminate'])]",
        help="Component that the decision is about. A component can be "
        "listed only once in a cycle.",
    )
    decision = fields.Selection(
        string="Decision",
        selection=DECISION_SELECTION,
        help="Decision taken on the component in this cycle. Every line "
        "needs a decision before the cycle can be confirmed.",
    )
    currency_id = fields.Many2one(
        string="Currency",
        comodel_name="res.currency",
        related="cycle_id.portfolio_id.currency_id",
        readonly=True,
        help="Currency of the portfolio, used for the amounts.",
    )
    amount_requested = fields.Monetary(
        string="Requested",
        currency_field="currency_id",
        default=0.0,
        help="Amount that is requested for the component.",
    )
    amount_allocated = fields.Monetary(
        string="Allocated",
        currency_field="currency_id",
        default=0.0,
        help="Amount that is allocated to the component. The total of "
        "the cycle cannot exceed the envelope of the portfolio.",
    )
    reason = fields.Text(
        string="Reason",
        help="Reason behind the decision.",
    )
    is_late_proposal = fields.Boolean(
        string="Late Proposal",
        related="component_id.is_late_proposal",
        store=True,
        help="Ticked when the component was proposed after the intake "
        "deadline of its portfolio.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        """Create lines, only in cycles that are still drafts.

        :param vals_list: list of values of the new lines
        :return: the created lines
        :raises UserError: when the cycle of a line is not a draft
        """
        cycle_ids = {vals["cycle_id"] for vals in vals_list if vals.get("cycle_id")}
        cycles = self.env["portfolio_cycle"].sudo().browse(cycle_ids)
        cycles._check_lines_editable()
        return super().create(vals_list)

    def write(self, vals):
        """Change lines, only in cycles that are still drafts.

        The recompute of the stored fields does not pass here, it writes
        through the private ``_write``.

        :param vals: values to write
        :return: result of the parent ``write``
        :raises UserError: when the cycle of a line is not a draft
        """
        self.sudo().mapped("cycle_id")._check_lines_editable()
        return super().write(vals)

    def unlink(self):
        """Delete lines, only in cycles that are still drafts.

        :return: result of the parent ``unlink``
        :raises UserError: when the cycle of a line is not a draft
        """
        self.sudo().mapped("cycle_id")._check_lines_editable()
        return super().unlink()

    @api.constrains("cycle_id", "component_id")
    def _check_unique_component(self):
        """Reject a component that is listed twice in the same cycle.

        :raises ValidationError: when the condition method returns False
        """
        for line in self.sudo():
            if not line._check_unique_component_condition():
                error_message = """
Context: Create or update cycle line
Database ID: %s
Problem: A component can be listed only once in a cycle.
Solution: Delete the duplicated line or select another component
""" % (
                    line.id,
                )
                raise ValidationError(_(error_message))

    def _check_unique_component_condition(self):
        """Tell whether the component is listed once in the cycle.

        Extension point: override to relax or tighten the rule.

        :return: True when no other line of the cycle has the same
            component
        """
        self.ensure_one()
        count = self.search_count(
            [
                ("cycle_id", "=", self.cycle_id.id),
                ("component_id", "=", self.component_id.id),
            ]
        )
        return count <= 1
