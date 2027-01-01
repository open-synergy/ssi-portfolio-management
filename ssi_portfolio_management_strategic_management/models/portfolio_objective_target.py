# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.osv import expression
from odoo.tools import float_compare


class PortfolioObjectiveTarget(models.Model):
    """Represents the target share of one objective in a portfolio.

    The target says which share of the allocation of the portfolio
    should serve one objective of the strategy plan of the portfolio.
    The actual share is read from the latest completed decision cycle:
    the allocation of a component is divided equally over the objectives
    of the component, and the share of an objective is its part of the
    total allocation of the cycle. The deviation is the absolute gap
    between the target and the actual share. The targets can be created,
    changed and deleted only while the portfolio is a draft or in
    progress.
    """

    _name = "portfolio.objective_target"
    _description = "Portfolio - Objective Composition Target"
    _order = "portfolio_id, id"

    portfolio_id = fields.Many2one(
        string="Portfolio",
        comodel_name="portfolio",
        required=True,
        ondelete="cascade",
        help="Portfolio that this target belongs to.",
    )
    objective_id = fields.Many2one(
        string="Objective",
        comodel_name="strategy_objective",
        required=True,
        ondelete="restrict",
        help="Objective of the plan of the portfolio that the target is "
        "about. An objective can be listed only once in a portfolio.",
    )
    target_percent = fields.Float(
        string="Target (%)",
        help="Share of the allocation that the portfolio aims to spend "
        "on this objective, between 0 and 100. The targets of a "
        "portfolio cannot add up to more than 100.",
    )
    actual_percent = fields.Float(
        string="Actual (%)",
        compute="_compute_actual_percent",
        compute_sudo=True,
        help="Share of the allocation of the latest completed cycle that "
        "serves this objective. Only the lines decided Keep or Improve "
        "count, and the allocation of a component is divided equally "
        "over its objectives. It is 0 when nothing is allocated.",
    )
    deviation = fields.Float(
        string="Deviation (points)",
        compute="_compute_deviation",
        compute_sudo=True,
        help="Absolute difference, in percentage points, between the "
        "target and the actual share.",
    )

    def name_get(self):
        """Return ``portfolio - objective`` for each target.

        An empty part is shown as ``/``.

        :return: list of ``(id, display name)`` tuples
        :rtype: list
        """
        result = []
        for record in self:
            name = "%s - %s" % (
                record.portfolio_id.display_name or "/",
                record.objective_id.display_name or "/",
            )
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(
        self, name="", args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Search by portfolio or by objective.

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
                ("portfolio_id", operator, name),
                ("objective_id", operator, name),
            ]
        return self._search(
            expression.AND([domain, args]),
            limit=limit,
            access_rights_uid=name_get_uid,
        )

    @api.depends(
        "objective_id",
        "portfolio_id.cycle_ids.state",
        "portfolio_id.cycle_ids.date_decision",
        "portfolio_id.cycle_ids.line_ids.decision",
        "portfolio_id.cycle_ids.line_ids.amount_allocated",
        "portfolio_id.cycle_ids.line_ids.component_id.objective_ids",
    )
    def _compute_actual_percent(self):
        """Take the share of the objective in the latest completed cycle."""
        for record in self:
            record.actual_percent = record.portfolio_id._get_objective_actual_percent(
                record.objective_id
            )

    @api.depends("target_percent", "actual_percent")
    def _compute_deviation(self):
        """Take the absolute gap between the target and the actual share."""
        for record in self:
            record.deviation = abs(record.target_percent - record.actual_percent)

    @api.model_create_multi
    def create(self, vals_list):
        """Create targets, only in portfolios that are draft or open.

        :param vals_list: list of values of the new targets
        :return: the created targets
        :raises UserError: when the portfolio of a target is not a draft
            or in progress
        """
        portfolio_ids = {
            vals["portfolio_id"] for vals in vals_list if vals.get("portfolio_id")
        }
        portfolios = self.env["portfolio"].sudo().browse(portfolio_ids)
        portfolios._check_objective_target_editable()
        return super().create(vals_list)

    def write(self, vals):
        """Change targets, only in portfolios that are draft or open.

        :param vals: values to write
        :return: result of the parent ``write``
        :raises UserError: when the portfolio of a target is not a draft
            or in progress
        """
        self.sudo().mapped("portfolio_id")._check_objective_target_editable()
        return super().write(vals)

    def unlink(self):
        """Delete targets, only in portfolios that are draft or open.

        :return: result of the parent ``unlink``
        :raises UserError: when the portfolio of a target is not a draft
            or in progress
        """
        self.sudo().mapped("portfolio_id")._check_objective_target_editable()
        return super().unlink()

    @api.constrains("target_percent")
    def _check_target_percent_range(self):
        """Reject a target that is not between 0 and 100.

        :raises ValidationError: when a target is below 0 or above 100
        """
        for record in self:
            if record.target_percent < 0.0 or record.target_percent > 100.0:
                raise ValidationError(
                    _(
                        """
Context: Set objective composition target
Database ID: %s
Problem: The target of an objective must be between 0 and 100.
Solution: Enter a target between 0 and 100
"""
                    )
                    % (record.id,)
                )

    @api.constrains("portfolio_id", "objective_id")
    def _check_objective_plan(self):
        """Reject an objective that is not an objective of the plan.

        The plan is the plan of the portfolio. A portfolio without a
        plan has no objective to aim at.

        :raises ValidationError: when the objective belongs to another
            plan than the plan of the portfolio
        """
        for record in self.sudo():
            if record.objective_id.plan_id != record.portfolio_id.plan_id:
                raise ValidationError(
                    _(
                        """
Context: Set objective composition target
Database ID: %s
Problem: The objective must belong to the plan of the portfolio.
Solution: Select an objective of the plan that the portfolio serves
"""
                    )
                    % (record.id,)
                )

    @api.constrains("portfolio_id", "objective_id")
    def _check_objective_unique(self):
        """Reject a second target for the same objective of a portfolio.

        :raises ValidationError: when the objective already has a target
            in the portfolio
        """
        for record in self.sudo():
            same = record.portfolio_id.objective_target_ids.filtered(
                lambda r, record=record: r.objective_id == record.objective_id
            )
            if len(same) > 1:
                raise ValidationError(
                    _(
                        """
Context: Set objective composition target
Database ID: %s
Problem: An objective can have only one target in a portfolio.
Solution: Change the existing target of the objective instead
"""
                    )
                    % (record.id,)
                )

    @api.constrains("portfolio_id", "target_percent")
    def _check_target_total(self):
        """Reject targets that add up to more than 100.

        :raises ValidationError: when the targets of a portfolio add up
            to more than 100
        """
        for portfolio in self.sudo().mapped("portfolio_id"):
            total = sum(portfolio.objective_target_ids.mapped("target_percent"))
            if float_compare(total, 100.0, precision_digits=2) > 0:
                raise ValidationError(
                    _(
                        """
Context: Set objective composition target
Database ID: %s
Problem: The targets of the objectives cannot add up to more than 100.
Solution: Lower the target of an objective so that the total fits in 100
"""
                    )
                    % (portfolio.id,)
                )
