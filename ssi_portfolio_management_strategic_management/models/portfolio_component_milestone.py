# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class PortfolioComponentMilestone(models.Model):
    _name = "portfolio_component.milestone"
    _inherit = ["portfolio_component.milestone"]

    # Extension of the milestone with the level of its evidence.

    evidence_level_id = fields.Many2one(
        string="Evidence Level",
        comodel_name="strategy_evidence_level",
        ondelete="restrict",
        help="Level of the evidence that the milestone has been completed.",
    )
