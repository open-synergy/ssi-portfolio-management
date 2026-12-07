# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestPortfolioCycle(YamlTransactionCase):  # pylint: disable=too-few-public-methods
    """Cover the ``portfolio_cycle`` and ``portfolio_cycle.line`` models.

    The scenarios exercise loading candidates, the decision and envelope
    checks on confirm, the approval that completes the cycle, the lock
    on completed lines and the decision taken by the component.
    """

    def test_portfolio_cycle(self):
        """Run the decision cycle scenarios."""
        self.run_yaml_scenario("test_data_portfolio_cycle.yaml")

    def test_portfolio_action_view_cycle(self):
        """Assert the action dict returned by ``action_view_cycle``.

        Pure Python - trigger P1 (L-01: the ``call`` action discards the
        return value, so YAML cannot assert it at all).
        """
        portfolio = self.env["portfolio"].create(
            {
                "title": "Cycle action portfolio",
                "date_start": "2026-01-01",
                "date_end": "2026-12-31",
            }
        )
        action = portfolio.action_view_cycle()
        self.assertEqual(action["res_model"], "portfolio_cycle")
        self.assertEqual(action["type"], "ir.actions.act_window")
        self.assertEqual(action["domain"], [("portfolio_id", "=", portfolio.id)])
        self.assertEqual(action["context"], {"default_portfolio_id": portfolio.id})
