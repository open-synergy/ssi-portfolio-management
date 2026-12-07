# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestPortfolioCostComposition(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the cost category composition of the portfolio.

    The scenarios exercise the target per cost category, the actual
    share of the latest completed cycle, the deviation against the
    tolerance and the rule that the targets add up to 100.
    """

    def test_portfolio_cost_composition(self):
        """Run the cost category composition scenarios."""
        self.run_yaml_scenario("test_data_portfolio_cost_composition.yaml")
