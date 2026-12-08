# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ResCompany(models.Model):
    _name = "res.company"
    _inherit = ["res.company"]

    # Company setting that makes the strategy plan mandatory when a
    # portfolio is confirmed. It is off by default, so a portfolio
    # without a plan stays valid unless the company opts in.

    portfolio_plan_required = fields.Boolean(
        string="Portfolio Requires Strategy Plan",
        default=False,
        help="When checked, a portfolio of this company cannot be "
        "confirmed before it has a strategy plan.",
    )
