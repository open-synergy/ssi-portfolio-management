# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestPortfolioCycleOperatingUnit(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the operating unit of the decision cycle.

    The scenarios exercise the operating unit that a cycle takes from its
    portfolio, the constraint between the two, the record rules that
    scope the cycles, the lines and the scores by operating unit, and the
    actions of the cycle for a user of the operating unit group.
    """

    def test_portfolio_cycle_operating_unit(self):
        """Run the operating unit scenarios of the decision cycle."""
        self.run_yaml_scenario("test_data_portfolio_cycle_operating_unit.yaml")
