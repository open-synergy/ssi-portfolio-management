# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestPortfolioComposition(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the composition target and the periodic review.

    The scenarios exercise the Run and Improve target, the composition
    of the latest completed cycle, the deviation against the tolerance,
    the review schedule and the loading of the previous decisions into a
    review cycle.
    """

    def test_portfolio_composition(self):
        """Run the composition, review schedule and rebalancing scenarios."""
        self.run_yaml_scenario("test_data_portfolio_composition.yaml")
