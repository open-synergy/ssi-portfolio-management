# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestPortfolioComponentAnalyticBudget(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the analytic budget extension of ``portfolio_component``.

    The scenarios exercise the budget amounts and the absorption, the
    budgets that are left out, the health gap and the components
    shown on the budget.
    """

    def test_portfolio_component_analytic_budget(self):
        """Run the budget amount, absorption and health scenarios."""
        self.run_yaml_scenario("test_data_portfolio_component_analytic_budget.yaml")
