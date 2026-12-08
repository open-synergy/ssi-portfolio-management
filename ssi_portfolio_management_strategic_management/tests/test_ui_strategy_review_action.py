# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0 only SavepointCase prepares
# ``cls.env`` in ``setUpClass``; the tour needs no fixture, but the base class
# stays the one of the other tour tests of the repository.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiStrategyReviewActionComponent(HttpSavepointCase):
    """Tour test for the component field of the corrective action.

    The tour needs no fixture: it opens the create form and checks what
    this module adds. ``base.user_admin`` is a member of the validator
    groups of the portfolio and of the strategy modules.
    """

    def test_create(self):
        """Run the create tour for the work instruction.

        IK: docs/strategy_review_action/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_portfolio_management_strategic_management_strategy_review_action_create",
            login="admin",
        )
