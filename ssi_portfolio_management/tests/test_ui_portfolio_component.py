# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0 only SavepointCase prepares
# ``cls.env`` in ``setUpClass``, which is where every work instruction
# Pre-Condition below is built.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiPortfolioComponent(HttpSavepointCase):
    """Tour tests for the ``portfolio_component`` work instructions."""

    @classmethod
    def setUpClass(cls):
        """Create one component per tour, in the state its IK requires.

        ``base.user_admin`` is a member of
        ``portfolio_component_validator_group`` (which implies the
        ``User`` and ``Viewer`` groups) and of
        ``portfolio_component_all_group`` through
        ``security/res_groups/portfolio_component.xml``, so it can run
        every tour below and can see every fixture. Each record still
        gets an explicit ``user_id`` so that the record rules
        ``portfolio_component_internal_user_rule`` and
        ``portfolio_internal_user_rule`` cannot hide it from the tour
        session. Every component gets a unique title: it is the only
        stable key to find its row in the list, because the document
        number is only assigned on start.
        """
        super().setUpClass()
        cls.admin = cls.env.ref("base.user_admin")

        # Pre-Condition 10-cancel.md and 11-terminate.md: the wizards
        # list the reasons of ``ir.model``, so the fixtures must be
        # global to show up regardless of demo data.
        cls.cancel_reason = (
            cls.env["base.cancel_reason"]
            .with_user(cls.admin)
            .create(
                {
                    "name": "Tour Component Cancel Reason",
                    "code": "TOURPCCR",
                    "global_use": True,
                }
            )
        )
        cls.terminate_reason = (
            cls.env["base.terminate_reason"]
            .with_user(cls.admin)
            .create(
                {
                    "name": "Tour Component Terminate Reason",
                    "code": "TOURPCTR",
                    "global_use": True,
                }
            )
        )

        # Pre-Conditions of every component IK: a portfolio that is On
        # Progress. It carries a literal title so the tour can pick it
        # in the dropdown.
        cls.portfolio = cls._create_portfolio("Tour Component Portfolio")
        cls._run_transition(cls.portfolio, "action_open")

        # Pre-Condition 02-edit.md: Draft, progress entered by hand.
        cls.pc_edit = cls._create_component("Edit")

        # Pre-Condition 04-confirm.md: Draft.
        cls.pc_confirm = cls._create_component("Confirm")

        # Pre-Condition 05-approve.md: Waiting for Approval, with
        # ``admin`` among the record's active approvers -- the standard
        # approval.template routes approval to
        # ``portfolio_component_validator_group``.
        cls.pc_approve = cls._create_component("Approve")
        cls._run_transition(cls.pc_approve, "action_confirm")

        # Pre-Condition 06-reject.md: Waiting for Approval.
        cls.pc_reject = cls._create_component("Reject")
        cls._run_transition(cls.pc_reject, "action_confirm")

        # Pre-Condition 07-start.md: Waiting for Approval and fully
        # approved.
        cls.pc_start = cls._create_component("Start")
        cls._run_transition(cls.pc_start, "action_confirm")
        cls._run_transition(cls.pc_start, "action_approve_approval")
        cls._decide_keep(cls.pc_start)

        # Pre-Condition 09-finish.md: On Progress.
        cls.pc_finish = cls._create_component("Finish")
        cls._run_transition(cls.pc_finish, "action_confirm")
        cls._run_transition(cls.pc_finish, "action_approve_approval")
        cls._decide_keep(cls.pc_finish)
        cls._run_transition(cls.pc_finish, "action_open")

        # Pre-Condition 10-cancel.md: Draft, one of the states the
        # cancel policy allows.
        cls.pc_cancel = cls._create_component("Cancel")

        # Pre-Condition 11-terminate.md: On Progress.
        cls.pc_terminate = cls._create_component("Terminate")
        cls._run_transition(cls.pc_terminate, "action_confirm")
        cls._run_transition(cls.pc_terminate, "action_approve_approval")
        cls._decide_keep(cls.pc_terminate)
        cls._run_transition(cls.pc_terminate, "action_open")

        # Pre-Condition 12-restart.md: Cancelled.
        cls.pc_restart = cls._create_component("Reopen")
        cls._run_transition(cls.pc_restart, "action_cancel")

        # Pre-Condition 14-restart-approval.md: Waiting for Approval
        # with no approval.template assigned. The standard template is
        # cleared on the fixture the way a component stuck without
        # approvers looks.
        cls.pc_restart_approval = cls._create_component("StuckApproval")
        cls._run_transition(cls.pc_restart_approval, "action_confirm")
        cls.pc_restart_approval.invalidate_cache()
        cls.pc_restart_approval.sudo().write({"approval_template_id": False})

        # Pre-Condition 16-copy-run-component.md: a previous portfolio
        # that is On Progress with one Run component that is On
        # Progress, and a Draft portfolio that points to it. The Draft
        # portfolio is created without components, so only the button
        # can bring the Run component in -- that is the data delta the
        # tour waits for.
        cls.pc_copy_source = cls._create_component("Copy Run Service")
        cls.pc_copy_source.sudo().write({"title": "Tour Copy Run Service"})
        cls.pc_copy_source.sudo().write({"work_type": "service"})
        cls._run_transition(cls.pc_copy_source, "action_confirm")
        cls._run_transition(cls.pc_copy_source, "action_approve_approval")
        cls._decide_keep(cls.pc_copy_source)
        cls._run_transition(cls.pc_copy_source, "action_open")
        cls.pf_copy_next = cls._create_portfolio(
            "Tour Copy Next Portfolio",
            previous_portfolio_id=cls.portfolio.id,
        )

        # Pre-Condition 15-reload-policy-template.md: Draft, assigned to
        # the standard policy template. The fixture component is
        # created BEFORE the extra template, so only the reload can
        # bring the extra template in -- that is the data delta the tour
        # waits for. The extra template is created last so that it
        # cannot change the template of the fixtures above.
        cls.pc_reload_policy = cls._create_component("PolicyReload")
        standard = cls.env.ref(
            "ssi_portfolio_management.portfolio_component_policy_template"
        )
        cls.env["policy.template"].sudo().create(
            {
                "name": "Tour Component Policy Reloaded",
                "model_id": standard.model_id.id,
                "state_field_id": standard.state_field_id.id,
                "sequence": 900,
                "python_code": "result=True",
            }
        )

    @classmethod
    def _create_portfolio(cls, title, **extra):
        """Create one Draft portfolio.

        :param title: title of the portfolio, unique among the fixtures
        :param extra: further field values for the portfolio
        :return: the new ``portfolio`` record, in Draft
        """
        vals = {
            "title": title,
            "date_start": "2026-01-01",
            "date_end": "2026-12-31",
            "user_id": cls.admin.id,
        }
        vals.update(extra)
        return cls.env["portfolio"].with_user(cls.admin).create(vals)

    @classmethod
    def _create_component(cls, label):
        """Create one Draft component dedicated to a single tour.

        :param label: short scenario name, e.g. ``"Confirm"``
        :return: the new ``portfolio_component`` record, in Draft,
            whose title ``"Tour Component <label>"`` is the key the
            tour uses to find its row
        """
        return (
            cls.env["portfolio_component"]
            .with_user(cls.admin)
            .create(
                {
                    "title": "Tour Component %s" % label,
                    "portfolio_id": cls.portfolio.id,
                    "progress_method": "manual",
                    "date_start": "2026-01-01",
                    "date_end": "2026-12-31",
                    "user_id": cls.admin.id,
                }
            )
        )

    @classmethod
    def _decide_keep(cls, component):
        """Decide Keep on a component in a completed decision cycle.

        A component can only start once a completed cycle of its
        portfolio decides Keep or Improve (``07-start.md``
        Pre-Condition), so every fixture that is started by the setup
        goes through this helper first.

        :param component: the ``portfolio_component`` to decide on
        :return: the completed ``portfolio_cycle`` record
        """
        cycle = (
            cls.env["portfolio_cycle"]
            .with_user(cls.admin)
            .create(
                {
                    "title": "Decision for %s" % component.title,
                    "portfolio_id": cls.portfolio.id,
                    "date_decision": "2026-06-01",
                    "user_id": cls.admin.id,
                    "line_ids": [
                        (0, 0, {"component_id": component.id, "decision": "keep"})
                    ],
                }
            )
        )
        cls._run_transition(cycle, "action_done")
        return cycle

    @classmethod
    def _run_transition(cls, record, method):
        """Advance a fixture record to the next state.

        The policy fields guarding each button are computed from
        ``policy.template`` against the state written by the previous
        transition, so the cache is dropped before every call.

        :param record: the ``portfolio``, ``portfolio_component`` or
            ``portfolio_cycle`` record to advance
        :param method: name of the workflow method, e.g.
            ``"action_confirm"``
        """
        record.invalidate_cache()
        getattr(
            record.with_user(cls.admin).with_context(bypass_policy_check=True),
            method,
        )()

    def test_create(self):
        """Run the create tour for ``portfolio_component``.

        IK: docs/portfolio_component/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_component_create",
            login="admin",
        )

    def test_edit(self):
        """Run the edit tour for ``portfolio_component``.

        IK: docs/portfolio_component/02-edit.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_component_edit",
            login="admin",
        )

    def test_confirm(self):
        """Run the confirm tour for ``portfolio_component``.

        IK: docs/portfolio_component/04-confirm.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_component_confirm",
            login="admin",
        )

    def test_approve(self):
        """Run the approve tour for ``portfolio_component``.

        IK: docs/portfolio_component/05-approve.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_component_approve",
            login="admin",
        )

    def test_reject(self):
        """Run the reject tour for ``portfolio_component``.

        IK: docs/portfolio_component/06-reject.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_component_reject",
            login="admin",
        )

    def test_start(self):
        """Run the start tour for ``portfolio_component``.

        IK: docs/portfolio_component/07-start.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_component_start",
            login="admin",
        )

    def test_finish(self):
        """Run the finish tour for ``portfolio_component``.

        IK: docs/portfolio_component/09-finish.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_component_finish",
            login="admin",
        )

    def test_cancel(self):
        """Run the cancel tour for ``portfolio_component``.

        IK: docs/portfolio_component/10-cancel.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_component_cancel",
            login="admin",
        )

    def test_terminate(self):
        """Run the terminate tour for ``portfolio_component``.

        IK: docs/portfolio_component/11-terminate.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_component_terminate",
            login="admin",
        )

    def test_restart(self):
        """Run the restart tour for ``portfolio_component``.

        IK: docs/portfolio_component/12-restart.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_component_restart",
            login="admin",
        )

    def test_restart_approval(self):
        """Run the restart approval tour for ``portfolio_component``.

        IK: docs/portfolio_component/14-restart-approval.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_component_restart_approval",
            login="admin",
        )

    def test_reload_policy_template(self):
        """Run the reload policy template tour for ``portfolio_component``.

        IK: docs/portfolio_component/15-reload-policy-template.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_component_reload_policy_template",
            login="admin",
        )

    def test_copy_run_component(self):
        """Run the copy Run components tour for ``portfolio``.

        IK: docs/portfolio/16-copy-run-component.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_portfolio_copy_run_component",
            login="admin",
        )
