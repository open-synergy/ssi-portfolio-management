# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
{
    "name": "Portfolio Management + Analytic Budget Integration",
    "version": "14.0.1.0.1",
    "website": "https://simetri-sinergi.id",
    "author": "OpenSynergy Indonesia, PT. Simetri Sinergi Indonesia",
    "license": "AGPL-3",
    "installable": True,
    "auto_install": True,
    "depends": [
        "ssi_portfolio_management",
        "ssi_analytic_budget",
        "web_tour",
    ],
    "data": [
        "views/portfolio_component.xml",
        "views/portfolio.xml",
        "views/analytic_budget_budget.xml",
        "views/assets.xml",
    ],
}
