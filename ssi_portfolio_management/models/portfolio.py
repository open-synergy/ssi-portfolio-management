# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from dateutil.relativedelta import relativedelta

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.osv import expression
from odoo.tools import float_compare

from odoo.addons.ssi_decorator import ssi_decorator


class Portfolio(models.Model):
    """Represents a portfolio, the container of a set of components.

    A portfolio has a period, an owner, an intake window and a funding
    envelope. Portfolios can be nested: the total envelope of the
    non-cancelled sub-portfolios must stay within the envelope of the
    parent portfolio, and the period of a sub-portfolio must stay within
    the period of its parent.

    The components of the portfolio are listed on it, and the components
    in the Run mode of the previous portfolio can be copied into it.

    The portfolio also holds the composition it aims at, the share of the
    Run and Improve work, and compares it with the composition of the
    latest completed decision cycle. A review interval tells when the
    next periodic review of the decisions falls due.

    It moves through the transaction lifecycle ``draft`` -> ``confirm``
    (approval) -> ``open`` -> ``done``, with ``cancel`` available from
    ``draft``, ``confirm`` and ``open``. The final approval opens the
    portfolio directly, and a parent portfolio can only be approved after
    every non-cancelled sub-portfolio is open or done.
    """

    _name = "portfolio"
    _inherit = [
        "mixin.transaction_confirm",
        "mixin.transaction_open",
        "mixin.transaction_done",
        "mixin.transaction_cancel",
        "mixin.transaction_date_duration",
    ]
    _description = "Portfolio"
    _parent_store = True

    # Multiple approval attributes. The final approval opens the
    # portfolio directly (the approval is the endorsement), so there is
    # no Start button.
    _approval_from_state = "draft"
    _approval_to_state = "open"
    _approval_state = "confirm"
    _after_approved_method = "action_open"

    # Attributes related to add element on view automatically
    _automatically_insert_view_element = True

    # Attributes related to add element on form view automatically
    _automatically_insert_multiple_approval_page = True
    _automatically_insert_open_policy_fields = True
    _automatically_insert_open_button = False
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
        "restart_ok",
        "manual_number_ok",
    ]
    _header_button_order = [
        "action_confirm",
        "action_approve_approval",
        "action_reject_approval",
        "action_done",
        "%(ssi_transaction_cancel_mixin.base_select_cancel_reason_action)d",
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
    department_id = fields.Many2one(
        string="Department",
        comodel_name="hr.department",
        ondelete="restrict",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Department that is responsible for this portfolio.",
    )
    parent_id = fields.Many2one(
        string="Parent Portfolio",
        comodel_name="portfolio",
        ondelete="restrict",
        index=True,
        domain="[('company_id', '=', company_id)]",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Portfolio that contains this portfolio. Its period must "
        "stay within the period of the parent portfolio and its envelope "
        "counts toward the envelope of the parent portfolio.",
    )
    parent_path = fields.Char(
        string="Parent Path",
        index=True,
        help="Technical path of the portfolio hierarchy.",
    )
    child_ids = fields.One2many(
        string="Sub-Portfolios",
        comodel_name="portfolio",
        inverse_name="parent_id",
        readonly=True,
        help="Portfolios that are contained in this portfolio.",
    )
    owner_id = fields.Many2one(
        string="Owner",
        comodel_name="hr.employee",
        ondelete="restrict",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Employee who is accountable for this portfolio.",
    )
    intake_deadline = fields.Date(
        string="Intake Deadline",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Last day on which proposals are accepted into this "
        "portfolio. A proposal submitted after this date is a late "
        "proposal. Leave empty when the intake window has no end.",
    )
    currency_id = fields.Many2one(
        string="Currency",
        comodel_name="res.currency",
        related="company_id.currency_id",
        readonly=True,
        help="Currency of the company, used for the envelope amounts.",
    )
    amount_envelope = fields.Monetary(
        string="Envelope",
        currency_field="currency_id",
        default=0.0,
        readonly=True,
        states={"draft": [("readonly", False)]},
        tracking=True,
        help="Funding envelope of this portfolio. The total envelope of "
        "its non-cancelled sub-portfolios cannot exceed it.",
    )
    amount_child_envelope = fields.Monetary(
        string="Sub-Portfolio Envelope",
        currency_field="currency_id",
        compute="_compute_amount_child_envelope",
        store=True,
        compute_sudo=True,
        help="Total envelope of the non-cancelled sub-portfolios.",
    )
    health_yellow_threshold = fields.Float(
        string="At-Risk Threshold (%)",
        default=10.0,
        readonly=True,
        states={
            "draft": [("readonly", False)],
            "open": [("readonly", False)],
        },
        help="Components of this portfolio become At Risk when they are "
        "behind schedule by more than this number of percentage points.",
    )
    health_red_threshold = fields.Float(
        string="Off-Track Threshold (%)",
        default=25.0,
        readonly=True,
        states={
            "draft": [("readonly", False)],
            "open": [("readonly", False)],
        },
        help="Components of this portfolio become Off Track when they "
        "are behind schedule by more than this number of percentage "
        "points.",
    )

    component_ids = fields.One2many(
        string="Components",
        comodel_name="portfolio_component",
        inverse_name="portfolio_id",
        readonly=True,
        help="Components that belong to this portfolio.",
    )
    criterion_ids = fields.One2many(
        string="Scoring Criteria",
        comodel_name="portfolio.criterion",
        inverse_name="portfolio_id",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Weighted criteria that the components are scored against "
        "in the decision cycles. They can be changed only while the "
        "portfolio is a draft, and when there are any their weights "
        "must add up to 100% before the portfolio is confirmed.",
    )
    cycle_ids = fields.One2many(
        string="Decision Cycles",
        comodel_name="portfolio_cycle",
        inverse_name="portfolio_id",
        readonly=True,
        help="Decision cycles of this portfolio.",
    )
    cycle_count = fields.Integer(
        string="Number of Cycles",
        compute="_compute_cycle_count",
        help="Number of decision cycles of this portfolio.",
    )
    previous_portfolio_id = fields.Many2one(
        string="Previous Portfolio",
        comodel_name="portfolio",
        ondelete="restrict",
        domain="[('company_id', '=', company_id), ('id', '!=', id)]",
        readonly=True,
        states={
            "draft": [("readonly", False)],
            "open": [("readonly", False)],
        },
        help="Portfolio of the previous period. The components in the Run "
        "mode of that portfolio can be copied into this portfolio.",
    )

    target_run_percent = fields.Float(
        string="Target Run (%)",
        readonly=True,
        states={
            "draft": [("readonly", False)],
            "open": [("readonly", False)],
        },
        help="Share of the allocation that the portfolio aims to spend "
        "on the Run mode. When a target is set, the Run and Improve "
        "targets must add up to 100%. Leave both at 0 for no target.",
    )
    target_improve_percent = fields.Float(
        string="Target Improve (%)",
        readonly=True,
        states={
            "draft": [("readonly", False)],
            "open": [("readonly", False)],
        },
        help="Share of the allocation that the portfolio aims to spend "
        "on the Improve mode. When a target is set, the Run and Improve "
        "targets must add up to 100%. Leave both at 0 for no target.",
    )
    composition_tolerance = fields.Float(
        string="Composition Tolerance (points)",
        default=5.0,
        readonly=True,
        states={
            "draft": [("readonly", False)],
            "open": [("readonly", False)],
        },
        help="Number of percentage points that the actual composition "
        "may differ from the target before the portfolio is flagged as "
        "off its composition target.",
    )
    actual_run_percent = fields.Float(
        string="Actual Run (%)",
        compute="_compute_actual_run_percent",
        compute_sudo=True,
        help="Share of the allocation of the latest completed cycle that "
        "goes to Run components. Only the lines decided Keep or Improve "
        "count. It is 0 when nothing is allocated.",
    )
    actual_improve_percent = fields.Float(
        string="Actual Improve (%)",
        compute="_compute_actual_improve_percent",
        compute_sudo=True,
        help="Share of the allocation of the latest completed cycle that "
        "goes to Improve components. Only the lines decided Keep or "
        "Improve count. It is 0 when nothing is allocated.",
    )
    composition_deviation = fields.Float(
        string="Composition Deviation (points)",
        compute="_compute_composition_deviation",
        compute_sudo=True,
        help="Largest absolute difference, in percentage points, between "
        "the target and the actual composition. It is 0 when there is "
        "no target.",
    )
    is_composition_off = fields.Boolean(
        string="Off Composition Target",
        compute="_compute_is_composition_off",
        compute_sudo=True,
        help="Ticked when the composition deviation is above the "
        "composition tolerance.",
    )
    review_interval_months = fields.Integer(
        string="Review Interval (months)",
        default=0,
        readonly=True,
        states={
            "draft": [("readonly", False)],
            "open": [("readonly", False)],
        },
        help="Number of months between two periodic reviews of the "
        "decisions. 0 means the portfolio has no review schedule.",
    )
    date_last_decision = fields.Date(
        string="Last Decision Date",
        compute="_compute_date_last_decision",
        store=True,
        compute_sudo=True,
        help="Decision date of the latest completed cycle of this " "portfolio.",
    )
    date_next_review = fields.Date(
        string="Next Review Date",
        compute="_compute_date_next_review",
        store=True,
        compute_sudo=True,
        help="Date on which the next periodic review falls due: the "
        "last decision date plus the review interval. Empty when there "
        "is no review interval or no completed cycle.",
    )

    @api.depends(
        "child_ids.amount_envelope",
        "child_ids.state",
    )
    def _compute_amount_child_envelope(self):
        """Total the envelopes of the non-cancelled sub-portfolios."""
        for record in self:
            result = 0.0
            for child in record.child_ids:
                if child.state != "cancel":
                    result += child.amount_envelope
            record.amount_child_envelope = result

    def _get_latest_done_cycle(self):
        """Return the latest completed decision cycle of the portfolio.

        The cycle with the latest decision date wins and, for cycles of
        the same date, the one created last. Extension point: the glue
        modules use it to read the latest decisions. The recordset is
        read with ``sudo`` because the values are only used to compute
        figures of the portfolio.

        :return: a ``portfolio_cycle`` recordset with one record, or an
            empty one when the portfolio has no completed cycle
        """
        self.ensure_one()
        cycles = self.sudo().cycle_ids.filtered(lambda r: r.state == "done")
        result = self.env["portfolio_cycle"].sudo()
        if cycles:
            result = max(cycles, key=lambda r: (r.date_decision, r.id))
        return result

    def _get_actual_percent(self, mode):
        """Return the share of the allocation that goes to one mode.

        The total is the allocation of the lines decided Keep or Improve
        in the latest completed cycle, and the share is the part of it
        whose component is in the given portfolio mode.

        :param mode: portfolio mode, ``"run"`` or ``"improve"``
        :return: percentage between 0 and 100, 0 when nothing is allocated
        """
        self.ensure_one()
        lines = self._get_latest_done_cycle().line_ids.filtered(
            lambda r: r.decision in ("keep", "improve")
        )
        total = sum(lines.mapped("amount_allocated"))
        result = 0.0
        if total:
            part = sum(
                lines.filtered(lambda r: r.component_id.portfolio_mode == mode).mapped(
                    "amount_allocated"
                )
            )
            result = part * 100.0 / total
        return result

    @api.depends(
        "cycle_ids.state",
        "cycle_ids.date_decision",
        "cycle_ids.line_ids.decision",
        "cycle_ids.line_ids.amount_allocated",
        "cycle_ids.line_ids.component_id.portfolio_mode",
    )
    def _compute_actual_run_percent(self):
        """Take the Run share of the latest completed cycle."""
        for record in self:
            record.actual_run_percent = record._get_actual_percent("run")

    @api.depends(
        "cycle_ids.state",
        "cycle_ids.date_decision",
        "cycle_ids.line_ids.decision",
        "cycle_ids.line_ids.amount_allocated",
        "cycle_ids.line_ids.component_id.portfolio_mode",
    )
    def _compute_actual_improve_percent(self):
        """Take the Improve share of the latest completed cycle."""
        for record in self:
            record.actual_improve_percent = record._get_actual_percent("improve")

    @api.depends(
        "target_run_percent",
        "target_improve_percent",
        "actual_run_percent",
        "actual_improve_percent",
    )
    def _compute_composition_deviation(self):
        """Take the largest gap between the target and the actual shares."""
        for record in self:
            result = 0.0
            if record.target_run_percent or record.target_improve_percent:
                result = max(
                    abs(record.target_run_percent - record.actual_run_percent),
                    abs(record.target_improve_percent - record.actual_improve_percent),
                )
            record.composition_deviation = result

    @api.depends("composition_deviation", "composition_tolerance")
    def _compute_is_composition_off(self):
        """Flag a deviation that is above the tolerance."""
        for record in self:
            result = (
                float_compare(
                    record.composition_deviation,
                    record.composition_tolerance,
                    precision_digits=2,
                )
                > 0
            )
            record.is_composition_off = result

    @api.depends("cycle_ids.state", "cycle_ids.date_decision")
    def _compute_date_last_decision(self):
        """Take the decision date of the latest completed cycle."""
        for record in self:
            record.date_last_decision = record._get_latest_done_cycle().date_decision

    @api.depends("date_last_decision", "review_interval_months")
    def _compute_date_next_review(self):
        """Add the review interval to the last decision date.

        There is no next review without a completed cycle or without a
        review interval.
        """
        for record in self:
            result = False
            if record.date_last_decision and record.review_interval_months > 0:
                result = record.date_last_decision + relativedelta(
                    months=record.review_interval_months
                )
            record.date_next_review = result

    @api.depends("cycle_ids")
    def _compute_cycle_count(self):
        """Count the decision cycles of the portfolio."""
        for record in self:
            record.cycle_count = len(record.cycle_ids)

    def action_view_cycle(self):
        """Open the decision cycles of the portfolio.

        :return: an ``ir.actions.act_window`` dict
        """
        self.ensure_one()
        waction = self.env["ir.actions.actions"]._for_xml_id(
            "ssi_portfolio_management.portfolio_cycle_action"
        )
        waction.update(
            {
                "domain": [("portfolio_id", "=", self.id)],
                "context": {"default_portfolio_id": self.id},
            }
        )
        return waction

    def write(self, vals):
        """Reject a new parent that would make a portfolio its own ancestor.

        The check runs before ``super().write()`` because ``_parent_store``
        raises a core ``UserError`` while updating the parent path, which
        happens before any ``@api.constrains`` method is reached.

        :param vals: values to write
        :return: result of the parent ``write``
        :raises ValidationError: when the new parent is the portfolio
            itself or one of its descendants
        """
        if vals.get("parent_id"):
            self._check_parent_not_descendant(vals["parent_id"])
        return super().write(vals)

    def _check_parent_not_descendant(self, parent_id):
        """Reject a parent portfolio that is inside the tree of ``self``.

        :param parent_id: database ID of the new parent portfolio
        :raises ValidationError: when a portfolio would become its own
            ancestor
        """
        branch = self.sudo().search([("id", "child_of", self.ids)])
        if parent_id in branch.ids:
            error_message = _(
                """
Context: Set parent portfolio
Problem: A portfolio cannot be its own ancestor.
Solution: Choose a parent portfolio that is not a sub-portfolio of this one
"""
            )
            raise ValidationError(error_message)

    @api.constrains("amount_envelope", "parent_id", "state")
    def _check_envelope_within_parent(self):
        """Reject sub-portfolio envelopes that exceed the parent envelope.

        The parent of every changed portfolio is evaluated, and so is
        every changed portfolio itself, so that both adding a
        sub-portfolio and lowering the envelope of the parent are
        rejected when the total of the sub-portfolios no longer fits.

        :raises ValidationError: when the condition method returns False
        """
        for portfolio in (self | self.mapped("parent_id")).sudo():
            if not portfolio._check_envelope_condition():
                error_message = (
                    _(
                        """
Context: Set portfolio envelope
Database ID: %s
Problem: Sub-portfolio envelopes exceed the portfolio envelope.
Solution: Lower the envelope of the sub-portfolios or raise the envelope
of the parent portfolio
"""
                    )
                    % (portfolio.id,)
                )
                raise ValidationError(error_message)

    def _check_envelope_condition(self):
        """Tell whether the sub-portfolios fit in the envelope.

        The total is read from the database instead of the stored
        compute, which may not be refreshed yet while the constraint
        runs. Extension point: override to relax or tighten the rule.

        :return: True when the total envelope of the non-cancelled
            sub-portfolios does not exceed the envelope
        """
        self.ensure_one()
        children = self.search([("parent_id", "=", self.id), ("state", "!=", "cancel")])
        total = sum(children.mapped("amount_envelope"))
        currency = self.currency_id
        if currency:
            return currency.compare_amounts(total, self.amount_envelope) <= 0
        return total <= self.amount_envelope

    @api.constrains("parent_id", "date_start", "date_end")
    def _check_period_within_parent(self):
        """Reject sub-portfolios whose period leaves the parent period.

        Both the changed portfolios and their sub-portfolios are
        checked, so that shrinking the period of a parent is rejected
        when a sub-portfolio would fall outside of it.

        :raises ValidationError: when the period condition fails
        """
        for portfolio in (self | self.mapped("child_ids")).sudo():
            if not portfolio._check_period_within_parent_condition():
                error_message = (
                    _(
                        """
Context: Set portfolio period
Database ID: %s
Problem: Portfolio period must be within its parent portfolio period.
Solution: Change the portfolio period to fit the parent portfolio period
"""
                    )
                    % (portfolio.id,)
                )
                raise ValidationError(error_message)

    def _check_period_within_parent_condition(self):
        """Tell whether the period fits in the period of the parent.

        Extension point: override to relax or tighten the rule.

        :return: True when there is no parent or the period is inside
            the parent period
        """
        self.ensure_one()
        parent = self.parent_id
        if not parent:
            return True
        if not (self.date_start and self.date_end):
            return True
        if not (parent.date_start and parent.date_end):
            return True
        return self.date_start >= parent.date_start and self.date_end <= parent.date_end

    @api.constrains("health_yellow_threshold", "health_red_threshold")
    def _check_health_thresholds(self):
        """Reject an at-risk threshold above the off-track threshold.

        :raises ValidationError: when the condition method returns False
        """
        for portfolio in self.sudo():
            if not portfolio._check_health_thresholds_condition():
                error_message = (
                    _(
                        """
Context: Create or update portfolio
Database ID: %s
Problem: The at-risk threshold must not exceed the off-track threshold.
Solution: Lower the at-risk threshold or raise the off-track threshold
"""
                    )
                    % (portfolio.id,)
                )
                raise ValidationError(error_message)

    def _check_health_thresholds_condition(self):
        """Tell whether the health thresholds are consistent.

        Extension point: override to relax or tighten the rule.

        :return: True when the at-risk threshold does not exceed the
            off-track threshold
        """
        self.ensure_one()
        return self.health_yellow_threshold <= self.health_red_threshold

    @api.constrains("target_run_percent", "target_improve_percent")
    def _check_composition_target(self):
        """Reject a composition target that does not add up to 100%.

        :raises ValidationError: when the condition method returns False
        """
        for portfolio in self.sudo():
            if not portfolio._check_composition_target_condition():
                error_message = (
                    _(
                        """
Context: Set composition target
Database ID: %s
Problem: The Run and Improve targets must add up to 100%%.
Solution: Change the targets so that they add up to 100%%, or leave both at 0
"""
                    )
                    % (portfolio.id,)
                )
                raise ValidationError(error_message)

    def _check_composition_target_condition(self):
        """Tell whether the composition target is consistent.

        Extension point: override to relax or tighten the rule.

        :return: True when there is no target, or when both targets are
            between 0 and 100 and add up to 100
        """
        self.ensure_one()
        run = self.target_run_percent
        improve = self.target_improve_percent
        result = True
        if run or improve:
            result = (
                0.0 <= run <= 100.0
                and 0.0 <= improve <= 100.0
                and float_compare(run + improve, 100.0, precision_digits=2) == 0
            )
        return result

    def action_copy_run_component(self):
        """Copy the Run components of the previous portfolio into this one.

        Every component of the previous portfolio that is in the Run mode
        and is neither cancelled nor terminated becomes a draft component
        of this portfolio, with its milestones and logic lines and the
        period of this portfolio. A component that was already copied
        into this portfolio is skipped, so the button can be pressed again
        without creating duplicates. The values come from
        ``portfolio_component._prepare_copy_run_component``.

        :raises UserError: when the portfolio has no previous portfolio or
            is not a draft or open portfolio
        """
        for portfolio in self:
            portfolio._check_copy_run_component_allowed()
            copied_ids = portfolio.component_ids.mapped("copied_from_id").ids
            sources = portfolio.previous_portfolio_id.sudo().component_ids.filtered(
                lambda r, done=copied_ids: r.portfolio_mode == "run"
                and r.state not in ("cancel", "terminate")
                and r.id not in done
            )
            for source in sources:
                vals = source._prepare_copy_run_component(portfolio)
                self.env["portfolio_component"].create(vals)

    def _check_copy_run_component_allowed(self):
        """Reject copying components when the portfolio cannot receive them.

        :raises UserError: when the portfolio has no previous portfolio or
            is not a draft or open portfolio
        """
        self.ensure_one()
        if self.state not in ("draft", "open") or not self.previous_portfolio_id:
            error_message = (
                _(
                    """
Context: Copy Run components
Database ID: %s
Problem: The portfolio needs a previous portfolio and must be draft or open.
Solution: Select the previous portfolio on a draft or open portfolio
"""
                )
                % (self.id,)
            )
            raise UserError(error_message)

    def _check_criteria_editable(self):
        """Reject changing the criteria of portfolios that are not drafts.

        The criteria are the yardstick of the scores, so they are frozen
        as soon as the portfolio leaves the draft state.

        :raises UserError: when a portfolio is not a draft
        """
        for record in self:
            if record.state != "draft":
                error_message = (
                    _(
                        """
Context: Change scoring criteria
Database ID: %s
Problem: The criteria of a portfolio that is not a draft cannot be changed.
Solution: Restart the portfolio to draft before changing its criteria
"""
                    )
                    % (record.id,)
                )
                raise UserError(error_message)

    @ssi_decorator.pre_confirm_check()
    def _20_check_criterion_weight(self):
        """Reject confirming a portfolio whose criteria weights are not 100.

        Runs in the ``pre_confirm_check`` slot, so the portfolio stays a
        draft and the criteria can still be corrected. A portfolio
        without criteria passes.

        :raises UserError: when there are criteria and their total
            weight differs from 100%
        """
        self.ensure_one()
        if not self.criterion_ids:
            return
        total_weight = sum(self.criterion_ids.mapped("weight"))
        if float_compare(total_weight, 100.0, precision_digits=2) != 0:
            error_message = (
                _(
                    """
Context: Confirm portfolio
Database ID: %s
Problem: Total criterion weight must be 100%%.
Solution: Change the weights of the criteria so that they add up to 100%%
"""
                )
                % (self.id,)
            )
            raise UserError(error_message)

    @ssi_decorator.pre_open_check()
    def _10_check_children_open(self):
        """Reject opening a portfolio before its sub-portfolios are open.

        Runs in the ``pre_open_check`` slot, so the portfolio stays
        untouched when the check fails. Cancelled sub-portfolios are
        ignored.

        :raises UserError: when a sub-portfolio is neither open nor done
        """
        self.ensure_one()
        pending = self.child_ids.filtered(
            lambda r: r.state not in ("cancel", "open", "done")
        )
        if pending:
            error_message = (
                _(
                    """
Context: Approve portfolio
Database ID: %s
Problem: Every sub-portfolio must be approved before its parent portfolio.
Solution: Approve the sub-portfolios first or cancel them
"""
                )
                % (self.id,)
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
