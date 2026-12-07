# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0 only SavepointCase prepares
# ``cls.env`` in ``setUpClass``; this tour needs no fixture, the delta
# assertion only needs the create form to be rendered.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiPortfolioComponent(HttpSavepointCase):
    """Tour test for the analytic budget fields of the component."""

    def test_create(self):
        """Run the create tour for ``portfolio_component``.

        IK: docs/portfolio_component/01-create.md (E1 delta --
        Additional Fields)
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_analytic_budget_portfolio_component_create",
            login="admin",
        )
