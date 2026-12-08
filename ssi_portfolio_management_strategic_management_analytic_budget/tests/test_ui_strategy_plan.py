# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0 only SavepointCase prepares
# ``cls.env`` in ``setUpClass``; the tour needs no fixture, but the base class
# stays the one of the other tour tests of the repository.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiStrategyPlan(HttpSavepointCase):
    """Tour test for the cost tab of the strategy plan.

    The tour needs no fixture: it opens the create form and checks the
    tab this module adds. ``base.user_admin`` is a member of the viewer
    group of the analytic budgets and of the validator groups of the
    strategy modules.
    """

    def test_create(self):
        """Run the create tour for the work instruction.

        IK: docs/strategy_plan/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_strategic_management_analytic_budget_"
            "strategy_plan_create",
            login="admin",
        )
