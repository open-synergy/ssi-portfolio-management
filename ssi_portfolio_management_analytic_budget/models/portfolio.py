# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class Portfolio(models.Model):
    _inherit = "portfolio"

    # Extension of the portfolio. The portfolio shows the planned cost
    # and the cost realization of its components, in total and split by
    # cost category. Nothing is stored: every figure below is computed
    # on read from the figures of the components, and none of the
    # fields can be written, so the shared compute method is safe.

    amount_planned_cost = fields.Monetary(
        string="Planned Cost",
        compute="_compute_cost_category_amount",
        compute_sudo=True,
        store=False,
        currency_field="currency_id",
        help="Planned cost of the components of this portfolio. "
        "Cancelled and rejected components are left out.",
    )
    amount_cost_realization = fields.Monetary(
        string="Cost Realization",
        compute="_compute_cost_category_amount",
        compute_sudo=True,
        store=False,
        currency_field="currency_id",
        help="Cost realization of the components of this portfolio. "
        "Cancelled and rejected components are left out.",
    )
    amount_planned_core_service = fields.Monetary(
        string="Planned Cost: Core Service",
        compute="_compute_cost_category_amount",
        compute_sudo=True,
        store=False,
        currency_field="currency_id",
        help="Planned cost of the components of this portfolio whose cost "
        "category is Core Service. Cancelled and rejected components are "
        "left out.",
    )
    amount_realized_core_service = fields.Monetary(
        string="Cost Realization: Core Service",
        compute="_compute_cost_category_amount",
        compute_sudo=True,
        store=False,
        currency_field="currency_id",
        help="Cost realization of the components of this portfolio whose "
        "cost category is Core Service. Cancelled and rejected components "
        "are left out.",
    )
    amount_planned_quality_improvement = fields.Monetary(
        string="Planned Cost: Quality Improvement",
        compute="_compute_cost_category_amount",
        compute_sudo=True,
        store=False,
        currency_field="currency_id",
        help="Planned cost of the components of this portfolio whose cost "
        "category is Quality Improvement. Cancelled and rejected "
        "components are left out.",
    )
    amount_realized_quality_improvement = fields.Monetary(
        string="Cost Realization: Quality Improvement",
        compute="_compute_cost_category_amount",
        compute_sudo=True,
        store=False,
        currency_field="currency_id",
        help="Cost realization of the components of this portfolio whose "
        "cost category is Quality Improvement. Cancelled and rejected "
        "components are left out.",
    )
    amount_planned_new_development = fields.Monetary(
        string="Planned Cost: New Development",
        compute="_compute_cost_category_amount",
        compute_sudo=True,
        store=False,
        currency_field="currency_id",
        help="Planned cost of the components of this portfolio whose cost "
        "category is New Development. Cancelled and rejected components "
        "are left out.",
    )
    amount_realized_new_development = fields.Monetary(
        string="Cost Realization: New Development",
        compute="_compute_cost_category_amount",
        compute_sudo=True,
        store=False,
        currency_field="currency_id",
        help="Cost realization of the components of this portfolio whose "
        "cost category is New Development. Cancelled and rejected "
        "components are left out.",
    )

    @api.depends(
        "component_ids",
        "component_ids.state",
        "component_ids.cost_category",
        "component_ids.amount_planned_cost",
        "component_ids.amount_cost_realization",
    )
    def _compute_cost_category_amount(self):
        """Compute the planned cost and the realization of the portfolio.

        The totals are the sums of the figures of the components of the
        portfolio. Each category figure is the sum of the matching
        figure of the components that sit in that cost category.
        Components that are cancelled or rejected are left out.

        :return: None
        """
        categories = [
            "core_service",
            "quality_improvement",
            "new_development",
        ]
        for record in self:
            components = record.component_ids.filtered(
                lambda r: r.state not in ["cancel", "reject"]
            )
            result = {
                "amount_planned_cost": sum(components.mapped("amount_planned_cost")),
                "amount_cost_realization": sum(
                    components.mapped("amount_cost_realization")
                ),
            }
            for category in categories:
                selected = components.filtered(lambda r: r.cost_category == category)
                result["amount_planned_%s" % category] = sum(
                    selected.mapped("amount_planned_cost")
                )
                result["amount_realized_%s" % category] = sum(
                    selected.mapped("amount_cost_realization")
                )
            record.update(result)
