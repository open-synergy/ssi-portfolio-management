# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0 only SavepointCase prepares
# ``cls.env`` in ``setUpClass``, which is where the Pre-Condition of the
# work instruction below is built.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiPortfolioComponent(HttpSavepointCase):
    """Tour test for the project link of the portfolio component."""

    @classmethod
    def setUpClass(cls):
        """Create the running component the tour creates a project for.

        ``base.user_admin`` is a member of the validator groups of the
        portfolio and of the project manager group, so it can run the
        tour. The portfolio and the component get an explicit
        ``user_id`` so that the record rules cannot hide them from the
        tour session, and the component has a unique title because it
        is the only stable key of its list row. The component is
        confirmed, approved, decided Keep in a completed cycle and
        started by the action methods, the way a user does it
        (Pre-Condition ``17-create-project.md``: On Progress, no
        project yet).
        """
        super().setUpClass()
        cls.admin = cls.env.ref("base.user_admin")
        cls.portfolio = (
            cls.env["portfolio"]
            .with_user(cls.admin)
            .create(
                {
                    "title": "Tour Project Portfolio",
                    "date_start": "2026-01-01",
                    "date_end": "2026-12-31",
                    "user_id": cls.admin.id,
                }
            )
        )
        cls._run_transition(cls.portfolio, "action_open")
        cls.component = (
            cls.env["portfolio_component"]
            .with_user(cls.admin)
            .create(
                {
                    "title": "Tour Component CreateProject",
                    "portfolio_id": cls.portfolio.id,
                    "progress_method": "manual",
                    "date_start": "2026-01-01",
                    "date_end": "2026-12-31",
                    "user_id": cls.admin.id,
                }
            )
        )
        cls._run_transition(cls.component, "action_confirm")
        cls._run_transition(cls.component, "action_approve_approval")
        cycle = (
            cls.env["portfolio_cycle"]
            .with_user(cls.admin)
            .create(
                {
                    "title": "Tour Project Decision",
                    "portfolio_id": cls.portfolio.id,
                    "date_decision": "2026-06-01",
                    "user_id": cls.admin.id,
                    "line_ids": [
                        (0, 0, {"component_id": cls.component.id, "decision": "keep"})
                    ],
                }
            )
        )
        cls._run_transition(cycle, "action_done")
        cls._run_transition(cls.component, "action_open")

    @classmethod
    def _run_transition(cls, record, method):
        """Advance a fixture record to the next state.

        The policy fields guarding each button are computed against the
        state written by the previous transition, so the cache is
        dropped before every call.

        :param record: the record to advance
        :param method: name of the workflow method, e.g.
            ``"action_confirm"``
        """
        record.invalidate_cache()
        getattr(
            record.with_user(cls.admin).with_context(bypass_policy_check=True),
            method,
        )()

    def test_create_project(self):
        """Run the create project tour for ``portfolio_component``.

        IK: docs/portfolio_component/17-create-project.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_project_portfolio_component_create_project",
            login="admin",
        )
