# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from datetime import date, timedelta

from odoo_yaml_test import YamlTransactionCase
from psycopg2 import IntegrityError

from odoo.tests import tagged
from odoo.tools import mute_logger


@tagged("post_install", "-at_install")
class TestPortfolioCostCategory(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the cost category of the components and the portfolio summary.

    The scenarios exercise the default category of a component, the
    summary per category on the portfolio and the exclusion of
    cancelled components. The required rule is checked in plain Python.
    """

    def test_portfolio_cost_category(self):
        """Run the default category and the portfolio summary scenarios."""
        self.run_yaml_scenario("test_data_portfolio_cost_category.yaml")

    @mute_logger("odoo.sql_db")
    def test_cost_category_required(self):
        """Reject a component whose cost category is emptied.

        Pure Python, trigger P5 (L-22): the required rule of the field
        is a ``NOT NULL`` constraint of the database, so the error is
        ``psycopg2.IntegrityError``, which ``expect_error`` does not
        understand. ``mute_logger("odoo.sql_db")`` silences the
        PostgreSQL error line that would otherwise fail the CI log
        check.
        """
        portfolio = self.env["portfolio"].create(
            {
                "title": "Cost category required portfolio",
                "date_start": date.today() - timedelta(days=100),
                "date_end": date.today() + timedelta(days=100),
            }
        )
        component = self.env["portfolio_component"].create(
            {
                "title": "Cost category required component",
                "portfolio_id": portfolio.id,
                "progress_method": "manual",
                "date_start": date.today() - timedelta(days=50),
                "date_end": date.today() + timedelta(days=50),
            }
        )
        self.assertEqual(component.cost_category, "core_service")
        with self.assertRaises(IntegrityError), self.env.cr.savepoint():
            component.write({"cost_category": False})
            component.flush()
