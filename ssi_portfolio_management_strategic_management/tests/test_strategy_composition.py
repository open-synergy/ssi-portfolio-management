# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestStrategyComposition(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the composition per objective and the rebalancing from a review.

    The scenarios exercise the targets per objective, their limits and
    the states in which they can be changed, the actual share read from
    the latest completed cycle, and the rebalancing cycles that a strategy
    review opens for the portfolios of its plan.
    """

    def test_strategy_composition(self):
        """Run the objective composition and rebalancing scenarios."""
        self.run_yaml_scenario("test_data_strategy_composition.yaml")
