# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestProjectPortfolioComponent(YamlTransactionCase):
    """Cover the project link of ``portfolio_component``.

    The scenarios exercise the project created from a running
    component, the refusal on a component that is not running, the
    link of an existing project and the company check. The action
    dicts returned to the client are asserted in pure Python.
    """

    def test_project_portfolio_component(self):
        """Run the create, link and company check scenarios."""
        self.run_yaml_scenario("test_data_project_portfolio_component.yaml")

    def _run_transition(self, record, method):
        """Advance a fixture record to the next state.

        The policy fields guarding each button are computed against the
        state written by the previous transition, so the cache is
        dropped before every call.

        :param record: the record to advance
        :param method: name of the workflow method, e.g.
            ``"action_confirm"``
        """
        admin = self.env.ref("base.user_admin")
        record.invalidate_cache()
        getattr(
            record.with_user(admin).with_context(bypass_policy_check=True),
            method,
        )()

    def _create_running_component(self):
        """Create a component that is On Progress.

        The component is confirmed, approved, decided Keep in a completed
        cycle of its portfolio and then started, the way a user does.

        :return: the ``portfolio_component`` record, in the open state
        """
        admin = self.env.ref("base.user_admin")
        portfolio = (
            self.env["portfolio"]
            .with_user(admin)
            .create(
                {
                    "title": "Project action portfolio",
                    "date_start": "2026-01-01",
                    "date_end": "2026-12-31",
                    "user_id": admin.id,
                }
            )
        )
        self._run_transition(portfolio, "action_open")
        component = (
            self.env["portfolio_component"]
            .with_user(admin)
            .create(
                {
                    "title": "Project action component",
                    "portfolio_id": portfolio.id,
                    "progress_method": "manual",
                    "date_start": "2026-01-01",
                    "date_end": "2026-12-31",
                    "user_id": admin.id,
                }
            )
        )
        self._run_transition(component, "action_confirm")
        self._run_transition(component, "action_approve_approval")
        cycle = (
            self.env["portfolio_cycle"]
            .with_user(admin)
            .create(
                {
                    "title": "Project action cycle",
                    "portfolio_id": portfolio.id,
                    "date_decision": "2026-06-01",
                    "user_id": admin.id,
                    "line_ids": [
                        (0, 0, {"component_id": component.id, "decision": "keep"})
                    ],
                }
            )
        )
        self._run_transition(cycle, "action_done")
        self._run_transition(component, "action_open")
        return component

    def test_action_create_project_returns_form(self):
        """Assert the action dict returned by ``action_create_project``.

        Pure Python - trigger P1 (L-01: the ``call`` action discards the
        return value, so YAML cannot assert it at all).
        """
        admin = self.env.ref("base.user_admin")
        component = self._create_running_component()
        action = component.with_user(admin).action_create_project()
        project = component.project_ids
        self.assertEqual(len(project), 1)
        self.assertEqual(action["type"], "ir.actions.act_window")
        self.assertEqual(action["res_model"], "project.project")
        self.assertEqual(action["view_mode"], "form")
        self.assertEqual(action["res_id"], project.id)
        self.assertEqual(project.name, component.display_name)
        self.assertEqual(project.company_id, component.company_id)

    def test_action_view_project_returns_list(self):
        """Assert the action dict returned by ``action_view_project``.

        Pure Python - trigger P1 (L-01: the ``call`` action discards the
        return value, so YAML cannot assert it at all).
        """
        admin = self.env.ref("base.user_admin")
        component = self._create_running_component()
        action = component.with_user(admin).action_view_project()
        self.assertEqual(action["type"], "ir.actions.act_window")
        self.assertEqual(action["res_model"], "project.project")
        self.assertEqual(
            action["domain"], [("portfolio_component_id", "=", component.id)]
        )
        self.assertEqual(
            action["context"]["default_portfolio_component_id"], component.id
        )
