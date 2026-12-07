# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0 only SavepointCase prepares
# ``cls.env`` in ``setUpClass``, which is where every work instruction
# Pre-Condition below is built.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiPortfolioCycle(HttpSavepointCase):
    """Tour tests for the ``portfolio_cycle`` work instructions."""

    @classmethod
    def setUpClass(cls):
        """Create one decision cycle per tour, in the state its IK requires.

        ``base.user_admin`` is a member of
        ``portfolio_cycle_validator_group`` (which implies the ``User``
        and ``Viewer`` groups) and of ``portfolio_cycle_all_group``
        through ``security/res_groups/portfolio_cycle.xml``, so it can
        run every tour below and can see every fixture. Each record
        still gets an explicit ``user_id`` so that the record rules
        cannot hide it from the tour session. Every cycle gets a unique
        title: it is the only stable key to find its row in the list,
        because the document number is only assigned when the cycle is
        completed.
        """
        super().setUpClass()
        cls.admin = cls.env.ref("base.user_admin")

        # Pre-Condition 10-cancel.md: the wizard lists the reasons of
        # ``ir.model``, so the fixture must be global to show up
        # regardless of demo data.
        cls.cancel_reason = (
            cls.env["base.cancel_reason"]
            .with_user(cls.admin)
            .create(
                {
                    "name": "Tour Cycle Cancel Reason",
                    "code": "TOURPCYCR",
                    "global_use": True,
                }
            )
        )

        # Pre-Conditions of every cycle IK: a portfolio that is On
        # Progress and has an envelope the allocations fit in.
        cls.portfolio = (
            cls.env["portfolio"]
            .with_user(cls.admin)
            .create(
                {
                    "title": "Tour Cycle Portfolio",
                    "date_start": "2026-01-01",
                    "date_end": "2026-12-31",
                    "amount_envelope": 100.0,
                    "user_id": cls.admin.id,
                }
            )
        )
        cls._run_transition(cls.portfolio, "action_open")

        # Pre-Condition 01-create.md: a component of the portfolio to
        # list on the new cycle.
        cls.create_component = cls._create_component("Create Component")

        # Pre-Condition 03-load-candidates.md: Draft without lines, and
        # a component of the portfolio that only the button can bring in.
        cls.cycle_load = cls._create_cycle("Load", lines=False)
        cls.load_component = cls._create_component("Load Component")

        # Pre-Condition 16-score-components.md: Draft cycle of a running
        # portfolio that has one criterion. The two lines request 80 and
        # 60 against an envelope of 100 and both start with a score of 0,
        # so the tie goes to the smaller request: "Tour Cycle Score Beta" is
        # Above the envelope line and "Tour Cycle Score Alpha" is Below it.
        # Scoring Alpha 90 swaps them, which is the delta the tour waits
        # for.
        cls.score_portfolio = (
            cls.env["portfolio"]
            .with_user(cls.admin)
            .create(
                {
                    "title": "Tour Score Portfolio",
                    "date_start": "2026-01-01",
                    "date_end": "2026-12-31",
                    "amount_envelope": 100.0,
                    "user_id": cls.admin.id,
                    "criterion_ids": [
                        (0, 0, {"name": "Tour Score Criterion", "weight": 100.0})
                    ],
                }
            )
        )
        cls._run_transition(cls.score_portfolio, "action_open")
        criterion = cls.score_portfolio.criterion_ids
        alpha = cls._create_component("Score Alpha", cls.score_portfolio)
        beta = cls._create_component("Score Beta", cls.score_portfolio)
        cls.cycle_score = (
            cls.env["portfolio_cycle"]
            .with_user(cls.admin)
            .create(
                {
                    "title": "Tour Cycle Scoring",
                    "portfolio_id": cls.score_portfolio.id,
                    "date_decision": "2026-03-01",
                    "user_id": cls.admin.id,
                    "line_ids": [
                        (
                            0,
                            0,
                            {
                                "component_id": component.id,
                                "amount_requested": amount,
                                "score_ids": [(0, 0, {"criterion_id": criterion.id})],
                            },
                        )
                        for component, amount in ((alpha, 80.0), (beta, 60.0))
                    ],
                }
            )
        )

        # Pre-Condition 17-load-previous-decisions.md: a running portfolio
        # whose latest completed cycle decided one component, and a Draft
        # review cycle without lines. The component title is a delta only
        # the button can bring into the review cycle.
        cls.review_portfolio = (
            cls.env["portfolio"]
            .with_user(cls.admin)
            .create(
                {
                    "title": "Tour Rebalance Portfolio",
                    "date_start": "2026-01-01",
                    "date_end": "2026-12-31",
                    "amount_envelope": 100.0,
                    "user_id": cls.admin.id,
                }
            )
        )
        cls._run_transition(cls.review_portfolio, "action_open")
        previous_component = cls._create_component(
            "Previous Component", cls.review_portfolio
        )
        cls.cycle_earlier = (
            cls.env["portfolio_cycle"]
            .with_user(cls.admin)
            .create(
                {
                    "title": "Tour Cycle Earlier",
                    "portfolio_id": cls.review_portfolio.id,
                    "date_decision": "2026-02-01",
                    "user_id": cls.admin.id,
                    "line_ids": [
                        (
                            0,
                            0,
                            {
                                "component_id": previous_component.id,
                                "decision": "keep",
                                "amount_allocated": 10.0,
                            },
                        )
                    ],
                }
            )
        )
        cls._run_transition(cls.cycle_earlier, "action_done")
        cls.cycle_rebalance = (
            cls.env["portfolio_cycle"]
            .with_user(cls.admin)
            .create(
                {
                    "title": "Tour Cycle Rebalance",
                    "portfolio_id": cls.review_portfolio.id,
                    "cycle_type": "review",
                    "date_decision": "2026-09-01",
                    "user_id": cls.admin.id,
                }
            )
        )

        # Pre-Condition 04-confirm.md: Draft with a decided line.
        cls.cycle_confirm = cls._create_cycle("Confirm")

        # Pre-Condition 05-approve.md: Waiting for Approval, with
        # ``admin`` among the record's active approvers -- the standard
        # approval.template routes approval to
        # ``portfolio_cycle_validator_group``.
        cls.cycle_approve = cls._create_cycle("Approve")
        cls._run_transition(cls.cycle_approve, "action_confirm")

        # Pre-Condition 06-reject.md: Waiting for Approval.
        cls.cycle_reject = cls._create_cycle("Reject")
        cls._run_transition(cls.cycle_reject, "action_confirm")

        # Pre-Condition 10-cancel.md: Draft, one of the states the
        # cancel policy allows.
        cls.cycle_cancel = cls._create_cycle("Cancel")

        # Pre-Condition 12-restart.md: Cancelled.
        cls.cycle_restart = cls._create_cycle("Reopen")
        cls._run_transition(cls.cycle_restart, "action_cancel")

        # Pre-Condition 14-restart-approval.md: Waiting for Approval
        # with no approval.template assigned, the way a cycle stuck
        # without approvers looks.
        cls.cycle_restart_approval = cls._create_cycle("StuckApproval")
        cls._run_transition(cls.cycle_restart_approval, "action_confirm")
        cls.cycle_restart_approval.invalidate_cache()
        cls.cycle_restart_approval.sudo().write({"approval_template_id": False})

        # Pre-Condition 15-reload-policy-template.md: Draft, assigned to
        # the standard policy template. The fixture cycle is created
        # BEFORE the extra template, so only the reload can bring the
        # extra template in -- that is the data delta the tour waits
        # for. The extra template is created last so that it cannot
        # change the template of the fixtures above.
        cls.cycle_reload_policy = cls._create_cycle("PolicyReload")
        standard = cls.env.ref(
            "ssi_portfolio_management.portfolio_cycle_policy_template"
        )
        cls.env["policy.template"].sudo().create(
            {
                "name": "Tour Cycle Policy Reloaded",
                "model_id": standard.model_id.id,
                "state_field_id": standard.state_field_id.id,
                "sequence": 900,
                "python_code": "result=True",
            }
        )

    @classmethod
    def _create_component(cls, label, portfolio=None):
        """Create one Draft component of a fixture portfolio.

        :param label: short name, e.g. ``"Load Component"``
        :param portfolio: portfolio of the component, the main fixture
            portfolio when omitted
        :return: the new ``portfolio_component`` record, in Draft, whose
            title ``"Tour Cycle <label>"`` is the key the tour uses
        """
        return (
            cls.env["portfolio_component"]
            .with_user(cls.admin)
            .create(
                {
                    "title": "Tour Cycle %s" % label,
                    "portfolio_id": (portfolio or cls.portfolio).id,
                    "progress_method": "manual",
                    "date_start": "2026-01-01",
                    "date_end": "2026-12-31",
                    "user_id": cls.admin.id,
                }
            )
        )

    @classmethod
    def _create_cycle(cls, label, lines=True):
        """Create one Draft cycle dedicated to a single tour.

        :param label: short scenario name, e.g. ``"Confirm"``
        :param lines: when true the cycle gets one line that decides
            Keep with an allocation inside the envelope
        :return: the new ``portfolio_cycle`` record, in Draft, whose
            title ``"Tour Cycle <label>"`` is the key the tour uses
        """
        vals = {
            "title": "Tour Cycle %s" % label,
            "portfolio_id": cls.portfolio.id,
            "date_decision": "2026-03-01",
            "user_id": cls.admin.id,
        }
        if lines:
            component = cls._create_component("Line of %s" % label)
            vals["line_ids"] = [
                (
                    0,
                    0,
                    {
                        "component_id": component.id,
                        "decision": "keep",
                        "amount_allocated": 10.0,
                    },
                )
            ]
        return cls.env["portfolio_cycle"].with_user(cls.admin).create(vals)

    @classmethod
    def _run_transition(cls, record, method):
        """Advance a fixture record to the next state.

        The policy fields guarding each button are computed from
        ``policy.template`` against the state written by the previous
        transition, so the cache is dropped before every call.

        :param record: the ``portfolio`` or ``portfolio_cycle`` record
            to advance
        :param method: name of the workflow method, e.g.
            ``"action_confirm"``
        """
        record.invalidate_cache()
        getattr(
            record.with_user(cls.admin).with_context(bypass_policy_check=True),
            method,
        )()

    def test_create(self):
        """Run the create tour for ``portfolio_cycle``.

        IK: docs/portfolio_cycle/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_cycle_create",
            login="admin",
        )

    def test_load_candidates(self):
        """Run the load candidates tour for ``portfolio_cycle``.

        IK: docs/portfolio_cycle/03-load-candidates.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_cycle_load_candidates",
            login="admin",
        )

    def test_load_previous_decisions(self):
        """Run the load previous decisions tour for ``portfolio_cycle``.

        IK: docs/portfolio_cycle/17-load-previous-decisions.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_cycle_load_previous_decisions",
            login="admin",
        )

    def test_score_components(self):
        """Run the score components tour for ``portfolio_cycle``.

        IK: docs/portfolio_cycle/16-score-components.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_cycle_score_components",
            login="admin",
        )

    def test_confirm(self):
        """Run the confirm tour for ``portfolio_cycle``.

        IK: docs/portfolio_cycle/04-confirm.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_cycle_confirm",
            login="admin",
        )

    def test_approve(self):
        """Run the approve tour for ``portfolio_cycle``.

        IK: docs/portfolio_cycle/05-approve.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_cycle_approve",
            login="admin",
        )

    def test_reject(self):
        """Run the reject tour for ``portfolio_cycle``.

        IK: docs/portfolio_cycle/06-reject.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_cycle_reject",
            login="admin",
        )

    def test_cancel(self):
        """Run the cancel tour for ``portfolio_cycle``.

        IK: docs/portfolio_cycle/10-cancel.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_cycle_cancel",
            login="admin",
        )

    def test_restart(self):
        """Run the restart tour for ``portfolio_cycle``.

        IK: docs/portfolio_cycle/12-restart.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_cycle_restart",
            login="admin",
        )

    def test_restart_approval(self):
        """Run the restart approval tour for ``portfolio_cycle``.

        IK: docs/portfolio_cycle/14-restart-approval.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_cycle_restart_approval",
            login="admin",
        )

    def test_reload_policy_template(self):
        """Run the reload policy template tour for ``portfolio_cycle``.

        IK: docs/portfolio_cycle/15-reload-policy-template.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_cycle_reload_policy_template",
            login="admin",
        )
