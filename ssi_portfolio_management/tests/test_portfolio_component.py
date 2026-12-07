# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestPortfolioComponent(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the ``portfolio_component`` model and the Run copy.

    The scenarios exercise the lifecycle, the progress methods, the
    health computed with the thresholds of the portfolio, the late
    proposal flag and the copy of the Run components of the previous
    portfolio.
    """

    def test_portfolio_component(self):
        """Run the component lifecycle, health and Run copy scenarios."""
        self.run_yaml_scenario("test_data_portfolio_component.yaml")
