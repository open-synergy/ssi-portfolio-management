# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError

from odoo.addons.ssi_decorator import ssi_decorator


class PortfolioComponent(models.Model):
    _name = "portfolio_component"
    _inherit = ["portfolio_component"]

    # Extension of the portfolio component with the strategy it serves:
    # the plan, the objectives, the KPIs, the outcomes, the capabilities
    # it builds and the evidence of its contribution. The plan of the
    # component is the plan of its portfolio, the component can only be
    # started while the plan is in progress, and the copy of a Run
    # component into the next portfolio takes the plan of that portfolio.
    # The plan is not required so that a component of a portfolio
    # without a plan keeps working like it does without this module.

    portfolio_id = fields.Many2one(
        domain="[('company_id', '=', company_id), ('state', '!=', 'cancel'),"
        " ('plan_id', '=', plan_id),"
        " '|', ('department_id', '=', False),"
        " ('department_id', 'parent_of', department_id)]",
    )
    plan_id = fields.Many2one(
        string="Plan",
        comodel_name="strategy_plan",
        ondelete="restrict",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Strategy plan that owns this component. It is the plan of "
        "the portfolio of the component.",
    )
    objective_ids = fields.Many2many(
        string="Objectives",
        comodel_name="strategy_objective",
        relation="rel_portfolio_component_2_objective",
        column1="component_id",
        column2="objective_id",
        domain="[('plan_id', '=', plan_id)]",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Objectives of the plan that this component is meant to move.",
    )
    contribution_status = fields.Selection(
        string="Contribution Status",
        selection=[
            ("hypothesis", "Hypothesis"),
            ("candidate", "Candidate"),
            ("proven", "Proven"),
            ("rejected", "Rejected"),
        ],
        required=True,
        default="hypothesis",
        readonly=True,
        states={
            "draft": [("readonly", False)],
            "confirm": [("readonly", False)],
            "open": [("readonly", False)],
            "done": [("readonly", False)],
        },
        help="How far the link between this component and its "
        "objectives and KPIs is supported by evidence: Hypothesis = "
        "assumed, Candidate = first evidence found, Proven = confirmed, "
        "Rejected = refuted.",
    )
    contribution_evidence = fields.Text(
        string="Contribution Evidence",
        readonly=True,
        states={
            "draft": [("readonly", False)],
            "confirm": [("readonly", False)],
            "open": [("readonly", False)],
            "done": [("readonly", False)],
        },
        help="Evidence that supports or refutes the contribution of this "
        "component to its objectives and KPIs.",
    )
    capability_ids = fields.Many2many(
        string="Capabilities",
        comodel_name="strategy_capability",
        relation="rel_strategy_capability_2_portfolio_component",
        column1="component_id",
        column2="capability_id",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Capabilities of the organization that this component builds.",
    )
    kpi_ids = fields.Many2many(
        string="KPIs",
        comodel_name="strategy_kpi",
        relation="rel_portfolio_component_2_kpi",
        column1="component_id",
        column2="kpi_id",
        domain="[('objective_id', 'in', objective_ids)]",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="KPIs of the selected objectives that this component is " "meant to move.",
    )
    outcome_ids = fields.Many2many(
        string="Outcomes",
        comodel_name="strategy_outcome",
        relation="rel_portfolio_component_2_outcome",
        column1="component_id",
        column2="outcome_id",
        domain="[('objective_id', 'in', objective_ids)]",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Outcomes of the selected objectives that this component " "leads to.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        """Create components that take the plan of their portfolio.

        A plan given in the values is kept as is, so that the constraint
        of the component can judge it. Otherwise the component takes the
        plan of its portfolio.

        :param vals_list: list of dictionaries of values for ``create()``
        :return: the created components
        """
        for vals in vals_list:
            if vals.get("portfolio_id") and "plan_id" not in vals:
                portfolio = self.env["portfolio"].browse(vals["portfolio_id"])
                vals["plan_id"] = portfolio.sudo().plan_id.id
        return super().create(vals_list)

    @api.onchange("portfolio_id")
    def onchange_plan_id(self):
        """Fill the plan with the one of the portfolio."""
        self.plan_id = self.portfolio_id.plan_id

    @api.onchange("plan_id")
    def onchange_plan_scope(self):
        """Clear the objectives, KPIs and outcomes of another plan."""
        plan = self.plan_id
        self.objective_ids = self.objective_ids.filtered(lambda r: r.plan_id == plan)
        self.kpi_ids = self.kpi_ids.filtered(
            lambda r: r.objective_id in self.objective_ids
        )
        self.outcome_ids = self.outcome_ids.filtered(
            lambda r: r.objective_id in self.objective_ids
        )

    @api.constrains("plan_id", "portfolio_id")
    def _check_plan_portfolio(self):
        """Reject components that serve another plan than their portfolio.

        :raises ValidationError: when the condition method returns False
        """
        for record in self.sudo():
            if not record._check_plan_portfolio_condition():
                error_message = """
Context: Set portfolio component plan
Database ID: %s
Problem: The plan of the component must be the plan of its portfolio.
Solution: Select the plan of the portfolio, or change the portfolio
""" % (
                    record.id,
                )
                raise ValidationError(_(error_message))

    def _check_plan_portfolio_condition(self):
        """Tell whether the plan is the plan of the portfolio.

        Extension point: override to relax or tighten the rule.

        :return: True when the plan of the component is the plan of its
            portfolio
        """
        self.ensure_one()
        return self.plan_id == self.portfolio_id.plan_id

    def _prepare_copy_run_component(self, portfolio):
        """Prepare the copy of this component with the plan of a portfolio.

        The copy takes the plan of the target portfolio. When that plan
        is another plan than the plan of this component, the objectives,
        KPIs and outcomes belong to the old plan and are left empty.

        :param portfolio: ``portfolio`` record that receives the copy
        :return: dictionary of values for ``create()``
        :rtype: dict
        """
        self.ensure_one()
        vals = super()._prepare_copy_run_component(portfolio)
        vals["plan_id"] = portfolio.plan_id.id
        if portfolio.plan_id != self.plan_id:
            vals["objective_ids"] = [(6, 0, [])]
            vals["kpi_ids"] = [(6, 0, [])]
            vals["outcome_ids"] = [(6, 0, [])]
        return vals

    @ssi_decorator.pre_open_check()
    def _30_check_plan_open(self):
        """Reject starting a component before its plan is in progress.

        Runs in the ``pre_open_check`` slot, so the component stays
        untouched when the check fails. A component without a plan is
        not checked.

        :raises UserError: when the plan is not in progress
        """
        self.ensure_one()
        plan = self.sudo().plan_id
        if plan and plan.state != "open":
            error_message = """
Context: Start initiative
Database ID: %s
Problem: The plan must be in progress before starting initiatives.
Solution: Start the plan before starting this initiative
""" % (
                self.id,
            )
            raise UserError(_(error_message))
