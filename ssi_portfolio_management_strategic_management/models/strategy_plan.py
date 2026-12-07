# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class StrategyPlan(models.Model):
    _name = "strategy_plan"
    _inherit = ["strategy_plan"]

    # Extension of the strategy plan with the portfolios and the
    # components that serve it.

    portfolio_ids = fields.One2many(
        string="Portfolios",
        comodel_name="portfolio",
        inverse_name="plan_id",
        readonly=True,
        help="Portfolios that serve this plan.",
    )
    component_ids = fields.One2many(
        string="Portfolio Components",
        comodel_name="portfolio_component",
        inverse_name="plan_id",
        readonly=True,
        help="Portfolio components that serve this plan.",
    )
