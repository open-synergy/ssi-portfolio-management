# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import logging

from odoo import SUPERUSER_ID, api, fields

_logger = logging.getLogger(__name__)

# Names that ``openupgrade.get_legacy_name()`` gives, in the 14.0 series,
# to the columns that the migration of ``ssi_strategic_management`` to
# 14.0.2.0.0 keeps for this module. They are written out here so that the
# module does not need ``openupgradelib`` when it is loaded.
LEGACY_DECISION_COLUMN = "openupgrade_legacy_14_0_portfolio_decision"
LEGACY_YELLOW_COLUMN = "openupgrade_legacy_14_0_health_yellow_threshold"
LEGACY_RED_COLUMN = "openupgrade_legacy_14_0_health_red_threshold"

DEFAULT_YELLOW_THRESHOLD = 10.0
DEFAULT_RED_THRESHOLD = 25.0


def _column_exists(cr, table, column):
    """Tell whether a column exists in a table.

    :param cr: the database cursor
    :param table: name of the table
    :param column: name of the column
    :return: True when the column exists
    """
    cr.execute(
        """
        SELECT 1 FROM information_schema.columns
        WHERE table_name = %s AND column_name = %s
        """,
        (table, column),
    )
    return bool(cr.fetchone())


def _get_orphan_component_ids(cr):
    """Return the ids of the components that have no portfolio yet.

    :param cr: the database cursor
    :return: list of ids of ``portfolio_component`` records
    """
    cr.execute(
        "SELECT id FROM portfolio_component "
        "WHERE portfolio_id IS NULL AND plan_id IS NOT NULL ORDER BY id"
    )
    return [row[0] for row in cr.fetchall()]


def _get_thresholds(env, plan):
    """Return the health thresholds of the type of a plan.

    The thresholds were fields of the plan type before the migration and
    are kept in legacy columns. Without those columns, or without a
    value, the defaults of the portfolio apply.

    :param env: the environment
    :param plan: the ``strategy_plan`` of the portfolio
    :return: tuple of the At-Risk and the Off-Track threshold
    """
    cr = env.cr
    result = (DEFAULT_YELLOW_THRESHOLD, DEFAULT_RED_THRESHOLD)
    if not plan.type_id:
        return result
    if not (
        _column_exists(cr, "strategy_plan_type", LEGACY_YELLOW_COLUMN)
        and _column_exists(cr, "strategy_plan_type", LEGACY_RED_COLUMN)
    ):
        return result
    cr.execute(
        "SELECT {}, {} FROM strategy_plan_type WHERE id = %s".format(
            LEGACY_YELLOW_COLUMN, LEGACY_RED_COLUMN
        ),
        (plan.type_id.id,),
    )
    row = cr.fetchone()
    if row and row[0] is not None and row[1] is not None:
        result = (row[0], row[1])
    return result


def _get_legacy_decisions(cr, component_ids):
    """Return the legacy decision of the components that have one.

    :param cr: the database cursor
    :param component_ids: ids of the components to look at
    :return: dictionary ``{component id: legacy decision}``
    """
    if not _column_exists(cr, "portfolio_component", LEGACY_DECISION_COLUMN):
        return {}
    cr.execute(
        "SELECT id, {} FROM portfolio_component "
        "WHERE id IN %s AND {} IS NOT NULL".format(
            LEGACY_DECISION_COLUMN, LEGACY_DECISION_COLUMN
        ),
        (tuple(component_ids),),
    )
    return dict(cr.fetchall())


def _adopt_plan(env, plan, components):
    """Give the components of one plan a portfolio and an initial cycle.

    The portfolio takes the title, the company and the period of the
    plan and the thresholds of the type of the plan. It is written
    straight to ``open`` because the components were already running
    without any approval. The legacy decisions become the lines of one
    completed cycle dated today.

    :param env: the environment
    :param plan: the ``strategy_plan`` of the components
    :param components: ``portfolio_component`` records of the plan that
        have no portfolio
    :return: the created ``portfolio``
    """
    yellow, red = _get_thresholds(env, plan)
    portfolio = env["portfolio"].create(
        {
            "title": plan.title,
            "company_id": plan.company_id.id,
            "date_start": plan.date_start,
            "date_end": plan.date_end,
            "plan_id": plan.id,
            "health_yellow_threshold": yellow,
            "health_red_threshold": red,
        }
    )
    portfolio.write({"state": "open"})
    env.cr.execute(
        "UPDATE portfolio_component SET portfolio_id = %s WHERE id IN %s",
        (portfolio.id, tuple(components.ids)),
    )
    components.invalidate_cache(["portfolio_id"])
    decisions = _get_legacy_decisions(env.cr, components.ids)
    if decisions:
        lines = []
        for component in components.filtered(lambda r: r.id in decisions):
            lines.append(
                (
                    0,
                    0,
                    {
                        "component_id": component.id,
                        "decision": decisions[component.id],
                        "reason": component.decision_note,
                    },
                )
            )
        cycle = env["portfolio_cycle"].create(
            {
                "title": "Initial decisions (migrated)",
                "portfolio_id": portfolio.id,
                "cycle_type": "regular",
                "date_decision": fields.Date.context_today(env["portfolio_cycle"]),
                "line_ids": lines,
            }
        )
        cycle.write({"state": "done"})
    return portfolio


def post_init_hook(cr, registry):
    """Adopt the initiatives that the migration left without a portfolio.

    The upgrade of ``ssi_strategic_management`` turns the old initiatives
    into portfolio components that have a plan but no portfolio. For
    every plan of such components the hook creates one open portfolio,
    gives the components that portfolio and, for the components that had
    a decision, creates one completed cycle that holds it. The legacy
    columns are not dropped. A database without such components is not
    touched, and a second run finds nothing left to adopt.

    :param cr: the database cursor
    :param registry: the registry of the database
    """
    env = api.Environment(cr, SUPERUSER_ID, {"bypass_policy_check": True})
    component_ids = _get_orphan_component_ids(cr)
    if not component_ids:
        return
    components = env["portfolio_component"].browse(component_ids)
    for plan in components.mapped("plan_id"):
        _adopt_plan(env, plan, components.filtered(lambda r: r.plan_id == plan))
    env["portfolio_component"].invalidate_cache()
    env.add_to_compute(
        env["portfolio_component"]._fields["portfolio_decision"], components
    )
    components.recompute(["portfolio_decision"])
    _logger.info("Adopted %s portfolio components", len(component_ids))
