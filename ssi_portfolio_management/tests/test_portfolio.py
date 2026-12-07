# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestPortfolio(YamlTransactionCase):  # pylint: disable=too-few-public-methods
    """Cover the ``portfolio`` model.

    The scenarios exercise the tiered approval that opens the portfolio
    directly, the envelope rule, the cancelled sub-portfolio exclusion,
    the period and health threshold rules and the hierarchy recursion.
    """

    def test_portfolio(self):
        """Run the portfolio lifecycle, envelope and hierarchy scenarios."""
        self.run_yaml_scenario("test_data_portfolio.yaml")
