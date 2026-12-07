# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models


class Portfolio(models.Model):
    _name = "portfolio"
    _inherit = [
        "portfolio",
        "mixin.single_operating_unit",
    ]

    # Extension of the portfolio with a single operating unit. The
    # operating unit defaults to the one of the user, and the record rule
    # of this module restricts the users of the operating unit group to
    # the portfolios of their own operating units. A sub-portfolio keeps
    # a free operating unit on purpose: the scope of an organisation can
    # cross operating units, so there is no constraint towards the parent
    # portfolio. The components take the operating unit of the portfolio
    # in ``portfolio_component``.
