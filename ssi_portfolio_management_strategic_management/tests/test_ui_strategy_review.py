# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0 only SavepointCase prepares
# ``cls.env`` in ``setUpClass``, which is where the Pre-Condition of the
# work instructions below is built.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiStrategyReviewComponent(HttpSavepointCase):
    """Tour tests for the review work instructions that this module extends.

    ``base.user_admin`` is a member of the validator groups of the
    portfolio and of the strategy modules, so it can run the tours. The
    records get an explicit ``user_id`` so that the record rules cannot
    hide them from the tour session.
    """

    @classmethod
    def setUpClass(cls):
        """Create the confirmed review and the open portfolio of its plan.

        The review has a snapshot and is waiting for approval, and the
        plan has one portfolio in progress with no cycle yet
        (Pre-Condition ``17-start-rebalancing.md``). The title of the
        review is unique because it is the only stable key of its row.
        """
        super().setUpClass()
        cls.admin = cls.env.ref("base.user_admin")
        plan, _objective = cls._create_plan_with_objective("Review")
        cls.portfolio = (
            cls.env["portfolio"]
            .with_user(cls.admin)
            .create(
                {
                    "title": "Tour Portfolio Rebalancing",
                    "plan_id": plan.id,
                    "date_start": "2026-01-01",
                    "date_end": "2026-12-31",
                    "user_id": cls.admin.id,
                }
            )
        )
        cls._run_transition(cls.portfolio, "action_open")
        cls.review = (
            cls.env["strategy_review"]
            .with_user(cls.admin)
            .create(
                {
                    "title": "Tour Review Rebalancing",
                    "plan_id": plan.id,
                    "date_start": "2026-01-01",
                    "date_end": "2026-03-31",
                    "user_id": cls.admin.id,
                }
            )
        )
        cls.review.action_take_snapshot()
        cls._run_transition(cls.review, "action_confirm")

    @classmethod
    def _create_plan_with_objective(cls, label):
        """Create a plan with one objective for a tour.

        :param label: short name used in the unique titles
        :return: tuple of the ``strategy_plan`` and its
            ``strategy_objective``
        """
        plan_type = (
            cls.env["strategy_plan_type"]
            .with_user(cls.admin)
            .create(
                {
                    "name": "Tour Type %s" % label,
                    "code": "TOUR%s" % label.upper()[:4],
                    "methodology": "bsc",
                    "cascade_level": "department",
                }
            )
        )
        plan = (
            cls.env["strategy_plan"]
            .with_user(cls.admin)
            .create(
                {
                    "title": "Tour Plan %s" % label,
                    "type_id": plan_type.id,
                    "date_start": "2026-01-01",
                    "date_end": "2026-12-31",
                    "user_id": cls.admin.id,
                }
            )
        )
        department = cls.env["hr.department"].create(
            {"name": "Tour Department %s" % label}
        )
        objective = (
            cls.env["strategy_objective"]
            .with_user(cls.admin)
            .create(
                {
                    "title": "Tour Objective %s" % label,
                    "plan_id": plan.id,
                    "department_id": department.id,
                    "perspective_id": cls.env.ref(
                        "ssi_strategic_management.strategy_perspective_financial"
                    ).id,
                    "user_id": cls.admin.id,
                }
            )
        )
        return plan, objective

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

    def test_create(self):
        """Run the create tour for the work instruction.

        IK: docs/strategy_review/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_strategic_management_strategy_review_create",
            login="admin",
        )

    def test_start_rebalancing(self):
        """Run the start rebalancing tour for the work instruction.

        IK: docs/strategy_review/17-start-rebalancing.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_strategic_management_strategy_review_start_rebalancing",
            login="admin",
        )
