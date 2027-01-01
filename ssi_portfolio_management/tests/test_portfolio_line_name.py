# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestPortfolioLineName(YamlTransactionCase):
    """Cover the display name and name search of the line models.

    The models are ``portfolio_component.logic_line``,
    ``portfolio_cycle.line`` and ``portfolio_cycle.score``, which have no
    ``name`` field.
    """

    def setUp(self):
        """Create a component with a logic line, a cycle and a score.

        Python-only test (P1, L-01): the ``call`` action discards the
        return value, so YAML cannot assert a name at all.
        """
        super().setUp()
        env = self.env(context=dict(self.env.context, bypass_policy_check=True))
        portfolio = env["portfolio"].create(
            {
                "title": "Line name portfolio",
                "date_start": "2026-01-01",
                "date_end": "2026-12-31",
                "amount_envelope": 100.0,
            }
        )
        self.criterion = env["portfolio.criterion"].create(
            {"portfolio_id": portfolio.id, "name": "Impact", "weight": 100.0}
        )
        portfolio.action_open()
        self.component = env["portfolio_component"].create(
            {
                "title": "Alpha",
                "portfolio_id": portfolio.id,
                "progress_method": "manual",
                "date_start": "2026-01-01",
                "date_end": "2026-12-31",
            }
        )
        self.logic_line = env["portfolio_component.logic_line"].create(
            {
                "component_id": self.component.id,
                "stage": "output",
                "description": "Printed handbook",
            }
        )
        self.cycle = env["portfolio_cycle"].create(
            {
                "title": "Decision Cycle C1",
                "portfolio_id": portfolio.id,
                "cycle_type": "regular",
                "date_decision": "2026-03-01",
                "line_ids": [
                    (
                        0,
                        0,
                        {
                            "component_id": self.component.id,
                            "score_ids": [
                                (
                                    0,
                                    0,
                                    {
                                        "criterion_id": self.criterion.id,
                                        "score": 50.0,
                                    },
                                )
                            ],
                        },
                    )
                ],
            }
        )
        self.line = self.cycle.line_ids
        self.score = self.line.score_ids

    def _search_ids(self, record, name, operator="ilike"):
        """Return the ids found by the name search of a model.

        :param record: record of the model to search
        :param name: text to search for
        :param operator: comparison operator
        :return: list of the ids found
        """
        found = self.env[record._name].name_search(name, operator=operator)
        return [item[0] for item in found]

    def _assert_search(self, record, name):
        """Assert that a name search finds a record.

        :param record: record that has to be found
        :param name: text to search for
        """
        self.assertIn(record.id, self._search_ids(record, name))

    def test_logic_line_name(self):
        """Assert the name and the name search of a logic line.

        Pure Python - trigger P1 (L-01: the ``call`` action discards the
        return value, so YAML cannot assert it at all).
        """
        self.assertEqual(
            self.logic_line.name_get(),
            [(self.logic_line.id, "%s - Output" % self.component.display_name)],
        )
        self._assert_search(self.logic_line, "Alpha")
        self._assert_search(self.logic_line, "Printed handbook")
        self._assert_search(self.logic_line, "")
        self.assertNotIn(
            self.logic_line.id,
            self._search_ids(self.logic_line, "Alpha", "not ilike"),
        )
        self.assertEqual(self._search_ids(self.logic_line, "tidak-ada-xyz"), [])

    def test_cycle_line_name(self):
        """Assert the name and the name search of a decision line.

        Pure Python - trigger P1 (L-01: the ``call`` action discards the
        return value, so YAML cannot assert it at all).
        """
        expected = "%s - %s" % (
            self.cycle.display_name,
            self.component.display_name,
        )
        self.assertEqual(self.line.name_get(), [(self.line.id, expected)])
        self._assert_search(self.line, "Decision Cycle C1")
        self._assert_search(self.line, "Alpha")
        self._assert_search(self.line, "")
        self.assertNotIn(
            self.line.id, self._search_ids(self.line, "Alpha", "not ilike")
        )
        self.assertEqual(self._search_ids(self.line, "tidak-ada-xyz"), [])

    def test_cycle_score_name(self):
        """Assert the name and the name search of a score.

        Pure Python - trigger P1 (L-01: the ``call`` action discards the
        return value, so YAML cannot assert it at all).
        """
        expected = "%s - %s - Impact" % (
            self.cycle.display_name,
            self.component.display_name,
        )
        self.assertEqual(self.score.name_get(), [(self.score.id, expected)])
        self._assert_search(self.score, "Impact")
        self._assert_search(self.score, "Alpha")
        self._assert_search(self.score, "")
        self.assertNotIn(
            self.score.id, self._search_ids(self.score, "Impact", "not ilike")
        )
        self.assertEqual(self._search_ids(self.score, "tidak-ada-xyz"), [])
