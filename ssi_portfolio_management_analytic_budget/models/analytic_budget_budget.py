# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class AnalyticBudgetBudget(models.Model):
    _inherit = "analytic_budget.budget"

    # Extension of the analytic budget. It lists the portfolio
    # components that are linked to the analytic account of the budget,
    # for display on the budget form only.

    portfolio_component_ids = fields.Many2many(
        string="Portfolio Components",
        comodel_name="portfolio_component",
        relation="rel_analytic_budget_2_portfolio_component",
        column1="budget_id",
        column2="component_id",
        compute="_compute_portfolio_component_ids",
        compute_sudo=True,
        store=False,
        help="Portfolio components that use the analytic account of this " "budget.",
    )

    @api.depends("analytic_account_id")
    def _compute_portfolio_component_ids(self):
        """Compute the components of the analytic account of the budget.

        Empty when the budget has no analytic account.

        :return: None
        """
        Component = self.env["portfolio_component"].sudo()
        for record in self:
            record.portfolio_component_ids = Component.search(
                [("analytic_account_id", "in", record.analytic_account_id.ids)]
            )
