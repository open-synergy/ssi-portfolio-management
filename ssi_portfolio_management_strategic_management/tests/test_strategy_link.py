# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestStrategyLink(YamlTransactionCase):  # pylint: disable=too-few-public-methods
    """Cover the link of the portfolio with the strategy plan.

    The scenarios exercise the plan of the portfolio and of the
    component, the check of the plan when a component starts, the scope of
    the logic lines, the Copy Run of a component into the portfolio of
    another plan, the review snapshot of the components and the corrective
    actions about a component.
    """

    def test_strategy_link(self):
        """Run the strategy link scenarios."""
        self.run_yaml_scenario("test_data_strategy_link.yaml")
