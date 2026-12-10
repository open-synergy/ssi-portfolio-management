# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from unittest import mock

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

    def test_portfolio_action_view_cycle_non_admin(self):
        """Assert the cycle action opens for a non-admin portfolio user.

        Pure Python - trigger P1 (L-01: the ``call`` action discards the
        return value, so YAML cannot assert it at all).
        """
        user = self.env["res.users"].create(
            {
                "name": "Portfolio cycle viewer",
                "login": "portfolio_cycle_viewer_%s" % self.env.cr.dbname,
                "groups_id": [
                    (
                        6,
                        0,
                        [
                            self.env.ref("base.group_user").id,
                            self.env.ref(
                                "ssi_portfolio_management.portfolio_user_group"
                            ).id,
                            self.env.ref(
                                "ssi_portfolio_management."
                                "portfolio_cycle_viewer_group"
                            ).id,
                        ],
                    )
                ],
            }
        )
        self.assertFalse(user.has_group("base.group_system"))
        portfolio = self.env["portfolio"].create(
            {
                "title": "Non admin cycle portfolio",
                "date_start": "2026-01-01",
                "date_end": "2026-12-31",
                "user_id": user.id,
            }
        )
        action = portfolio.with_user(user).action_view_cycle()
        self.assertEqual(action["res_model"], "portfolio_cycle")
        self.assertEqual(action["type"], "ir.actions.act_window")
        self.assertEqual(action["domain"], [("portfolio_id", "=", portfolio.id)])
        self.assertEqual(action["context"], {"default_portfolio_id": portfolio.id})

    def _create_cycle(self, title):
        """Create a draft cycle on a fresh portfolio.

        :param title: title of the cycle
        :return: the new ``portfolio_cycle`` record
        """
        portfolio = self.env["portfolio"].create(
            {
                "title": "Name search portfolio",
                "date_start": "2026-01-01",
                "date_end": "2026-12-31",
            }
        )
        return self.env["portfolio_cycle"].create(
            {
                "title": title,
                "portfolio_id": portfolio.id,
                "date_decision": "2026-03-01",
            }
        )

    def test_cycle_name_search(self):
        """Assert the ids returned by the name search of the cycle.

        Pure Python - trigger P1 (L-01: the ``call`` action discards the
        return value, so YAML cannot assert it at all).
        """
        cycle = self._create_cycle("Searchable decision cycle")
        found = self.env["portfolio_cycle"].name_search("Searchable decision")
        self.assertIn(cycle.id, [item[0] for item in found])
        excluded = self.env["portfolio_cycle"].name_search(
            "Searchable decision", operator="not ilike"
        )
        self.assertNotIn(cycle.id, [item[0] for item in excluded])
        everything = self.env["portfolio_cycle"].name_search("")
        self.assertIn(cycle.id, [item[0] for item in everything])

    def test_cycle_name_get(self):
        """Assert the display names of numbered and untitled cycles.

        Pure Python - trigger P1 (L-01: the ``call`` action discards the
        return value, so YAML cannot assert it at all).
        """
        cycle = self._create_cycle("Named cycle")
        self.assertEqual(cycle.name_get()[0][1], "Named cycle")
        cycle.write({"name": "PCY/0001"})
        self.assertEqual(cycle.name_get()[0][1], "PCY/0001 - Named cycle")
        cycle.write({"title": ""})
        self.assertEqual(cycle.name_get()[0][1], "PCY/0001")
        cycle.write({"name": "/"})
        self.assertEqual(cycle.name_get()[0][1], "*%s" % cycle.id)

    def test_cycle_form_element_without_view_element(self):
        """Assert the view is untouched when the elements are not inserted.

        Pure Python - trigger P1 (L-01: the ``call`` action discards the
        return value, so YAML cannot assert it at all).
        """
        cycle = self._create_cycle("Form cycle")
        with mock.patch.object(
            type(cycle), "_automatically_insert_view_element", False
        ):
            arch = cycle._insert_form_element("<form/>")
        self.assertEqual(arch, "<form/>")
