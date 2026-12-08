# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models


class StrategyReview(models.Model):
    _name = "strategy_review"
    _inherit = ["strategy_review"]

    # Extension of the strategy review: the snapshot gets one line for
    # every portfolio component of the plan of the review, with the
    # progress and the health of the component at that moment.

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
