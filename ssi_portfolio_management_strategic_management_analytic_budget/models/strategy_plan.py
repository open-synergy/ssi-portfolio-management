# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class StrategyPlan(models.Model):
    _name = "strategy_plan"
    _inherit = ["strategy_plan"]

    # Extension of the strategy plan. The plan shows the planned cost
    # and the cost realization of its portfolio components, split by
    # cost category. Nothing is stored: every figure below is computed
    # on read from the figures of the components, and none of the
    # fields can be written, so the shared compute method is safe.

    company_currency_id = fields.Many2one(
        string="Company Currency",
        comodel_name="res.currency",
        related="company_id.currency_id",
        readonly=True,
        help="Currency of the company that owns the plan.",
    )
    amount_planned_core_service = fields.Monetary(
        string="Planned Cost: Core Service",
        compute="_compute_cost_category_amount",
        compute_sudo=True,
        store=False,
        currency_field="company_currency_id",
        help="Planned cost of the components of this plan whose cost "
        "category is Core Service. Cancelled and rejected components are "
        "left out.",
    )
    amount_realized_core_service = fields.Monetary(
        string="Cost Realization: Core Service",
        compute="_compute_cost_category_amount",
        compute_sudo=True,
        store=False,
        currency_field="company_currency_id",
        help="Cost realization of the components of this plan whose cost "
        "category is Core Service. Cancelled and rejected components are "
        "left out.",
    )
    amount_planned_quality_improvement = fields.Monetary(
        string="Planned Cost: Quality Improvement",
        compute="_compute_cost_category_amount",
        compute_sudo=True,
        store=False,
        currency_field="company_currency_id",
        help="Planned cost of the components of this plan whose cost "
        "category is Quality Improvement. Cancelled and rejected "
        "components are left out.",
    )
    amount_realized_quality_improvement = fields.Monetary(
        string="Cost Realization: Quality Improvement",
        compute="_compute_cost_category_amount",
        compute_sudo=True,
        store=False,
        currency_field="company_currency_id",
        help="Cost realization of the components of this plan whose cost "
        "category is Quality Improvement. Cancelled and rejected "
        "components are left out.",
    )
    amount_planned_new_development = fields.Monetary(
        string="Planned Cost: New Development",
        compute="_compute_cost_category_amount",
        compute_sudo=True,
        store=False,
        currency_field="company_currency_id",
        help="Planned cost of the components of this plan whose cost "
        "category is New Development. Cancelled and rejected components "
        "are left out.",
    )
    amount_realized_new_development = fields.Monetary(
        string="Cost Realization: New Development",
        compute="_compute_cost_category_amount",
        compute_sudo=True,
        store=False,
        currency_field="company_currency_id",
        help="Cost realization of the components of this plan whose cost "
        "category is New Development. Cancelled and rejected components "
        "are left out.",
    )

    @api.depends(
        "component_ids",
        "component_ids.state",
        "component_ids.cost_category",
        "component_ids.amount_planned_cost",
        "component_ids.amount_cost_realization",
    )
    def _compute_cost_category_amount(self):
        """Compute the planned cost and the realization per category.

        Each figure is the sum of the matching figure of the
        components of the plan that sit in that cost category.
        Components that are cancelled or rejected are left out, and a
        plan without components shows 0 everywhere.

        :return: None
        """
        categories = [
            "core_service",
            "quality_improvement",
            "new_development",
        ]
        for record in self:
            result = {}
            components = record.component_ids.filtered(
                lambda r: r.state not in ["cancel", "reject"]
            )
            for category in categories:
                selected = components.filtered(lambda r: r.cost_category == category)
                result["amount_planned_%s" % category] = sum(
                    selected.mapped("amount_planned_cost")
                )
                result["amount_realized_%s" % category] = sum(
                    selected.mapped("amount_cost_realization")
                )
            record.update(result)
