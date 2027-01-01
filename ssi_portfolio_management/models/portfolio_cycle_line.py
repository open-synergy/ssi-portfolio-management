# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.osv import expression
from odoo.tools import float_compare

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

    score_ids = fields.One2many(
        string="Scores",
        comodel_name="portfolio_cycle.score",
        inverse_name="line_id",
        help="Scores of the component, one for each criterion of the " "portfolio.",
    )
    score_total = fields.Float(
        string="Total Score",
        compute="_compute_score_total",
        store=True,
        compute_sudo=True,
        help="Weighted score of the component: the total of every score "
        "multiplied by the weight of its criterion.",
    )
    rank = fields.Integer(
        string="Rank",
        compute="_compute_rank",
        store=True,
        compute_sudo=True,
        help="Position of the component in the cycle, from the highest "
        "total score. A tie goes to the smaller requested amount.",
    )
    amount_cumulative = fields.Monetary(
        string="Cumulative Requested",
        currency_field="currency_id",
        compute="_compute_amount_cumulative",
        help="Total of the requested amounts of this component and of the "
        "components that rank above it.",
    )
    envelope_position = fields.Selection(
        string="Envelope Position",
        selection=[
            ("above", "Above Envelope Line"),
            ("below", "Below Envelope Line"),
        ],
        compute="_compute_envelope_position",
        store=True,
        compute_sudo=True,
        help="Above Envelope Line when the cumulative requested amount "
        "fits in the envelope of the portfolio, Below Envelope Line "
        "when it does not.",
    )

    def name_get(self):
        """Return ``cycle - component``.

        A missing part is replaced by ``/``.

        :return: list of ``(id, display name)`` tuples
        :rtype: list
        """
        result = []
        for record in self:
            name = "%s - %s" % (
                record.cycle_id.display_name or "/",
                record.component_id.display_name or "/",
            )
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(
        self, name="", args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Search by cycle or by component.

        :param name: text typed by the user
        :param args: extra domain
        :param operator: comparison operator requested by the caller
        :param limit: maximum number of records
        :param name_get_uid: user used to resolve the names
        :return: ids of the matching records
        """
        args = list(args or [])
        domain = []
        if name:
            connector = "&" if operator in expression.NEGATIVE_TERM_OPERATORS else "|"
            domain = [
                connector,
                ("cycle_id", operator, name),
                ("component_id", operator, name),
            ]
        return self._search(
            expression.AND([domain, args]),
            limit=limit,
            access_rights_uid=name_get_uid,
        )

    @api.depends("score_ids.score", "score_ids.weight")
    def _compute_score_total(self):
        """Total the scores multiplied by the weights of their criteria."""
        for record in self:
            result = 0.0
            for score in record.score_ids:
                result += score.score * score.weight / 100.0
            record.score_total = result

    def _get_rank_key(self):
        """Return the key that identifies this line in a ranking.

        A line shown in an unsaved form of a saved cycle is a virtual
        record that is not equal to the saved one, so lines are matched
        by this key and never by comparing recordsets.

        :return: database ID of the saved line, or the virtual ID of a
            line that is not saved yet
        """
        self.ensure_one()
        return self._origin.id or self.id

    def _get_ranked_lines(self):
        """Return the lines of the cycle in the order of their rank.

        The highest total score comes first, a tie goes to the smaller
        requested amount, and a remaining tie to the older line. This
        line replaces the line of the cycle that has the same key, so
        the values being edited are the ones that are ranked.

        :return: the sorted list of ``portfolio_cycle.line`` records
        """
        self.ensure_one()
        key = self._get_rank_key()
        lines = []
        for line in self.cycle_id.line_ids:
            if line._get_rank_key() != key:
                lines.append(line)
        lines.append(self)
        return sorted(
            lines,
            key=lambda r: (
                -r.score_total,
                r.amount_requested,
                r._origin.id or 0,
            ),
        )

    def _get_rank_position(self):
        """Find the position of this line and its cumulative amount.

        :return: tuple of the position (starting at 1) of this line in
            the ranking and the total of the requested amounts of this
            line and of the lines that rank above it
        """
        self.ensure_one()
        key = self._get_rank_key()
        position = 0
        cumulative = 0.0
        for line in self._get_ranked_lines():
            position += 1
            cumulative += line.amount_requested
            if line._get_rank_key() == key:
                break
        return position, cumulative

    @api.depends(
        "score_total",
        "amount_requested",
        "cycle_id.line_ids.score_total",
        "cycle_id.line_ids.amount_requested",
    )
    def _compute_rank(self):
        """Rank the line among the lines of its cycle."""
        for record in self:
            result = record._get_rank_position()[0]
            record.rank = result

    @api.depends(
        "score_total",
        "amount_requested",
        "cycle_id.line_ids.score_total",
        "cycle_id.line_ids.amount_requested",
    )
    def _compute_amount_cumulative(self):
        """Accumulate the requested amounts down the ranking."""
        for record in self:
            result = record._get_rank_position()[1]
            record.amount_cumulative = result

    @api.depends(
        "score_total",
        "amount_requested",
        "cycle_id.line_ids.score_total",
        "cycle_id.line_ids.amount_requested",
        "cycle_id.portfolio_id.amount_envelope",
    )
    def _compute_envelope_position(self):
        """Place the line above or below the envelope line."""
        for record in self:
            cumulative = record._get_rank_position()[1]
            envelope = record.cycle_id.portfolio_id.amount_envelope
            result = "below"
            if float_compare(cumulative, envelope, precision_digits=2) <= 0:
                result = "above"
            record.envelope_position = result

    def _prepare_copy_to_review_cycle(self, criteria):
        """Prepare the values of a copy of this line in a review cycle.

        The decision, the amounts and the reason are copied. The scores
        follow the criteria given: the score of a criterion is copied
        from this line, and a criterion that this line did not score
        gets 0.

        :param criteria: ``portfolio.criterion`` recordset of the
            portfolio, the criteria the new line is scored against
        :return: dict of values of the new ``portfolio_cycle.line``
        """
        self.ensure_one()
        scores = {score.criterion_id.id: score.score for score in self.score_ids}
        return {
            "component_id": self.component_id.id,
            "decision": self.decision,
            "amount_requested": self.amount_requested,
            "amount_allocated": self.amount_allocated,
            "reason": self.reason,
            "score_ids": [
                (
                    0,
                    0,
                    {
                        "criterion_id": criterion.id,
                        "score": scores.get(criterion.id, 0.0),
                    },
                )
                for criterion in criteria
            ],
        }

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
                error_message = (
                    _(
                        """
Context: Create or update cycle line
Database ID: %s
Problem: A component can be listed only once in a cycle.
Solution: Delete the duplicated line or select another component
"""
                    )
                    % (line.id,)
                )
                raise ValidationError(error_message)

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
