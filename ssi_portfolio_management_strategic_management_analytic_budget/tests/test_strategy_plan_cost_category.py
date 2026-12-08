# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestStrategyPlanCostCategory(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the cost summary per category on the strategy plan.

    The scenarios exercise a plan without components, the sum of the
    components of the plan only, and the exclusion of the cancelled
    components.
    """

    def test_strategy_plan_cost_category(self):
        """Run the plan cost summary scenarios."""
        self.run_yaml_scenario("test_data_strategy_plan_cost_category.yaml")
