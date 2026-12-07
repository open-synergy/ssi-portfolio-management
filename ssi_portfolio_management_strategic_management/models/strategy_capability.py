# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class StrategyCapability(models.Model):
    _name = "strategy_capability"
    _inherit = ["strategy_capability"]

    # Extension of the capability with the portfolio components that
    # build it. It is the other side of the capabilities of a component.

    component_ids = fields.Many2many(
        string="Portfolio Components",
        comodel_name="portfolio_component",
        relation="rel_strategy_capability_2_portfolio_component",
        column1="capability_id",
        column2="component_id",
        help="Portfolio components that build this capability.",
    )
