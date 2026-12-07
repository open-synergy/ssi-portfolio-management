# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError


class PortfolioComponent(models.Model):
    _inherit = "portfolio_component"

    # Extension of the portfolio component. A component whose work type is
    # a project or a program is carried out through projects. The link
    # lives on the project (``portfolio_component_id``); the component
    # only reads it back and offers a button that creates the project.

    project_ids = fields.One2many(
        string="Projects",
        comodel_name="project.project",
        inverse_name="portfolio_component_id",
        readonly=True,
        help="Projects that carry out this component.",
    )
    project_count = fields.Integer(
        string="Number of Projects",
        compute="_compute_project_count",
        compute_sudo=True,
        help="Number of projects that carry out this component.",
    )

    @api.depends("project_ids")
    def _compute_project_count(self):
        """Count the projects that carry out the component.

        :return: None
        """
        for record in self:
            record.project_count = len(record.project_ids)

    def action_view_project(self):
        """Open the projects of the component.

        :return: an ``ir.actions.act_window`` dict on ``project.project``
            filtered on this component
        """
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Projects"),
            "res_model": "project.project",
            "view_mode": "tree,form",
            "domain": [("portfolio_component_id", "=", self.id)],
            "context": {
                "default_portfolio_component_id": self.id,
                "default_company_id": self.company_id.id,
            },
        }

    def _prepare_project_data(self):
        """Prepare the values of the project created for this component.

        Extension point: override in a glue module to fill more fields of
        the project, for example its manager or its customer.

        :return: dict of ``project.project`` values
        """
        self.ensure_one()
        return {
            "name": self.display_name,
            "company_id": self.company_id.id,
            "portfolio_component_id": self.id,
        }

    def action_create_project(self):
        """Create a project for the component and open it.

        The project is named after the component, belongs to the company
        of the component and is linked to it. The values come from
        ``_prepare_project_data``.

        :return: an ``ir.actions.act_window`` dict that opens the form of
            the new project
        :raises UserError: when the component is not on progress
        """
        self.ensure_one()
        if self.state != "open":
            error_message = (
                _(
                    """
Context: Create a project from a portfolio component
Database ID: %s
Problem: The component must be On Progress to create a project
Solution: Start the component first, then create its project
"""
                )
                % (self.id,)
            )
            raise UserError(error_message)
        project = self.env["project.project"].create(self._prepare_project_data())
        return {
            "type": "ir.actions.act_window",
            "name": _("Project"),
            "res_model": "project.project",
            "view_mode": "form",
            "res_id": project.id,
            "target": "current",
        }
