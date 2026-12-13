# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class PortfolioComponentLogicLine(models.Model):
    _name = "portfolio_component.logic_line"
    _inherit = ["portfolio_component.logic_line"]

    # Extension of the logic line with the KPI that measures the stage
    # and the outcome that the stage leads to. The KPI must be one of the
    # KPIs of the component and the outcome one of the outcomes of the
    # component.

    kpi_id = fields.Many2one(
        string="KPI",
        comodel_name="strategy_kpi",
        ondelete="set null",
        help="KPI that measures this stage. It must be one of the KPIs "
        "of the component.",
    )
    outcome_id = fields.Many2one(
        string="Outcome",
        comodel_name="strategy_outcome",
        ondelete="set null",
        help="Outcome that this stage leads to. It must be one of the "
        "outcomes of the component.",
    )

    @api.constrains("kpi_id", "component_id")
    def _check_kpi_scope(self):
        """Require the KPI to be one of the KPIs of the component.

        :raises ValidationError: when the condition method returns False
        """
        for record in self.sudo():
            if not record._check_kpi_scope_condition():
                error_message = (
                    _(
                        """
Context: Create or update component logic line
Database ID: %s
Problem: The KPI must be one of the KPIs of the component.
Solution: Select a KPI of the component or clear the KPI
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_kpi_scope_condition(self):
        """Tell whether the KPI is inside the scope of the component.

        Extension point: override to relax or tighten the rule.

        :return: True when there is no KPI or the KPI is one of the
            KPIs of the component
        """
        self.ensure_one()
        if not self.kpi_id:
            return True
        return self.kpi_id in self.component_id.kpi_ids

    @api.constrains("outcome_id", "component_id")
    def _check_outcome_scope(self):
        """Require the outcome to be one of the outcomes of the component.

        :raises ValidationError: when the condition method returns False
        """
        for record in self.sudo():
            if not record._check_outcome_scope_condition():
                error_message = (
                    _(
                        """
Context: Create or update component logic line
Database ID: %s
Problem: The outcome must be one of the outcomes of the component.
Solution: Select an outcome of the component or clear the outcome
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_outcome_scope_condition(self):
        """Tell whether the outcome is inside the scope of the component.

        Extension point: override to relax or tighten the rule.

        :return: True when there is no outcome or the outcome is one of
            the outcomes of the component
        """
        self.ensure_one()
        if not self.outcome_id:
            return True
        return self.outcome_id in self.component_id.outcome_ids

    def _get_logic_line_label(self):
        """Get the text that names the logic line in an error message.

        :return: stage and description of the line
        :rtype: str
        """
        self.ensure_one()
        stage = dict(self._fields["stage"].selection).get(self.stage, "")
        description = (self.description or "").strip().replace("\n", " ")
        return "%s - %s" % (stage, description[:60])
