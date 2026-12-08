# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
{
    "name": "Portfolio Management + Strategic Management + Analytic Budget",
    "version": "14.0.1.0.2",
    "website": "https://simetri-sinergi.id",
    "author": "OpenSynergy Indonesia, PT. Simetri Sinergi Indonesia",
    "license": "AGPL-3",
    "installable": True,
    "auto_install": True,
    "depends": [
        "ssi_portfolio_management_strategic_management",
        "ssi_portfolio_management_analytic_budget",
        "web_tour",
    ],
    "data": [
        "views/strategy_plan.xml",
        "views/assets.xml",
    ],
}
