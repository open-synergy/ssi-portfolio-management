# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestPortfolioScoring(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the scoring of ``portfolio`` and ``portfolio_cycle``.

    The scenarios exercise the weighted criteria of a portfolio, the
    scores of a cycle line, the rank, the envelope line and the locks
    on the criteria and on the scores.
    """

    def test_portfolio_criterion(self):
        """Run the criterion scenarios."""
        self.run_yaml_scenario("test_data_portfolio_criterion.yaml")

    def test_portfolio_cycle_scoring(self):
        """Run the score, rank and envelope line scenarios."""
        self.run_yaml_scenario("test_data_portfolio_scoring.yaml")
