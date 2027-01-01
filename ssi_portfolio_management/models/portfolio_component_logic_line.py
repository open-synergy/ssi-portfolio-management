# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.osv import expression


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

    def name_get(self):
        """Return ``component - stage label``.

        The stage label follows the language of the user. A missing part
        is replaced by ``/``.

        :return: list of ``(id, display name)`` tuples
        :rtype: list
        """
        stages = dict(self._fields["stage"]._description_selection(self.env))
        result = []
        for record in self:
            name = "%s - %s" % (
                record.component_id.display_name or "/",
                stages.get(record.stage) or "/",
            )
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(
        self, name="", args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Search by component or by description.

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
            domain = [
                connector,
                ("component_id", operator, name),
                ("description", operator, name),
            ]
        return self._search(
            expression.AND([domain, args]),
            limit=limit,
            access_rights_uid=name_get_uid,
        )
