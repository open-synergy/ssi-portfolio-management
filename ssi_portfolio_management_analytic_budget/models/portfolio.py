# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.tools import float_compare

#: Cost categories of a component, in the order of the composition block.
COST_CATEGORIES = [
    "core_service",
    "quality_improvement",
    "new_development",
]


class Portfolio(models.Model):
    _inherit = "portfolio"

    # Extension of the portfolio. The portfolio shows the planned cost
    # and the cost realization of its components, in total and split by
    # cost category. Nothing is stored: every figure below is computed
    # on read from the figures of the components, and none of the
    # fields can be written, so the shared compute method is safe.
    # The same holds for the actual shares of the cost composition: they
    # are read from the latest completed decision cycle on every read.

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

    target_core_service_percent = fields.Float(
        string="Target Core Service (%)",
        readonly=True,
        states={
            "draft": [("readonly", False)],
            "open": [("readonly", False)],
        },
        help="Share of the allocation that the portfolio aims to spend "
        "on components of the Core Service cost category. When one of "
        "the cost category targets is set, the three targets must add "
        "up to 100%. Leave all three at 0 for no target.",
    )
    target_quality_improvement_percent = fields.Float(
        string="Target Quality Improvement (%)",
        readonly=True,
        states={
            "draft": [("readonly", False)],
            "open": [("readonly", False)],
        },
        help="Share of the allocation that the portfolio aims to spend "
        "on components of the Quality Improvement cost category. When "
        "one of the cost category targets is set, the three targets "
        "must add up to 100%. Leave all three at 0 for no target.",
    )
    target_new_development_percent = fields.Float(
        string="Target New Development (%)",
        readonly=True,
        states={
            "draft": [("readonly", False)],
            "open": [("readonly", False)],
        },
        help="Share of the allocation that the portfolio aims to spend "
        "on components of the New Development cost category. When one "
        "of the cost category targets is set, the three targets must "
        "add up to 100%. Leave all three at 0 for no target.",
    )
    actual_core_service_percent = fields.Float(
        string="Actual Core Service (%)",
        compute="_compute_cost_composition",
        compute_sudo=True,
        store=False,
        help="Share of the allocation of the latest completed cycle that "
        "goes to Core Service components. Only the lines decided Keep or "
        "Improve count. It is 0 when nothing is allocated.",
    )
    actual_quality_improvement_percent = fields.Float(
        string="Actual Quality Improvement (%)",
        compute="_compute_cost_composition",
        compute_sudo=True,
        store=False,
        help="Share of the allocation of the latest completed cycle that "
        "goes to Quality Improvement components. Only the lines decided "
        "Keep or Improve count. It is 0 when nothing is allocated.",
    )
    actual_new_development_percent = fields.Float(
        string="Actual New Development (%)",
        compute="_compute_cost_composition",
        compute_sudo=True,
        store=False,
        help="Share of the allocation of the latest completed cycle that "
        "goes to New Development components. Only the lines decided Keep "
        "or Improve count. It is 0 when nothing is allocated.",
    )
    cost_composition_deviation = fields.Float(
        string="Cost Composition Deviation (points)",
        compute="_compute_cost_composition",
        compute_sudo=True,
        store=False,
        help="Largest absolute difference, in percentage points, between "
        "the target and the actual share of a cost category. It is 0 "
        "when there is no cost category target.",
    )
    is_cost_composition_off = fields.Boolean(
        string="Off Cost Composition Target",
        compute="_compute_cost_composition",
        compute_sudo=True,
        store=False,
        help="Ticked when the cost composition deviation is above the "
        "composition tolerance of the portfolio.",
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

    @api.depends(
        "target_core_service_percent",
        "target_quality_improvement_percent",
        "target_new_development_percent",
        "composition_tolerance",
        "cycle_ids.state",
        "cycle_ids.date_decision",
        "cycle_ids.line_ids.decision",
        "cycle_ids.line_ids.amount_allocated",
        "cycle_ids.line_ids.component_id.cost_category",
    )
    def _compute_cost_composition(self):
        """Compute the actual cost composition and its deviation.

        The actual share of a cost category is the part of the
        allocation of the latest completed cycle that goes to the
        components of that category. Only the lines decided Keep or
        Improve count, and every share is 0 while nothing is allocated.
        The deviation is the largest absolute gap between a target and
        the matching actual share, and it is 0 without a target. The
        portfolio is flagged when the deviation is above its
        composition tolerance.

        :return: None
        """
        for record in self:
            lines = record._get_latest_done_cycle().line_ids.filtered(
                lambda r: r.decision in ("keep", "improve")
            )
            total = sum(lines.mapped("amount_allocated"))
            gaps = [0.0]
            result = {}
            for category in COST_CATEGORIES:
                share = 0.0
                if total:
                    part = sum(
                        lines.filtered(
                            lambda r: r.component_id.cost_category == category
                        ).mapped("amount_allocated")
                    )
                    share = part * 100.0 / total
                result["actual_%s_percent" % category] = share
                gaps.append(abs(record["target_%s_percent" % category] - share))
            deviation = 0.0
            if record._has_cost_composition_target():
                deviation = max(gaps)
            result["cost_composition_deviation"] = deviation
            result["is_cost_composition_off"] = (
                float_compare(
                    deviation,
                    record.composition_tolerance,
                    precision_digits=2,
                )
                > 0
            )
            record.update(result)

    def _has_cost_composition_target(self):
        """Tell whether a cost category target is set.

        :return: True when at least one of the cost category targets
            is not 0
        """
        self.ensure_one()
        return any(self["target_%s_percent" % category] for category in COST_CATEGORIES)

    @api.constrains(
        "target_core_service_percent",
        "target_quality_improvement_percent",
        "target_new_development_percent",
    )
    def _check_cost_composition_target(self):
        """Reject a cost category target that does not add up to 100%.

        :raises ValidationError: when the condition method returns False
        """
        for portfolio in self.sudo():
            if not portfolio._check_cost_composition_target_condition():
                error_message = (
                    _(
                        """
Context: Set cost category composition target
Database ID: %s
Problem: The Core Service, Quality Improvement and New Development """
                        """targets must add up to 100%%.
Solution: Change the targets so that they add up to 100%%, or leave all """
                        """three at 0
"""
                    )
                    % (portfolio.id,)
                )
                raise ValidationError(error_message)

    def _check_cost_composition_target_condition(self):
        """Tell whether the cost category target is consistent.

        Extension point: override to relax or tighten the rule.

        :return: True when there is no target, or when every target is
            between 0 and 100 and the three add up to 100
        """
        self.ensure_one()
        values = [self["target_%s_percent" % category] for category in COST_CATEGORIES]
        result = True
        if any(values):
            result = all(0.0 <= value <= 100.0 for value in values) and (
                float_compare(sum(values), 100.0, precision_digits=2) == 0
            )
        return result
