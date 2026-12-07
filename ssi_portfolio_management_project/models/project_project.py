# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class ProjectProject(models.Model):
    _inherit = "project.project"

    # Extension of the core project. A project can be linked to one
    # portfolio component, the unit of work of a portfolio that is
    # carried out through the project. The link is optional and does
    # not change the way the project works.

    portfolio_component_id = fields.Many2one(
        string="Portfolio Component",
        comodel_name="portfolio_component",
        ondelete="set null",
        tracking=True,
        domain="[('company_id', '=', company_id), "
        "('state', 'not in', ['cancel', 'terminate'])]",
        help="Portfolio component that this project carries out. The "
        "component must belong to the same company as the project and "
        "must be neither cancelled nor terminated.",
    )

    @api.constrains("portfolio_component_id", "company_id")
    def _check_portfolio_component_company(self):
        """Reject a project that is linked to a component of another company.

        :raises ValidationError: when the company of the project differs
            from the company of its portfolio component
        """
        for project in self.sudo():
            if not project._check_portfolio_component_company_condition():
                error_message = (
                    _(
                        """
Context: Link a project to a portfolio component
Database ID: %s
Problem: The project and its portfolio component belong to different companies
Solution: Select a component of the company of the project, or change the company
"""
                    )
                    % (project.id,)
                )
                raise ValidationError(error_message)

    def _check_portfolio_component_company_condition(self):
        """Tell whether the company of the project fits its component.

        Extension point: override to relax or tighten the rule without
        touching the error message.

        :return: True when the project has no component or both belong to
            the same company; never raises
        """
        self.ensure_one()
        if not self.portfolio_component_id:
            return True
        return self.portfolio_component_id.company_id == self.company_id
