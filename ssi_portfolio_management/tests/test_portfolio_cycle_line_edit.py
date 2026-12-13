# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import Form, tagged


@tagged("post_install", "-at_install")
class TestPortfolioCycleLineEdit(YamlTransactionCase):
    """Cover the editing of the saved lines of a draft cycle in a form.

    The rank, the cumulative amount and the envelope position of a line
    are computed from all the lines of the cycle. In a form of a saved
    cycle the lines are virtual records, so they have to be matched by
    key and not by comparing records.
    """

    def setUp(self):
        """Create a portfolio with an envelope and a saved draft cycle.

        Python-only test (P3, L-06): the values of the lines of a
        form are asserted inside the form, which a YAML scenario cannot
        do.
        """
        super().setUp()
        env = self.env(context=dict(self.env.context, bypass_policy_check=True))
        self.portfolio = env["portfolio"].create(
            {
                "title": "Edit portfolio",
                "date_start": "2026-01-01",
                "date_end": "2026-12-31",
                "amount_envelope": 100.0,
            }
        )
        self.criterion = env["portfolio.criterion"].create(
            {
                "portfolio_id": self.portfolio.id,
                "name": "Fit",
                "weight": 100.0,
            }
        )
        self.portfolio.action_open()
        self.components = {}
        for name in ("a", "b", "c", "d"):
            self.components[name] = env["portfolio_component"].create(
                {
                    "title": "Component %s" % name,
                    "portfolio_id": self.portfolio.id,
                    "progress_method": "manual",
                    "date_start": "2026-01-01",
                    "date_end": "2026-12-31",
                }
            )
        scores = {"a": (80.0, 60.0), "b": (70.0, 30.0), "c": (40.0, 20.0)}
        lines = []
        for name, (score, amount) in scores.items():
            lines.append(
                (
                    0,
                    0,
                    {
                        "component_id": self.components[name].id,
                        "amount_requested": amount,
                        "score_ids": [
                            (
                                0,
                                0,
                                {
                                    "criterion_id": self.criterion.id,
                                    "score": score,
                                },
                            )
                        ],
                    },
                )
            )
        self.cycle = env["portfolio_cycle"].create(
            {
                "title": "Edit cycle",
                "portfolio_id": self.portfolio.id,
                "cycle_type": "regular",
                "date_decision": "2026-03-01",
                "line_ids": lines,
            }
        )
        self.cycle.invalidate_cache()

    def _expected(self, rows):
        """Compute the expected ranking of the given rows.

        :param rows: dict of component ID to a tuple of the score and
            the requested amount
        :return: dict of component ID to a tuple of the rank, the
            cumulative amount and the envelope position
        """
        result = {}
        cumulative = 0.0
        ordered = sorted(rows.items(), key=lambda i: (-i[1][0], i[1][1]))
        for position, (component_id, (_score, amount)) in enumerate(ordered, 1):
            cumulative += amount
            envelope = "above" if cumulative <= 100.0 else "below"
            result[component_id] = (position, cumulative, envelope)
        return result

    def _scoring_values(self, form):
        """Read the ranking values shown in the scoring tab of a form.

        :param form: ``Form`` of the cycle
        :return: dict of component ID to a tuple of the rank, the
            cumulative amount and the envelope position
        """
        result = {}
        for index in range(len(form.scoring_line_ids)):
            with form.scoring_line_ids.edit(index) as line:
                result[line.component_id.id] = (
                    line.rank,
                    line.amount_cumulative,
                    line.envelope_position,
                )
        return result

    def test_edit_saved_line_in_form(self):
        """Edit a saved line in a form without error and keep the ranks.

        Python-only test (P3, L-06): asserts the rows of an x2many
        inside a ``Form``.
        """
        a, b, c = (self.components[n] for n in ("a", "b", "c"))
        rows = {a.id: (80.0, 60.0), b.id: (70.0, 30.0), c.id: (40.0, 20.0)}
        form = Form(self.cycle)
        index = 0
        for position in range(len(form.line_ids)):
            with form.line_ids.edit(position) as line:
                if line.component_id == b:
                    index = position
        with form.line_ids.edit(index) as line:
            line.amount_allocated = 5.0
            line.amount_requested = 90.0
        rows[b.id] = (70.0, 90.0)
        self.assertEqual(self._scoring_values(form), self._expected(rows))
        form.save()
        for line in self.cycle.line_ids:
            expected = self._expected(rows)[line.component_id.id]
            self.assertEqual(
                (line.rank, line.amount_cumulative, line.envelope_position),
                expected,
            )
        self.assertEqual(
            self.cycle.line_ids.filtered(
                lambda r: r.component_id == b
            ).amount_requested,
            90.0,
        )

    def test_add_line_in_form(self):
        """Add a line in a form of a saved cycle and rank it.

        Python-only test (P3, L-06): asserts the rows of an x2many
        inside a ``Form``.
        """
        d = self.components["d"]
        form = Form(self.cycle)
        with form.line_ids.new() as line:
            line.component_id = d
            line.amount_requested = 10.0
        form.save()
        new_line = self.cycle.line_ids.filtered(lambda r: r.component_id == d)
        self.assertEqual(new_line.rank, 4)
        self.assertEqual(new_line.amount_cumulative, 120.0)
        self.assertEqual(new_line.envelope_position, "below")
