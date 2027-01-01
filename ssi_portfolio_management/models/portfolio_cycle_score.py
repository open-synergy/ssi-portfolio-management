# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.osv import expression


class PortfolioCycleScore(models.Model):
    """Represents the score of one component against one criterion.

    A score belongs to a line of a cycle and to a criterion of the
    portfolio. The weight of the criterion is copied next to it so that
    the total score of the line follows the weights that were in force.
    Like the lines, the scores can be created, changed and deleted only
    while their cycle is a draft.
    """

    _name = "portfolio_cycle.score"
    _description = "Portfolio Cycle - Score"
    _order = "cycle_id, line_id, criterion_id"

    line_id = fields.Many2one(
        string="Decision Line",
        comodel_name="portfolio_cycle.line",
        required=True,
        ondelete="cascade",
        help="Line of the cycle that this score belongs to.",
    )
    cycle_id = fields.Many2one(
        string="Cycle",
        comodel_name="portfolio_cycle",
        related="line_id.cycle_id",
        store=True,
        index=True,
        ondelete="cascade",
        help="Cycle that this score belongs to. It follows the line.",
    )
    criterion_id = fields.Many2one(
        string="Criterion",
        comodel_name="portfolio.criterion",
        required=True,
        ondelete="restrict",
        help="Criterion that the component is scored against. A "
        "criterion can be scored only once for a line.",
    )
    weight = fields.Float(
        string="Weight (%)",
        related="criterion_id.weight",
        store=True,
        help="Weight of the criterion in the total score.",
    )
    score = fields.Float(
        string="Score",
        default=0.0,
        help="Score of the component for the criterion, from 0 to 100.",
    )

    def name_get(self):
        """Return ``decision line - criterion``.

        A missing part is replaced by ``/``.

        :return: list of ``(id, display name)`` tuples
        :rtype: list
        """
        result = []
        for record in self:
            name = "%s - %s" % (
                record.line_id.display_name or "/",
                record.criterion_id.display_name or "/",
            )
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(
        self, name="", args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Search by decision line or by criterion.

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
                ("line_id", operator, name),
                ("criterion_id", operator, name),
            ]
        return self._search(
            expression.AND([domain, args]),
            limit=limit,
            access_rights_uid=name_get_uid,
        )

    @api.model_create_multi
    def create(self, vals_list):
        """Create scores, only in cycles that are still drafts.

        :param vals_list: list of values of the new scores
        :return: the created scores
        :raises UserError: when the cycle of a score is not a draft
        """
        line_ids = {vals["line_id"] for vals in vals_list if vals.get("line_id")}
        lines = self.env["portfolio_cycle.line"].sudo().browse(line_ids)
        lines.mapped("cycle_id")._check_lines_editable()
        return super().create(vals_list)

    def write(self, vals):
        """Change scores, only in cycles that are still drafts.

        The recompute of the stored fields does not pass here, it writes
        through the private ``_write``.

        :param vals: values to write
        :return: result of the parent ``write``
        :raises UserError: when the cycle of a score is not a draft
        """
        self.sudo().mapped("cycle_id")._check_lines_editable()
        return super().write(vals)

    def unlink(self):
        """Delete scores, only in cycles that are still drafts.

        :return: result of the parent ``unlink``
        :raises UserError: when the cycle of a score is not a draft
        """
        self.sudo().mapped("cycle_id")._check_lines_editable()
        return super().unlink()

    @api.constrains("score")
    def _check_score_range(self):
        """Reject a score outside the range from 0 to 100.

        :raises ValidationError: when the condition method returns False
        """
        for score in self.sudo():
            if not score._check_score_range_condition():
                error_message = (
                    _(
                        """
Context: Create or update score
Database ID: %s
Problem: A score must be between 0 and 100.
Solution: Enter a score from 0 to 100
"""
                    )
                    % (score.id,)
                )
                raise ValidationError(error_message)

    def _check_score_range_condition(self):
        """Tell whether the score is inside the range from 0 to 100.

        Extension point: override to relax or tighten the rule.

        :return: True when the score is between 0 and 100
        """
        self.ensure_one()
        return 0.0 <= self.score <= 100.0

    @api.constrains("line_id", "criterion_id")
    def _check_unique_criterion(self):
        """Reject a criterion that is scored twice for the same line.

        :raises ValidationError: when the condition method returns False
        """
        for score in self.sudo():
            if not score._check_unique_criterion_condition():
                error_message = (
                    _(
                        """
Context: Create or update score
Database ID: %s
Problem: A criterion can be scored only once for a line.
Solution: Delete the duplicated score or select another criterion
"""
                    )
                    % (score.id,)
                )
                raise ValidationError(error_message)

    def _check_unique_criterion_condition(self):
        """Tell whether the criterion is scored once for the line.

        Extension point: override to relax or tighten the rule.

        :return: True when no other score of the line has the same
            criterion
        """
        self.ensure_one()
        count = self.search_count(
            [
                ("line_id", "=", self.line_id.id),
                ("criterion_id", "=", self.criterion_id.id),
            ]
        )
        return count <= 1
