# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError
from odoo.osv import expression
from odoo.tools import float_compare
from odoo.tools.safe_eval import safe_eval

from odoo.addons.ssi_decorator import ssi_decorator

from .portfolio_cycle_line import DECISION_SELECTION


class PortfolioComponent(models.Model):
    """Represents a component of a portfolio.

    A component is a unit of work of the portfolio (service, process,
    event, program, project or experiment). It is classified by its work
    type, runs in the run or improve mode, and its logic model chains
    the input of the work to its contribution to the North Star. It
    moves through the standard transaction lifecycle: ``draft`` ->
    ``confirm`` (approval) -> ``open`` -> ``done``, with ``cancel``
    available from ``draft``, ``confirm`` and ``open`` and ``terminate``
    available from ``open``.

    The progress of a component is entered manually, derived from the
    weighted milestones, or computed by Python code. While the component
    is in progress its health compares the progress with the share of
    the period that has elapsed, using the thresholds of its portfolio.
    A component proposed after the intake deadline of its portfolio is
    flagged as a late proposal. Components in the run mode of the
    previous portfolio can be copied into the next portfolio. Other
    modules can add their own sources of gap by extending
    ``_get_health_gap``.
    """

    _name = "portfolio_component"
    _inherit = [
        "mixin.transaction_confirm",
        "mixin.transaction_open",
        "mixin.transaction_done",
        "mixin.transaction_cancel",
        "mixin.transaction_terminate",
        "mixin.transaction_date_duration",
        "mixin.localdict",
    ]
    _description = "Portfolio Component"

    # Multiple approval attributes. The final approval does NOT start the
    # component: the user starts it explicitly with the Start button,
    # which is where the pre-checks are evaluated.
    _approval_from_state = "draft"
    _approval_to_state = "confirm"
    _approval_state = "confirm"
    _after_approved_method = False

    # Attributes related to add element on view automatically
    _automatically_insert_view_element = True

    # Attributes related to add element on form view automatically
    _automatically_insert_multiple_approval_page = True
    _automatically_insert_open_policy_fields = True
    _automatically_insert_open_button = True
    _automatically_insert_done_policy_fields = True
    _automatically_insert_done_button = True

    _statusbar_visible_label = "draft,confirm,open,done"
    _policy_field_order = [
        "confirm_ok",
        "approve_ok",
        "reject_ok",
        "restart_approval_ok",
        "open_ok",
        "done_ok",
        "cancel_ok",
        "terminate_ok",
        "restart_ok",
        "manual_number_ok",
    ]
    _header_button_order = [
        "action_confirm",
        "action_approve_approval",
        "action_reject_approval",
        "action_open",
        "action_done",
        "%(ssi_transaction_cancel_mixin.base_select_cancel_reason_action)d",
        "%(ssi_transaction_terminate_mixin.base_select_terminate_reason_action)d",
        "action_restart",
    ]

    # Attributes related to add element on search view automatically
    _state_filter_order = [
        "dom_draft",
        "dom_confirm",
        "dom_reject",
        "dom_open",
        "dom_done",
        "dom_cancel",
        "dom_terminate",
    ]

    # Sequence attribute
    _create_sequence_state = "open"

    title = fields.Char(
        string="Title",
        required=True,
        tracking=True,
        help="Short title that identifies this document. It is shown "
        "next to the document number in the document name.",
    )

    portfolio_id = fields.Many2one(
        string="Portfolio",
        comodel_name="portfolio",
        required=True,
        ondelete="restrict",
        domain="[('company_id', '=', company_id), ('state', '!=', 'cancel')]",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Portfolio that this component belongs to.",
    )
    date_proposal = fields.Date(
        string="Proposal Date",
        default=lambda self: fields.Date.context_today(self),
        readonly=True,
        copy=False,
        help="Date on which this component was proposed to the portfolio.",
    )
    is_late_proposal = fields.Boolean(
        string="Late Proposal",
        compute="_compute_is_late_proposal",
        store=True,
        compute_sudo=True,
        help="Ticked when the component was proposed after the intake "
        "deadline of its portfolio.",
    )
    copied_from_id = fields.Many2one(
        string="Copied From",
        comodel_name="portfolio_component",
        ondelete="set null",
        readonly=True,
        copy=False,
        help="Component of the previous portfolio that this component was "
        "copied from. A component that was already copied is skipped when "
        "the Run components are copied again.",
    )
    owner_id = fields.Many2one(
        string="Owner",
        comodel_name="hr.employee",
        ondelete="restrict",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Employee who is accountable for this component.",
    )
    department_id = fields.Many2one(
        string="Department",
        comodel_name="hr.department",
        ondelete="restrict",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Department that carries out this component.",
    )
    progress_method = fields.Selection(
        string="Progress Method",
        selection=[
            ("manual", "Manual"),
            ("milestone", "Milestones"),
            ("python", "Python Code"),
        ],
        required=True,
        default="milestone",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="How the progress is determined: Manual = entered by hand, "
        "Milestones = weight of the completed milestones, Python Code = "
        "computed by the code below.",
    )
    manual_progress = fields.Float(
        string="Manual Progress (%)",
        default=0.0,
        readonly=True,
        states={
            "draft": [("readonly", False)],
            "open": [("readonly", False)],
        },
        help="Progress entered by hand. Used when the progress method is " "Manual.",
    )
    python_code = fields.Text(
        string="Progress Code",
        readonly=True,
        states={
            "draft": [("readonly", False)],
            "open": [("readonly", False)],
        },
        help="Python code that assigns the progress to ``result``. Used "
        "when the progress method is Python Code. Available variables: "
        "``document`` (this component), ``env``, ``time``, ``datetime`` "
        "and ``dateutil``.",
    )
    python_progress = fields.Float(
        string="Computed Progress (%)",
        default=0.0,
        readonly=True,
        copy=False,
        help="Progress computed by the Compute Progress button from the "
        "progress code.",
    )
    work_type = fields.Selection(
        string="Work Type",
        selection=[
            ("service", "Service"),
            ("process", "Process"),
            ("event", "Event"),
            ("program", "Program"),
            ("project", "Project"),
            ("experiment", "Experiment"),
        ],
        required=True,
        default="project",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Kind of work that this component represents. Services and "
        "processes run in the Run mode, all other kinds in the Improve "
        "mode.",
    )
    portfolio_mode = fields.Selection(
        string="Portfolio Mode",
        selection=[
            ("run", "Run"),
            ("improve", "Improve"),
        ],
        compute="_compute_portfolio_mode",
        store=True,
        readonly=False,
        compute_sudo=True,
        help="Run = keep the work going, Improve = change or build "
        "something. It is filled from the work type and can be "
        "overridden; it is filled again when the work type changes.",
    )
    decision_note = fields.Text(
        string="Decision Note",
        readonly=True,
        states={
            "draft": [("readonly", False)],
            "confirm": [("readonly", False)],
            "open": [("readonly", False)],
            "done": [("readonly", False)],
        },
        help="Reason behind the decision taken on this component.",
    )
    cycle_line_ids = fields.One2many(
        string="Cycle Decisions",
        comodel_name="portfolio_cycle.line",
        inverse_name="component_id",
        readonly=True,
        help="Decisions taken on this component in the cycles of its "
        "portfolio. They are the history of the decisions.",
    )
    portfolio_decision = fields.Selection(
        string="Portfolio Decision",
        selection=DECISION_SELECTION,
        compute="_compute_portfolio_decision",
        store=True,
        compute_sudo=True,
        help="Decision taken on this component in the portfolio review. "
        "It is the decision of the latest completed cycle, by decision "
        "date. The component can start only when it is Keep or Improve.",
    )
    logic_line_ids = fields.One2many(
        string="Logic Model",
        comodel_name="portfolio_component.logic_line",
        inverse_name="component_id",
        readonly=True,
        states={
            "draft": [("readonly", False)],
            "open": [("readonly", False)],
        },
        help="Stages of the logic model of the component, from input to "
        "North Star contribution.",
    )
    milestone_ids = fields.One2many(
        string="Milestones",
        comodel_name="portfolio_component.milestone",
        inverse_name="component_id",
        readonly=True,
        states={
            "draft": [("readonly", False)],
            "open": [("readonly", False)],
        },
        help="Milestones that make up the component.",
    )
    progress = fields.Float(
        string="Progress (%)",
        compute="_compute_progress",
        store=True,
        compute_sudo=True,
        help="Progress of the component, from 0 to 100, according to "
        "the progress method.",
    )
    health = fields.Selection(
        string="Health",
        selection=[
            ("green", "On Track"),
            ("yellow", "At Risk"),
            ("red", "Off Track"),
        ],
        compute="_compute_health",
        store=True,
        compute_sudo=True,
        help="Health of the component while it is in progress: the gap "
        "between the elapsed share of the period and the progress is "
        "compared with the thresholds of the portfolio.",
    )

    @api.depends("date_proposal", "portfolio_id.intake_deadline")
    def _compute_is_late_proposal(self):
        """Flag the components proposed after the intake deadline.

        A portfolio without an intake deadline accepts proposals at any
        time, so its components are never late.
        """
        for record in self:
            result = False
            deadline = record.portfolio_id.intake_deadline
            if deadline and record.date_proposal:
                result = record.date_proposal > deadline
            record.is_late_proposal = result

    @api.depends(
        "cycle_line_ids.decision",
        "cycle_line_ids.cycle_id.state",
        "cycle_line_ids.cycle_id.date_decision",
    )
    def _compute_portfolio_decision(self):
        """Take the decision of the latest completed cycle.

        Only the cycles that are done count. The cycle with the latest
        decision date wins and, for cycles of the same date, the one
        created last. A component without a completed cycle has no
        decision.
        """
        for record in self:
            result = False
            lines = record.cycle_line_ids.filtered(
                lambda r: r.cycle_id.state == "done" and r.decision
            )
            if lines:
                latest = max(
                    lines, key=lambda r: (r.cycle_id.date_decision, r.cycle_id.id)
                )
                result = latest.decision
            record.portfolio_decision = result

    @api.depends("work_type")
    def _compute_portfolio_mode(self):
        """Fill the portfolio mode from the work type.

        Services and processes keep running, so they take the Run mode;
        every other kind of work takes the Improve mode. The compute is
        triggered only by a change of the work type, so a mode that was
        overridden by hand is kept until then.
        """
        for record in self:
            result = "improve"
            if record.work_type in ("service", "process"):
                result = "run"
            record.portfolio_mode = result

    @api.depends(
        "progress_method",
        "manual_progress",
        "python_progress",
        "milestone_ids.weight",
        "milestone_ids.is_done",
    )
    def _compute_progress(self):
        """Compute the progress according to the progress method.

        Manual takes the entered figure, Python Code takes the figure
        computed by the button, and Milestones takes the share of the
        weight of the completed milestones, or 0 when no milestone has
        any weight.
        """
        for record in self:
            result = 0.0
            if record.progress_method == "manual":
                result = record.manual_progress
            elif record.progress_method == "python":
                result = record.python_progress
            else:
                total = sum(record.milestone_ids.mapped("weight"))
                done = sum(record.milestone_ids.filtered("is_done").mapped("weight"))
                if total:
                    result = done * 100.0 / total
            record.progress = result

    @api.depends(
        "state",
        "progress",
        "date_start",
        "date_end",
        "portfolio_id.health_yellow_threshold",
        "portfolio_id.health_red_threshold",
    )
    def _compute_health(self):
        """Compute the health of the components that are in progress.

        The health stays empty outside the ``open`` state. Otherwise
        the gap returned by ``_get_health_gap`` is compared with the
        thresholds of the portfolio: up to the at-risk threshold the
        component is on track, up to the off-track threshold it is at
        risk, and beyond it is off track.

        The elapsed share of the period changes with the date, so the
        daily cron recomputes the health of the running components.
        """
        for record in self:
            result = False
            if record.state == "open":
                gap = record._get_health_gap()
                portfolio = record.portfolio_id
                if gap <= portfolio.health_yellow_threshold:
                    result = "green"
                elif gap <= portfolio.health_red_threshold:
                    result = "yellow"
                else:
                    result = "red"
            record.health = result

    def _get_expected_progress(self):
        """Tell the share of the period that has elapsed today.

        :return: percentage from 0 to 100; a period that has not
            started gives 0 and a period that has ended gives 100
        """
        self.ensure_one()
        today = fields.Date.context_today(self)
        total_days = max((self.date_end - self.date_start).days, 1)
        elapsed_days = (today - self.date_start).days
        return max(0.0, min(100.0, elapsed_days * 100.0 / total_days))

    def _get_health_gap(self):
        """Tell how far the component is behind where it should be.

        Extension point: other modules extend it with their own source
        of gap, for example budget absorption, and return the largest
        gap.

        :return: the expected progress minus the actual progress, in
            percentage points; negative when the component is ahead
        """
        self.ensure_one()
        return self._get_expected_progress() - self.progress

    def action_compute_progress(self):
        """Compute the progress with the Python code of the component.

        The code assigns the figure to ``result``. The figure is stored
        in ``python_progress`` and used when the progress method is
        Python Code.

        :raises UserError: when the code fails
        """
        for record in self:
            localdict = record._get_default_localdict()
            localdict["result"] = 0.0
            try:
                safe_eval(record.python_code or "", localdict, mode="exec", nocopy=True)
                result = float(localdict["result"] or 0.0)
            except Exception as error:  # pylint: disable=broad-except
                error_message = (
                    _(
                        """
Context: Compute component progress
Database ID: %s
Problem: Error evaluating progress code: %s
Solution: Correct the progress code of the component
"""
                    )
                    % (
                        record.id,
                        error,
                    )
                )
                raise UserError(error_message)
            record.python_progress = result

    @api.model
    def _cron_update_health(self):
        """Recompute the health of the components that are in progress.

        The elapsed share of the period moves every day while none of
        the stored dependencies changes, so the health is recomputed
        explicitly.
        """
        components = self.search([("state", "=", "open")])
        self.env.add_to_compute(self._fields["health"], components)
        self.recompute(["health"])

    def _prepare_copy_run_component(self, portfolio):
        """Prepare the values of the copy of this component for a portfolio.

        Public contract used by the Copy Run Components button of the
        portfolio. The values are the defaults of ``copy()``, with the
        portfolio and its period, the link to the source component, the
        portfolio mode, a reset manual progress and the milestones and
        logic lines added. Other modules extend it to
        add their own fields.

        :param portfolio: ``portfolio`` record that receives the copy
        :return: dictionary of values for ``create()``
        :rtype: dict
        """
        self.ensure_one()
        vals = self.copy_data()[0]
        vals.update(
            {
                "portfolio_id": portfolio.id,
                "company_id": portfolio.company_id.id,
                "user_id": self.env.user.id,
                "date_start": portfolio.date_start,
                "date_end": portfolio.date_end,
                "copied_from_id": self.id,
                "portfolio_mode": self.portfolio_mode,
                "manual_progress": 0.0,
            }
        )
        vals["milestone_ids"] = [
            (
                0,
                0,
                {
                    "sequence": milestone.sequence,
                    "name": milestone.name,
                    "weight": milestone.weight,
                },
            )
            for milestone in self.milestone_ids
        ]
        vals["logic_line_ids"] = [
            (
                0,
                0,
                {
                    "sequence": line.sequence,
                    "stage": line.stage,
                    "description": line.description,
                    "assumption": line.assumption,
                },
            )
            for line in self.logic_line_ids
        ]
        return vals

    @ssi_decorator.pre_confirm_check()
    def _10_check_milestone_weight(self):
        """Reject confirming a milestone based component with wrong weights.

        Runs in the ``pre_confirm_check`` slot, so the component stays
        a draft and its milestones can still be corrected. Components
        that do not use milestones pass.

        :raises UserError: when the total weight of the milestones
            differs from 100%
        """
        self.ensure_one()
        self._check_total_milestone_weight("Confirm component", " before confirming")

    @ssi_decorator.pre_open_check()
    def _10_check_cycle_decision(self):
        """Reject starting a component without a Keep or Improve decision.

        Runs in the ``pre_open_check`` slot, before the milestone check.
        The decision is the one of the latest completed cycle of the
        portfolio, so a component without a completed cycle, or whose
        latest decision is Merge, Defer or Stop, cannot start.

        :raises UserError: when the decision is not Keep or Improve
        """
        self.ensure_one()
        if self.portfolio_decision not in ("keep", "improve"):
            error_message = (
                _(
                    """
Context: Start component
Database ID: %s
Problem: The component needs a Keep or Improve decision in a completed cycle.
Solution: Decide Keep or Improve in a cycle of the portfolio and complete it
"""
                )
                % (self.id,)
            )
            raise UserError(error_message)

    @ssi_decorator.pre_open_check()
    def _20_check_milestone_weight(self):
        """Reject starting a milestone based component with wrong weights.

        Runs in the ``pre_open_check`` slot, after the decision check.
        Components that do not use milestones pass.

        :raises UserError: when the total weight of the milestones
            differs from 100%
        """
        self.ensure_one()
        self._check_total_milestone_weight("Start component", "")

    def _check_total_milestone_weight(self, context_label, solution_suffix):
        """Raise when milestone weights of this component do not total 100.

        :param context_label: text shown on the ``Context`` line
        :param solution_suffix: text appended to the ``Solution`` line
        :raises UserError: when the progress method is milestone and
            the total weight differs from 100%
        """
        self.ensure_one()
        if self.progress_method != "milestone":
            return
        total_weight = sum(self.milestone_ids.mapped("weight"))
        if float_compare(total_weight, 100.0, precision_digits=2) != 0:
            error_message = (
                _(
                    """
Context: %s
Database ID: %s
Problem: Total milestone weight must be 100%%.
Solution: Change the weights of the milestones so that they add up to 100%%%s
"""
                )
                % (
                    context_label,
                    self.id,
                    solution_suffix,
                )
            )
            raise UserError(error_message)

    @ssi_decorator.insert_on_form_view()
    def _insert_form_element(self, view_arch):
        if self._automatically_insert_view_element:
            view_arch = self._reconfigure_statusbar_visible(view_arch)
        return view_arch

    @api.model
    def _get_policy_field(self):
        res = super()._get_policy_field()
        policy_field = [
            "confirm_ok",
            "approve_ok",
            "reject_ok",
            "restart_approval_ok",
            "open_ok",
            "done_ok",
            "cancel_ok",
            "terminate_ok",
            "restart_ok",
            "manual_number_ok",
        ]
        res += policy_field
        return res

    @api.depends("name", "title")
    def _compute_display_name(self):
        """Recompute the stored display name.

        The depends cover the document number and the title, so the
        stored name follows a title change.
        """
        super()._compute_display_name()

    def name_get(self):
        """Return ``number - title``, or the title for unnumbered records.

        :return: list of ``(id, display name)`` tuples
        :rtype: list
        """
        result = []
        for record in self:
            title = record.title or ""
            if record.name and record.name != "/":
                name = "%s - %s" % (record.name, title) if title else record.name
            else:
                name = title or "*%s" % record.id
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(
        self, name="", args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Search by document number or by title.

        :param name: text typed by the user
        :param args: extra domain
        :param operator: comparison operator requested by the caller
        :param limit: maximum number of records
        :param name_get_uid: user used to resolve the names
        :return: ids of the matching records
        """
        args = list(args or [])
        domain = []
        if name:
            connector = "&" if operator in expression.NEGATIVE_TERM_OPERATORS else "|"
            domain = [connector, ("name", operator, name), ("title", operator, name)]
        return self._search(
            expression.AND([domain, args]),
            limit=limit,
            access_rights_uid=name_get_uid,
        )
