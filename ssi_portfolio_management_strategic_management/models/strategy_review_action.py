# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


def _set_action_type_other(records):
    """Turn the actions of a removed type into actions of the type Other.

    :param records: ``strategy_review.action`` records whose type is
        removed with the uninstall of the module
    """
    records.write({"action_type": "other"})


class StrategyReviewAction(models.Model):
    _name = "strategy_review.action"
    _inherit = ["strategy_review.action"]

    # Extension of the corrective action with the portfolio component
    # that the action is about, and with the action types that revise,
    # stop or start a component. The keys of the new types keep the word
    # ``initiative`` so that the actions of the time before the portfolio
    # stay valid. Uninstalling the module turns them into the type Other.

    action_type = fields.Selection(
        selection_add=[
            ("revise_initiative", "Revise Component"),
            ("stop_initiative", "Stop Component"),
            ("new_initiative", "New Component"),
        ],
        ondelete={
            "revise_initiative": _set_action_type_other,
            "stop_initiative": _set_action_type_other,
            "new_initiative": _set_action_type_other,
        },
    )
    component_id = fields.Many2one(
        string="Component",
        comodel_name="portfolio_component",
        ondelete="set null",
        help="Portfolio component that this action is about. Required "
        "to revise or stop a component.",
    )

    @api.constrains("action_type", "component_id")
    def _check_component_required(self):
        """Require the component that the type is about.

        :raises ValidationError: when the component of the type is empty
        """
        for record in self.sudo():
            if (
                record.action_type in ("revise_initiative", "stop_initiative")
                and not record.component_id
            ):
                error_message = (
                    _(
                        """
Context: Create or update strategy review corrective action
Database ID: %s
Problem: The action type %s requires the %s field.
Solution: Select the %s of the action
"""
                    )
                    % (
                        record.id,
                        dict(record._fields["action_type"].selection)[
                            record.action_type
                        ],
                        _("Component"),
                        _("Component"),
                    )
                )
                raise ValidationError(error_message)
