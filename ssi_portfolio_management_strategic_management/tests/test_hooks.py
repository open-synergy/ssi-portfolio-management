# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged

from ..hooks import post_init_hook
from ..models.strategy_review_action import _set_action_type_other


@tagged("post_install", "-at_install")
class TestAdoptionHook(YamlTransactionCase):
    """Cover the adoption of the legacy initiatives by the install hook.

    The hook is imported and called directly: the migration that leaves
    the legacy columns and the components without a portfolio is not run
    by the test database, so the test sets that state up itself.
    """

    def setUp(self):
        """Create a plan and three components of a draft portfolio.

        The components belong to a portfolio at this point, because the
        column of the portfolio is still required.
        """
        super().setUp()
        plan_type = self.env["strategy_plan_type"].create(
            {
                "name": "Hook plan type",
                "code": "HOOK1",
                "methodology": "bsc",
                "cascade_level": "department",
            }
        )
        self.plan = self.env["strategy_plan"].create(
            {
                "title": "Hook plan",
                "type_id": plan_type.id,
                "date_start": "2026-01-01",
                "date_end": "2026-12-31",
            }
        )
        self.plan_type = plan_type
        holder = self.env["portfolio"].create(
            {
                "title": "Holder portfolio",
                "plan_id": self.plan.id,
                "date_start": "2026-01-01",
                "date_end": "2026-12-31",
            }
        )
        self.holder = holder
        self.components = self.env["portfolio_component"]
        for title in ("First", "Second", "Third"):
            self.components |= self.env["portfolio_component"].create(
                {
                    "title": title,
                    "portfolio_id": holder.id,
                    "progress_method": "manual",
                    "date_start": "2026-01-01",
                    "date_end": "2026-12-31",
                }
            )
        self.components[0].decision_note = "Keep it running"

    def _detach_components(self, with_legacy):
        """Turn the components into the state the migration leaves.

        :param with_legacy: when True the legacy columns of the decision
            and of the thresholds are planted with values
        """
        cr = self.env.cr
        cr.execute("ALTER TABLE portfolio_component ALTER portfolio_id DROP NOT NULL")
        if with_legacy:
            cr.execute(
                "ALTER TABLE portfolio_component "
                "ADD COLUMN openupgrade_legacy_14_0_portfolio_decision varchar"
            )
            cr.execute(
                "UPDATE portfolio_component "
                "SET openupgrade_legacy_14_0_portfolio_decision = %s WHERE id = %s",
                ("keep", self.components[0].id),
            )
            cr.execute(
                "UPDATE portfolio_component "
                "SET openupgrade_legacy_14_0_portfolio_decision = %s WHERE id = %s",
                ("stop", self.components[1].id),
            )
            cr.execute(
                "ALTER TABLE strategy_plan_type "
                "ADD COLUMN openupgrade_legacy_14_0_health_yellow_threshold float, "
                "ADD COLUMN openupgrade_legacy_14_0_health_red_threshold float"
            )
            cr.execute(
                "UPDATE strategy_plan_type SET "
                "openupgrade_legacy_14_0_health_yellow_threshold = 5.0, "
                "openupgrade_legacy_14_0_health_red_threshold = 15.0 WHERE id = %s",
                (self.plan_type.id,),
            )
        cr.execute(
            "UPDATE portfolio_component SET portfolio_id = NULL WHERE id IN %s",
            (tuple(self.components.ids),),
        )
        self.env["portfolio_component"].invalidate_cache()
        self.env["strategy_plan_type"].invalidate_cache()

    def _get_adopted(self):
        """Return the open portfolios that serve the plan.

        :return: ``portfolio`` records of the plan that are open
        """
        return self.env["portfolio"].search(
            [("plan_id", "=", self.plan.id), ("state", "=", "open")]
        )

    def test_adopt_legacy_components(self):
        """Adopt the components that have a legacy decision (P10, L-11).

        The hook is called directly because a test cannot run the
        installation of the module again. A second call must not create
        anything more.
        """
        self._detach_components(with_legacy=True)
        post_init_hook(self.env.cr, self.env.registry)
        adopted = self._get_adopted()
        self.assertEqual(len(adopted), 1)
        self.assertEqual(adopted.title, "Hook plan")
        self.assertEqual(adopted.health_yellow_threshold, 5.0)
        self.assertEqual(adopted.health_red_threshold, 15.0)
        self.assertEqual(self.components.mapped("portfolio_id"), adopted)
        cycles = adopted.cycle_ids
        self.assertEqual(len(cycles), 1)
        self.assertEqual(cycles.state, "done")
        self.assertEqual(cycles.cycle_type, "regular")
        self.assertEqual(len(cycles.line_ids), 2)
        self.assertEqual(
            sorted(cycles.line_ids.mapped("decision")),
            ["keep", "stop"],
        )
        self.assertEqual(self.components[0].portfolio_decision, "keep")
        self.assertEqual(self.components[1].portfolio_decision, "stop")
        self.assertFalse(self.components[2].portfolio_decision)
        reasons = cycles.line_ids.filtered(
            lambda r: r.component_id == self.components[0]
        ).reason
        self.assertEqual(reasons, "Keep it running")
        post_init_hook(self.env.cr, self.env.registry)
        self.assertEqual(len(self._get_adopted()), 1)
        self.assertEqual(len(adopted.cycle_ids), 1)

    def test_adopt_without_legacy_columns(self):
        """Adopt components of a database without the legacy columns (P10, L-11).

        The portfolio takes the default thresholds and no cycle is
        created, because there is no decision to carry over.
        """
        self._detach_components(with_legacy=False)
        post_init_hook(self.env.cr, self.env.registry)
        adopted = self._get_adopted()
        self.assertEqual(len(adopted), 1)
        self.assertEqual(adopted.health_yellow_threshold, 10.0)
        self.assertEqual(adopted.health_red_threshold, 25.0)
        self.assertEqual(self.components.mapped("portfolio_id"), adopted)
        self.assertFalse(adopted.cycle_ids)

    def test_nothing_to_adopt(self):
        """Create nothing when every component has a portfolio (P10, L-11).

        This is the state of a database that never had initiatives.
        """
        before = self.env["portfolio"].search_count([])
        post_init_hook(self.env.cr, self.env.registry)
        self.assertEqual(self.env["portfolio"].search_count([]), before)
        self.assertFalse(self._get_adopted())

    def test_removed_action_types_become_other(self):
        """Turn the actions of a removed type into type Other (P10, L-11).

        The function of the ``ondelete`` policy is called directly,
        because a test cannot uninstall the module.
        """
        review = self.env["strategy_review"].create(
            {
                "title": "Ondelete review",
                "plan_id": self.plan.id,
                "date_start": "2026-01-01",
                "date_end": "2026-03-31",
            }
        )
        line = self.env["strategy_review.line"].create(
            {
                "review_id": review.id,
                "line_type": "initiative",
                "component_id": self.components[0].id,
            }
        )
        action = self.env["strategy_review.action"].create(
            {
                "line_id": line.id,
                "action_type": "new_initiative",
                "description": "Start another one",
            }
        )
        _set_action_type_other(action)
        self.assertEqual(action.action_type, "other")
