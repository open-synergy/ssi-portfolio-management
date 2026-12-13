# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError
from odoo.osv import expression

from odoo.addons.ssi_decorator import ssi_decorator


class PortfolioCycle(models.Model):
    """Represents one decision cycle of a portfolio.

    A cycle is a round in which decisions are taken on the components of
    a portfolio: a regular cycle or a periodic review (rebalancing). A
    review cycle can start from the decisions of the latest completed
    cycle, so that only the changes have to be entered. Each
    line of the cycle carries the decision (keep, improve, merge, defer
    or stop) taken on one component, with the amount requested and the
    amount allocated to it. The cycle is the history of the decisions: a
    cycle that is approved can never be changed, so a later cycle never
    overwrites an earlier decision.

    It moves through ``draft`` -> ``confirm`` (approval) -> ``done``, with
    ``cancel`` available from ``draft`` and ``confirm``. The final
    approval completes the cycle directly and a completed cycle is the
    "approved" cycle that the Start of a component looks at. The document
    number is given when the cycle is done.
    """

    _name = "portfolio_cycle"
    _inherit = [
        "mixin.transaction_confirm",
        "mixin.transaction_done",
        "mixin.transaction_cancel",
    ]
    _description = "Portfolio Cycle"

    # Multiple approval attributes. The final approval completes the
    # cycle directly (the approval is the endorsement of the decisions),
    # so there is no Done button.
    _approval_from_state = "draft"
    _approval_to_state = "done"
    _approval_state = "confirm"
    _after_approved_method = "action_done"

    # Attributes related to add element on view automatically
    _automatically_insert_view_element = True

    # Attributes related to add element on form view automatically
    _automatically_insert_multiple_approval_page = True
    _automatically_insert_done_policy_fields = True
    _automatically_insert_done_button = False

    _statusbar_visible_label = "draft,confirm,done"
    _policy_field_order = [
        "confirm_ok",
        "approve_ok",
        "reject_ok",
        "restart_approval_ok",
        "done_ok",
        "cancel_ok",
        "restart_ok",
        "manual_number_ok",
    ]
    _header_button_order = [
        "action_confirm",
        "action_approve_approval",
        "action_reject_approval",
        "%(ssi_transaction_cancel_mixin.base_select_cancel_reason_action)d",
        "action_restart",
    ]

    # Attributes related to add element on search view automatically
    _state_filter_order = [
        "dom_draft",
        "dom_confirm",
        "dom_reject",
        "dom_done",
        "dom_cancel",
    ]

    # Sequence attribute
    _create_sequence_state = "done"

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
        domain="[('company_id', '=', company_id), ('state', '=', 'open')]",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Open portfolio that the decisions of this cycle are about.",
    )
    cycle_type = fields.Selection(
        string="Cycle Type",
        selection=[
            ("regular", "Regular"),
            ("review", "Periodic Review / Rebalancing"),
        ],
        required=True,
        default="regular",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Regular = the normal decision round of the portfolio, "
        "Periodic Review / Rebalancing = a review of the decisions "
        "taken earlier, in which the allocation is rebalanced.",
    )
    date_decision = fields.Date(
        string="Decision Date",
        required=True,
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Date on which the decisions of this cycle are taken. Among "
        "the completed cycles, the one with the latest decision date "
        "gives the current decision of a component.",
    )
    currency_id = fields.Many2one(
        string="Currency",
        comodel_name="res.currency",
        related="portfolio_id.currency_id",
        readonly=True,
        help="Currency of the portfolio, used for the amounts.",
    )
    line_ids = fields.One2many(
        string="Decisions",
        comodel_name="portfolio_cycle.line",
        inverse_name="cycle_id",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Decisions taken in this cycle, one line for each component.",
    )
    scoring_line_ids = fields.One2many(
        string="Scoring",
        comodel_name="portfolio_cycle.line",
        inverse_name="cycle_id",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="The same lines as the decisions, shown in the order of "
        "their rank with the total score and the position against the "
        "envelope line. The score of each criterion is entered on the "
        "line.",
    )
    amount_allocated = fields.Monetary(
        string="Allocated",
        currency_field="currency_id",
        compute="_compute_amount_allocated",
        store=True,
        compute_sudo=True,
        help="Total amount allocated to the components in this cycle. It "
        "cannot exceed the envelope of the portfolio.",
    )

    @api.depends("line_ids.amount_allocated")
    def _compute_amount_allocated(self):
        """Total the amounts allocated on the lines of the cycle."""
        for record in self:
            result = 0.0
            for line in record.line_ids:
                result += line.amount_allocated
            record.amount_allocated = result

    def action_load_candidates(self):
        """Add a line for each component that can still be decided.

        Every component of the portfolio that is not cancelled,
        terminated or done and that has no line in this cycle yet gets a
        new line without a decision. The lines that already exist are
        kept untouched, so the button can be pressed again.

        :raises UserError: when the cycle is not a draft
        """
        for record in self:
            record._check_load_candidates_allowed()
            listed = record.line_ids.mapped("component_id")
            candidates = record.portfolio_id.sudo().component_ids.filtered(
                lambda r, listed=listed: r.state not in ("cancel", "terminate", "done")
                and r not in listed
            )
            criteria = record.portfolio_id.sudo().criterion_ids
            lines = [
                (
                    0,
                    0,
                    {
                        "component_id": component.id,
                        "score_ids": [
                            (0, 0, {"criterion_id": criterion.id})
                            for criterion in criteria
                        ],
                    },
                )
                for component in candidates
            ]
            if lines:
                record.write({"line_ids": lines})

    def action_load_previous_decisions(self):
        """Copy the decisions of the latest completed cycle into this one.

        Every line of the latest completed cycle of the portfolio whose
        component is not cancelled, terminated or done and that has no
        line in this cycle yet becomes a new line. The decision, the
        requested amount, the allocated amount and the reason are copied,
        and so are the scores of the criteria of the portfolio, a
        criterion that was not scored getting 0. The lines that already
        exist are kept untouched, so the button can be pressed again, and
        the earlier cycle is never changed.

        :raises UserError: when the cycle is not a draft
        """
        for record in self:
            record._check_load_previous_decisions_allowed()
            previous = record.portfolio_id._get_latest_done_cycle()
            listed = record.line_ids.mapped("component_id")
            criteria = record.portfolio_id.sudo().criterion_ids
            lines = [
                (0, 0, line._prepare_copy_to_review_cycle(criteria))
                for line in previous.line_ids
                if line.component_id.state not in ("cancel", "terminate", "done")
                and line.component_id not in listed
            ]
            if lines:
                record.write({"line_ids": lines})

    def _check_load_previous_decisions_allowed(self):
        """Reject loading decisions into a cycle that is not a draft.

        :raises UserError: when the cycle is not a draft
        """
        self.ensure_one()
        if self.state != "draft":
            error_message = (
                _(
                    """
Context: Load previous decisions
Database ID: %s
Problem: Previous decisions can only be loaded into a draft cycle.
Solution: Restart the cycle to draft before loading previous decisions
"""
                )
                % (self.id,)
            )
            raise UserError(error_message)

    def action_load_scores(self):
        """Add the scores that the lines of the cycle are still missing.

        Every line that has no score for a criterion of the portfolio
        gets a score of 0 for it. The scores that already exist are kept
        untouched, so the button can be pressed again.

        :raises UserError: when the cycle is not a draft
        """
        for record in self:
            record._check_load_scores_allowed()
            criteria = record.portfolio_id.sudo().criterion_ids
            vals_list = []
            for line in record.line_ids:
                scored = line.score_ids.mapped("criterion_id")
                for criterion in criteria - scored:
                    vals_list.append({"line_id": line.id, "criterion_id": criterion.id})
            self.env["portfolio_cycle.score"].create(vals_list)

    def _check_load_scores_allowed(self):
        """Reject loading scores into a cycle that is not a draft.

        :raises UserError: when the cycle is not a draft
        """
        self.ensure_one()
        if self.state != "draft":
            error_message = (
                _(
                    """
Context: Load scores
Database ID: %s
Problem: Scores can only be loaded into a draft cycle.
Solution: Restart the cycle to draft before loading scores
"""
                )
                % (self.id,)
            )
            raise UserError(error_message)

    def _check_lines_editable(self):
        """Reject changing the lines of cycles that are not drafts.

        The lines are the history of the decisions, so they are frozen
        as soon as the cycle leaves the draft state.

        :raises UserError: when a cycle is not a draft
        """
        for record in self:
            if record.state != "draft":
                error_message = (
                    _(
                        """
Context: Change cycle lines
Database ID: %s
Problem: The lines of a cycle that is not a draft cannot be changed.
Solution: Restart the cycle to draft before changing its lines
"""
                    )
                    % (record.id,)
                )
                raise UserError(error_message)

    def _check_load_candidates_allowed(self):
        """Reject loading candidates into a cycle that is not a draft.

        :raises UserError: when the cycle is not a draft
        """
        self.ensure_one()
        if self.state != "draft":
            error_message = (
                _(
                    """
Context: Load candidates
Database ID: %s
Problem: Candidates can only be loaded into a draft cycle.
Solution: Restart the cycle to draft before loading candidates
"""
                )
                % (self.id,)
            )
            raise UserError(error_message)

    @ssi_decorator.pre_confirm_check()
    def _10_check_line_decision(self):
        """Reject confirming a cycle with a line that has no decision.

        Runs in the ``pre_confirm_check`` slot, so the cycle stays a
        draft and the lines can still be completed.

        :raises UserError: when a line has no decision
        """
        self.ensure_one()
        if self.line_ids.filtered(lambda r: not r.decision):
            error_message = (
                _(
                    """
Context: Confirm cycle
Database ID: %s
Problem: Every line of the cycle needs a decision.
Solution: Select a decision on every line or delete the lines that are not decided
"""
                )
                % (self.id,)
            )
            raise UserError(error_message)

    @ssi_decorator.pre_confirm_check()
    def _20_check_allocation_within_envelope(self):
        """Reject confirming a cycle that allocates more than the envelope.

        Runs in the ``pre_confirm_check`` slot, so the cycle stays a
        draft and the allocation can still be corrected.

        :raises UserError: when the total allocation exceeds the
            envelope of the portfolio
        """
        self.ensure_one()
        total = sum(self.line_ids.mapped("amount_allocated"))
        envelope = self.portfolio_id.amount_envelope
        if self.currency_id.compare_amounts(total, envelope) > 0:
            error_message = (
                _(
                    """
Context: Confirm cycle
Database ID: %s
Problem: The total allocation exceeds the envelope of the portfolio.
Solution: Lower the allocated amounts so that they fit in the envelope
"""
                )
                % (self.id,)
            )
            raise UserError(error_message)

    @ssi_decorator.pre_confirm_check()
    def _20_check_score_complete(self):
        """Reject confirming a cycle with a line that is not fully scored.

        Runs in the ``pre_confirm_check`` slot, so the cycle stays a
        draft and the scores can still be completed. A cycle of a
        portfolio without criteria passes.

        :raises UserError: when a line has no score for a criterion of
            the portfolio
        """
        self.ensure_one()
        criteria = self.portfolio_id.criterion_ids
        incomplete = self.line_ids.filtered(
            lambda r: criteria - r.score_ids.mapped("criterion_id")
        )
        if incomplete:
            error_message = (
                _(
                    """
Context: Confirm cycle
Database ID: %s
Problem: Every line needs a score for every criterion of the portfolio.
Solution: Load the scores and enter a score on every line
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
