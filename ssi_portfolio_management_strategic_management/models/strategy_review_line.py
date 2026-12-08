# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class StrategyReviewLine(models.Model):
    _name = "strategy_review.line"
    _inherit = ["strategy_review.line"]

    # Extension of the review line with the portfolio component that it
    # reviews. The value of the new type keeps the key ``initiative`` so
    # that the lines of the time before the portfolio stay valid. The
    # progress and the health are plain copies taken by the snapshot.

    line_type = fields.Selection(
        selection_add=[("initiative", "Portfolio Component")],
        ondelete={"initiative": "cascade"},
    )
    component_id = fields.Many2one(
        string="Component",
        comodel_name="portfolio_component",
        ondelete="set null",
        help="Portfolio component that is reviewed.",
    )
    progress = fields.Float(
        string="Progress (%)",
        help="Progress of the component at the time of the snapshot.",
    )
    health = fields.Selection(
        string="Health",
        selection=[
            ("green", "On Track"),
            ("yellow", "At Risk"),
            ("red", "Off Track"),
        ],
        help="Health of the component at the time of the snapshot.",
    )

    @api.depends(
        "line_type",
        "objective_id.display_name",
        "kpi_id.name",
        "component_id.display_name",
    )
    def _compute_name(self):
        """Build the name of the line, with the component for its type."""
        super()._compute_name()
        labels = dict(self._fields["line_type"].selection)
        for record in self.filtered(lambda r: r.line_type == "initiative"):
            subject = record.component_id.display_name or ""
            record.name = "%s: %s" % (labels["initiative"], subject)

    def action_open_corrective_actions(self):
        """Open the corrective actions of this line, tied to the component.

        :return: window action dictionary that lists the actions of
            the line in the current window
        :rtype: dict
        """
        self.ensure_one()
        action = super().action_open_corrective_actions()
        context = dict(action.get("context") or {})
        context["default_component_id"] = self.component_id.id
        action["context"] = context
        return action
