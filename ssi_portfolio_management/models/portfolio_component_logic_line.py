# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class PortfolioComponentLogicLine(models.Model):
    """Represents one stage of the logic model of a portfolio component.

    The logic model is a chain of seven stages, from the input that goes
    into the work to its contribution to the North Star. Every line
    describes one stage and may state the assumption behind it.
    """

    _name = "portfolio_component.logic_line"
    _description = "Portfolio Component - Logic Line"
    _order = "component_id, sequence, id"

    component_id = fields.Many2one(
        string="Component",
        comodel_name="portfolio_component",
        required=True,
        ondelete="cascade",
        help="Component that this logic line belongs to.",
    )
    sequence = fields.Integer(
        string="Sequence",
        default=10,
        help="Order of the line inside the logic model of the component.",
    )
    stage = fields.Selection(
        string="Stage",
        selection=[
            ("input", "Input"),
            ("activity", "Activity"),
            ("output", "Output"),
            ("practice_change", "Practice Change"),
            ("short_outcome", "Short-Term Outcome"),
            ("sustained_outcome", "Sustained Outcome"),
            ("north_star_contribution", "North Star Contribution"),
        ],
        required=True,
        help="Stage of the logic model that this line describes, from "
        "the input of the work to its contribution to the North Star.",
    )
    description = fields.Text(
        string="Description",
        required=True,
        help="What happens at this stage of the logic model.",
    )
    assumption = fields.Text(
        string="Assumption",
        help="Assumption that has to hold for this stage to lead to the " "next one.",
    )
