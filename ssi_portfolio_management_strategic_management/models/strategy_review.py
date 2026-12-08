# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError


class StrategyReview(models.Model):
    _name = "strategy_review"
    _inherit = ["strategy_review"]

    # Extension of the strategy review: the snapshot gets one line for
    # every portfolio component of the plan of the review, with the
    # progress and the health of the component at that moment. The review
    # can also start a rebalancing cycle for every open portfolio of its
    # plan, and the cycles that follow up the review are listed on it.

    cycle_ids = fields.One2many(
        string="Rebalancing Cycles",
        comodel_name="portfolio_cycle",
        inverse_name="review_id",
        readonly=True,
        help="Decision cycles of portfolios that follow up this review.",
    )
    cycle_count = fields.Integer(
        string="Number of Cycles",
        compute="_compute_cycle_count",
        compute_sudo=True,
        help="Number of decision cycles that follow up this review.",
    )

    @api.depends("cycle_ids")
    def _compute_cycle_count(self):
        """Count the decision cycles that follow up the review."""
        for record in self:
            record.cycle_count = len(record.cycle_ids)

    def action_view_cycle(self):
        """Open the decision cycles that follow up the review.

        :return: an ``ir.actions.act_window`` dict
        """
        self.ensure_one()
        waction = self.env["ir.actions.actions"]._for_xml_id(
            "ssi_portfolio_management.portfolio_cycle_action"
        )
        waction.update({"domain": [("review_id", "=", self.id)]})
        return waction

    def _check_start_rebalancing_allowed(self):
        """Reject starting a rebalancing from a review that is not confirmed.

        :raises UserError: when the review is neither confirmed nor done
        """
        self.ensure_one()
        if self.state not in ("confirm", "done"):
            raise UserError(
                _(
                    """
Context: Start rebalancing
Database ID: %s
Problem: A rebalancing can only be started from a confirmed or done review.
Solution: Confirm the review before starting the rebalancing
"""
                )
                % (self.id,)
            )

    def _get_rebalancing_portfolios(self):
        """Return the portfolios that still need a rebalancing cycle.

        These are the open portfolios of the company and of the plan of
        the review, of its department when the review has one, that have
        no cycle tied to this review yet.

        :return: recordset of portfolios
        """
        self.ensure_one()
        domain = [
            ("state", "=", "open"),
            ("company_id", "=", self.company_id.id),
            ("plan_id", "=", self.plan_id.id),
        ]
        if self.department_id:
            domain.append(("department_id", "=", self.department_id.id))
        portfolios = self.env["portfolio"].sudo().search(domain)
        return portfolios - self.sudo().cycle_ids.mapped("portfolio_id")

    def _prepare_rebalancing_cycle(self, portfolio):
        """Prepare the rebalancing cycle of a portfolio.

        :param portfolio: ``portfolio`` record that gets the cycle
        :return: dictionary of values for ``create()``
        :rtype: dict
        """
        self.ensure_one()
        return {
            "title": "Rebalancing - %s" % self.title,
            "portfolio_id": portfolio.id,
            "company_id": portfolio.company_id.id,
            "cycle_type": "review",
            "review_id": self.id,
            "date_decision": fields.Date.context_today(self),
        }

    def action_start_rebalancing(self):
        """Open a rebalancing cycle for every open portfolio of the plan.

        Each cycle is a review cycle tied to this review that starts
        from the latest decisions of its portfolio. A portfolio that
        already has a cycle tied to this review gets no second one, so
        the button can be clicked again.

        :return: window action dictionary that lists the cycles created
        :rtype: dict
        :raises UserError: when the review is neither confirmed nor done
        """
        self.ensure_one()
        self._check_start_rebalancing_allowed()
        cycles = self.env["portfolio_cycle"]
        for portfolio in self._get_rebalancing_portfolios():
            cycle = cycles.create(self._prepare_rebalancing_cycle(portfolio))
            cycle.action_load_previous_decisions()
            cycles |= cycle
        waction = self.env["ir.actions.actions"]._for_xml_id(
            "ssi_portfolio_management.portfolio_cycle_action"
        )
        waction.update({"domain": [("id", "in", cycles.ids)]})
        return waction

    def _get_snapshot_components(self):
        """Return the components that the snapshot copies.

        When the review has a department only the components of that
        department are copied.

        :return: recordset of components of the plan of the review
        """
        self.ensure_one()
        domain = [("plan_id", "=", self.plan_id.id)]
        if self.department_id:
            domain.append(("department_id", "=", self.department_id.id))
        return self.env["portfolio_component"].sudo().search(domain)

    def _prepare_snapshot_lines(self):
        """Add one line for every component to the snapshot lines.

        :return: list of ``create`` commands for ``line_ids``
        """
        self.ensure_one()
        result = super()._prepare_snapshot_lines()
        for component in self._get_snapshot_components():
            result.append(
                (
                    0,
                    0,
                    {
                        "line_type": "initiative",
                        "component_id": component.id,
                        "progress": component.progress,
                        "health": component.health,
                    },
                )
            )
        return result
