# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
{
    "name": "Portfolio Management + Operating Unit",
    "version": "14.0.1.0.2",
    "website": "https://simetri-sinergi.id",
    "author": "OpenSynergy Indonesia, PT. Simetri Sinergi Indonesia",
    "license": "AGPL-3",
    "installable": True,
    "auto_install": False,
    "depends": [
        "ssi_portfolio_management",
        "ssi_operating_unit_mixin",
        "web_tour",
    ],
    "data": [
        "security/res_groups/portfolio.xml",
        "security/res_groups/portfolio_component.xml",
        "security/res_groups/portfolio_cycle.xml",
        "security/ir_rule/portfolio.xml",
        "security/ir_rule/portfolio_component.xml",
        "security/ir_rule/portfolio_cycle.xml",
        "views/portfolio.xml",
        "views/portfolio_component.xml",
        "views/portfolio_cycle.xml",
        "views/assets.xml",
    ],
}
