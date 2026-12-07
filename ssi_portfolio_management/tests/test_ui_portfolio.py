# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0 only SavepointCase prepares
# ``cls.env`` in ``setUpClass``, which is where every work instruction
# Pre-Condition below is built.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiPortfolio(HttpSavepointCase):
    """Tour tests for the ``portfolio`` work instructions."""

    @classmethod
    def setUpClass(cls):
        """Create one portfolio per tour, in the state its IK requires.

        ``base.user_admin`` is a member of ``portfolio_validator_group``
        (which implies the ``User`` and ``Viewer`` groups) and of
        ``portfolio_all_group`` through
        ``security/res_groups/portfolio.xml``, so it can run every tour
        below and can see every fixture. Each portfolio still gets an
        explicit ``user_id`` so that the record rule
        ``portfolio_internal_user_rule`` cannot hide it from the tour
        session. Every portfolio gets a unique title: it is the only
        stable key to find its row in the list.
        """
        super().setUpClass()
        cls.admin = cls.env.ref("base.user_admin")

        # Pre-Condition 10-cancel.md: the wizard lists the reasons of
        # ``ir.model.all_cancel_reason_ids``, so the fixture must be
        # global to show up regardless of demo data.
        cls.cancel_reason = (
            cls.env["base.cancel_reason"]
            .with_user(cls.admin)
            .create(
                {
                    "name": "Tour Portfolio Cancel Reason",
                    "code": "TOURPFCR",
                    "global_use": True,
                }
            )
        )

        # Pre-Condition 17-set-scoring-criteria.md: Draft, without any
        # criterion, so the criterion name is a delta only the tour adds.
        cls.pf_criteria = cls._create_portfolio("Criteria")

        # Pre-Condition 18-set-composition-target.md: Draft, without a
        # target, so the target figures are a delta only the tour adds.
        cls.pf_composition = cls._create_portfolio("Composition")

        # Pre-Condition 04-confirm.md: Draft.
        cls.pf_confirm = cls._create_portfolio("Confirm")

        # Pre-Condition 05-approve.md: Waiting for Approval, with
        # ``admin`` among the record's active approvers -- the standard
        # approval.template routes approval to
        # ``portfolio_validator_group``.
        cls.pf_approve = cls._create_portfolio("Approve")
        cls._run_transition(cls.pf_approve, "action_confirm")

        # Pre-Condition 06-reject.md: Waiting for Approval.
        cls.pf_reject = cls._create_portfolio("Reject")
        cls._run_transition(cls.pf_reject, "action_confirm")

        # Pre-Condition 09-finish.md: On Progress.
        cls.pf_finish = cls._create_portfolio("Finish")
        cls._run_transition(cls.pf_finish, "action_confirm")
        cls._run_transition(cls.pf_finish, "action_approve_approval")

        # Pre-Condition 10-cancel.md: Draft, one of the states the
        # cancel policy allows.
        cls.pf_cancel = cls._create_portfolio("Cancel")

        # Pre-Condition 12-restart.md: Cancelled.
        cls.pf_restart = cls._create_portfolio("Reopen")
        cls._run_transition(cls.pf_restart, "action_cancel")

        # Pre-Condition 14-restart-approval.md: Waiting for Approval with
        # no approval.template assigned. The standard template is cleared
        # on the fixture the way a portfolio stuck without approvers
        # looks.
        cls.pf_restart_approval = cls._create_portfolio("StuckApproval")
        cls._run_transition(cls.pf_restart_approval, "action_confirm")
        cls.pf_restart_approval.invalidate_cache()
        cls.pf_restart_approval.sudo().write({"approval_template_id": False})

        # Pre-Condition 15-reload-policy-template.md: Draft, assigned to
        # the standard policy template. The fixture portfolio is created
        # BEFORE the extra template, so only the reload can bring the
        # extra template in -- that is the data delta the tour waits for.
        # The extra template is created last so that it cannot change the
        # template of the fixtures above.
        cls.pf_reload_policy = cls._create_portfolio("PolicyReload")
        standard = cls.env.ref("ssi_portfolio_management.portfolio_policy_template")
        cls.env["policy.template"].sudo().create(
            {
                "name": "Tour Policy Reloaded",
                "model_id": standard.model_id.id,
                "state_field_id": standard.state_field_id.id,
                "sequence": 900,
                "python_code": "result=True",
            }
        )

    @classmethod
    def _create_portfolio(cls, label):
        """Create one Draft portfolio dedicated to a single tour.

        :param label: short scenario name, e.g. ``"Confirm"``
        :return: the new ``portfolio`` record, in Draft, whose title
            ``"Tour Portfolio <label>"`` is the key the tour uses to
            find its row
        """
        return (
            cls.env["portfolio"]
            .with_user(cls.admin)
            .create(
                {
                    "title": "Tour Portfolio %s" % label,
                    "date_start": "2026-01-01",
                    "date_end": "2026-12-31",
                    "user_id": cls.admin.id,
                }
            )
        )

    @classmethod
    def _run_transition(cls, portfolio, method):
        """Advance a fixture portfolio to the next state.

        The policy fields guarding each button are computed from
        ``policy.template`` against the state written by the previous
        transition, so the cache is dropped before every call.

        :param portfolio: the ``portfolio`` record to advance
        :param method: name of the workflow method, e.g.
            ``"action_confirm"``
        """
        portfolio.invalidate_cache()
        getattr(
            portfolio.with_user(cls.admin).with_context(bypass_policy_check=True),
            method,
        )()

    def test_create(self):
        """Run the create tour for ``portfolio``.

        IK: docs/portfolio/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_create",
            login="admin",
        )

    def test_confirm(self):
        """Run the confirm tour for ``portfolio``.

        IK: docs/portfolio/04-confirm.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_confirm",
            login="admin",
        )

    def test_approve(self):
        """Run the approve tour for ``portfolio``.

        IK: docs/portfolio/05-approve.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_approve",
            login="admin",
        )

    def test_reject(self):
        """Run the reject tour for ``portfolio``.

        IK: docs/portfolio/06-reject.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_reject",
            login="admin",
        )

    def test_finish(self):
        """Run the finish tour for ``portfolio``.

        IK: docs/portfolio/09-finish.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_finish",
            login="admin",
        )

    def test_cancel(self):
        """Run the cancel tour for ``portfolio``.

        IK: docs/portfolio/10-cancel.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_cancel",
            login="admin",
        )

    def test_restart(self):
        """Run the restart tour for ``portfolio``.

        IK: docs/portfolio/12-restart.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_restart",
            login="admin",
        )

    def test_restart_approval(self):
        """Run the restart approval tour for ``portfolio``.

        IK: docs/portfolio/14-restart-approval.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_restart_approval",
            login="admin",
        )

    def test_reload_policy_template(self):
        """Run the reload policy template tour for ``portfolio``.

        IK: docs/portfolio/15-reload-policy-template.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_reload_policy_template",
            login="admin",
        )

    def test_set_composition_target(self):
        """Run the set composition target tour for ``portfolio``.

        IK: docs/portfolio/18-set-composition-target.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_set_composition_target",
            login="admin",
        )

    def test_set_scoring_criteria(self):
        """Run the set scoring criteria tour for ``portfolio``.

        IK: docs/portfolio/17-set-scoring-criteria.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_set_scoring_criteria",
            login="admin",
        )
