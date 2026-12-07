# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0 only SavepointCase prepares
# ``cls.env`` in ``setUpClass``, and the fixture below needs it.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiPortfolio(HttpSavepointCase):
    """Tour test for the cost category composition of the portfolio."""

    @classmethod
    def setUpClass(cls):
        """Create the draft portfolio the tour sets a target on.

        The portfolio has an explicit ``user_id`` so that the record
        rule ``portfolio_internal_user_rule`` cannot hide it from the
        tour session, a unique title because the title is the only
        stable key of its list row, and no cost category target, so
        the targets are a delta only the tour adds.
        """
        super().setUpClass()
        cls.admin = cls.env.ref("base.user_admin")
        cls.portfolio = (
            cls.env["portfolio"]
            .with_user(cls.admin)
            .create(
                {
                    "title": "Tour Cost Portfolio Composition",
                    "date_start": "2026-01-01",
                    "date_end": "2026-12-31",
                    "user_id": cls.admin.id,
                }
            )
        )

    def test_set_composition_target(self):
        """Run the set composition target tour for ``portfolio``.

        IK: docs/portfolio/18-set-composition-target.md (E1 delta --
        Additional Fields)
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_analytic_budget_portfolio_set_composition_target",
            login="admin",
        )
