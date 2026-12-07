# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestPortfolioOperatingUnit(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the operating unit of the portfolio and its components.

    The scenarios exercise the default operating unit of the portfolio,
    the operating unit that a component takes from its portfolio, the
    constraint between the two, the operating unit of the components
    copied into the next portfolio and the record rules of the operating
    unit groups.
    """

    def test_portfolio_operating_unit(self):
        """Run the operating unit scenarios of the portfolio module."""
        self.run_yaml_scenario("test_data_portfolio_operating_unit.yaml")
