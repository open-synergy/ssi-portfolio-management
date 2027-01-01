# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestPortfolioObjectiveTarget(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the display name and name search of an objective target."""

    def setUp(self):
        """Create a portfolio, a plan, an objective and their target."""
        super().setUp()
        department = self.env["hr.department"].create(
            {"name": "Target name department"}
        )
        plan_type = self.env["strategy_plan_type"].create(
            {
                "name": "Target name plan type",
                "code": "TNPT",
                "methodology": "bsc",
                "cascade_level": "department",
            }
        )
        plan = self.env["strategy_plan"].create(
            {
                "title": "Target name plan",
                "type_id": plan_type.id,
                "date_start": "2026-01-01",
                "date_end": "2026-12-31",
            }
        )
        self.objective = self.env["strategy_objective"].create(
            {
                "title": "Quokka objective",
                "plan_id": plan.id,
                "department_id": department.id,
                "perspective_id": self.env.ref(
                    "ssi_strategic_management.strategy_perspective_financial"
                ).id,
            }
        )
        self.portfolio = self.env["portfolio"].create(
            {
                "title": "Wombat portfolio",
                "plan_id": plan.id,
                "date_start": "2026-01-01",
                "date_end": "2026-12-31",
            }
        )
        self.target = self.env["portfolio.objective_target"].create(
            {
                "portfolio_id": self.portfolio.id,
                "objective_id": self.objective.id,
                "target_percent": 40.0,
            }
        )

    def _search_ids(self, name, operator="ilike"):
        """Return the ids of the targets found by name.

        :param name: text to search
        :param operator: comparison operator
        :return: list of ids
        """
        found = self.env["portfolio.objective_target"].name_search(
            name, operator=operator
        )
        return [item[0] for item in found]

    def test_name_get(self):
        """Assert the display name joins portfolio and objective.

        Pure Python - trigger P1 (L-01: the ``call`` action discards the
        return value, so YAML cannot assert it at all).
        """
        expected = "%s - %s" % (
            self.portfolio.display_name,
            self.objective.display_name,
        )
        self.assertEqual(self.target.name_get(), [(self.target.id, expected)])

    def test_name_search_match(self):
        """Assert a target is found by portfolio or by objective name.

        Pure Python - trigger P1 (L-01: the ``call`` action discards the
        return value, so YAML cannot assert it at all).
        """
        self.assertIn(self.target.id, self._search_ids("Wombat portfolio"))
        self.assertIn(self.target.id, self._search_ids("Quokka objective"))
        self.assertIn(self.target.id, self._search_ids(""))

    def test_name_search_no_match(self):
        """Assert unmatched or excluded names leave the target out.

        Pure Python - trigger P1 (L-01: the ``call`` action discards the
        return value, so YAML cannot assert it at all).
        """
        self.assertEqual(self._search_ids("tidak-ada-xyz"), [])
        self.assertNotIn(
            self.target.id, self._search_ids("Wombat portfolio", "not ilike")
        )
        self.assertNotIn(
            self.target.id, self._search_ids("Quokka objective", "not ilike")
        )
