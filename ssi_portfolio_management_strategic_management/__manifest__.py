# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
{
    "name": "Portfolio Management + Strategic Management",
    "version": "14.0.1.0.1",
    "website": "https://simetri-sinergi.id",
    "author": "OpenSynergy Indonesia, PT. Simetri Sinergi Indonesia",
    "license": "AGPL-3",
    "installable": True,
    "auto_install": True,
    "depends": [
        "ssi_portfolio_management",
        "ssi_strategic_management",
        "web_tour",
    ],
    "data": [
        "security/res_groups/res_company.xml",
        "security/ir_model_access/strategy.xml",
        "security/ir_model_access/portfolio_objective_target.xml",
        "views/res_company.xml",
        "views/portfolio.xml",
        "views/portfolio_cycle.xml",
        "views/portfolio_component.xml",
        "views/strategy_plan.xml",
        "views/strategy_capability.xml",
        "views/strategy_review.xml",
        "views/strategy_review_action.xml",
        "views/assets.xml",
    ],
    "post_init_hook": "post_init_hook",
}
