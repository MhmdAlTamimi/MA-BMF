import unittest
from datetime import date

from src.datasets.wikidata.cases import make_cases, make_label, make_training, seen_at_cutoff
from src.datasets.wikidata.clean import STUDIED, clean, flags as record_flags
from src.datasets.wikidata.data import histories, is_invalid, span
from src.mutability.history import cutoff_view, make_predictions as predict_entity, past, start_year, with_own
from src.datasets.wikidata.explore import (
    cases, count_rows, eligible, flags, has_gap, holder, outcomes, overlap, returns, without_later_dates,
)
from src.mutability.predictions import belief, make_predictions
from src.mutability.rates import make_rates
from experiments.mutability.evaluation import OUTCOMES, bins, brier, differences, ece, join
from experiments.mutability.history import CONDITIONS as ENTITY_CONDITIONS, ended_as_changed

PRECISION = {4: 9, 7: 10, 10: 11}


def row(value, start, end=None, s="Q1"):
    """A raw row. "2015", "2015-03" and "2015-03-01" give year, month and day precision."""
    def stored(text):
        return (text + "-01-01"[len(text) - 4:] + "T00:00:00Z", PRECISION[len(text)]) if text else (None, None)
    (start, start_prec), (end, end_prec) = stored(start), stored(end)
    return {"s": s, "s_label": None, "v": value, "v_label": None,
            "start": start, "start_prec": start_prec, "end": end, "end_prec": end_prec}


def history(*rows):
    return histories([row(*r) for r in rows], date(2026, 12, 14))[0]["Q1"]


ALICE, BOB = "Q10", "Q20"
CUTOFF, TARGET = date(2012, 12, 31), date(2017, 12, 31)


class Checks(unittest.TestCase):
    def test_span(self):
        for stored, precision, expected in (
            ("2014-02-04T00:00:00Z", 11, (date(2014, 2, 4), date(2014, 2, 4))),
            ("2012-02-01T00:00:00Z", 10, (date(2012, 2, 1), date(2012, 2, 29))),
            ("2012-01-01T00:00:00Z", 9, (date(2012, 1, 1), date(2012, 12, 31))),
            ("2010-01-01T00:00:00Z", 8, (date(2010, 1, 1), date(2019, 12, 31))),
            ("1900-01-01T00:00:00Z", 7, (date(1801, 1, 1), date(1900, 12, 31))),
            ("-2706-01-01T00:00:00Z", 9, None),
            ("202022-10-22T00:00:00Z", 11, None),
            ("+0000-00-00T00:00:00Z", 9, None),
            (None, None, None),
        ):
            with self.subTest(stored=stored, precision=precision):
                self.assertEqual(span(stored, precision), expected)

    def test_end_before_start_allows_for_missing_months(self):
        self.assertFalse(is_invalid(row(ALICE, "2015-06-01", "2015")))
        self.assertTrue(is_invalid(row(ALICE, "2015-06-01", "2014")))

    def test_histories_drop_exact_duplicates_only(self):
        records = history((ALICE, "2010", "2014"), (ALICE, "2010", "2014"), (ALICE, "2010-01-01", "2014"))
        self.assertEqual(len(records), 2)

    def test_planned_end_is_no_end(self):
        self.assertIsNone(history((ALICE, "2024", "2028"))[0].end)

    def test_entity_with_an_invalid_row_is_set_aside(self):
        rows = [row(ALICE, "2010", "2020"), row(BOB, "2015", "2014")]
        self.assertEqual(histories(rows, date(2026, 12, 14))[1], {"Q1"})

    def test_year_is_enough_on_31_december(self):
        records = history((ALICE, "2010", "2012"), (BOB, "2012", "2018"))
        self.assertEqual(holder(records, date(2011, 12, 31))[0], ALICE)
        self.assertEqual(holder(records, CUTOFF)[0], BOB)

    def test_handover_at_new_year(self):
        records = history((ALICE, "2010", "2012-12-31"), (BOB, "2013-01-01", "2018"))
        self.assertEqual(holder(records, CUTOFF)[0], ALICE)

    def test_holder_needs_an_end_and_no_rival(self):
        for rows, reason in (
            ([(ALICE, "2010")], "No end recorded"),
            ([(ALICE, "2010", "2014"), (BOB, "2000")], "Several possible holders"),
            ([(ALICE, "2010", "2014"), (BOB, "2011", "2015")], "Several possible holders"),
            ([(ALICE, "2013", "2014")], "Nobody recorded"),
            ([("29f2043d", "2010", "2014")], "Unknown person or coarse date"),
        ):
            with self.subTest(rows=rows):
                self.assertEqual(holder(history(*rows), CUTOFF), (None, reason))

    def test_the_four_histories_in_the_plan(self):
        for name, rows, expected in (
            ("stays", [(ALICE, "2010", "2020")], (1, 1)),
            ("replaced", [(ALICE, "2010", "2015"), (BOB, "2015", "2020")], (0, 0)),
            ("returns", [(ALICE, "2010", "2014"), (BOB, "2014", "2016"), (ALICE, "2016", "2020")], (0, 1)),
            ("unknown between", [(ALICE, "2010", "2014"), (ALICE, "2016", "2020")], (None, 1)),
        ):
            with self.subTest(name):
                self.assertEqual(outcomes(history(*rows), ALICE, CUTOFF, TARGET), expected)

    def test_outcomes_that_stay_unknown(self):
        for name, rows, expected in (
            ("new holder has no end", [(ALICE, "2010", "2015"), (BOB, "2015")], (0, None)),
            ("nobody after Alice", [(ALICE, "2010", "2015")], (None, None)),
            ("both at the target", [(ALICE, "2010", "2020"), (BOB, "2015", "2020")], (None, None)),
            ("Bob inside Alice's record", [(ALICE, "2010", "2020"), (BOB, "2014", "2016")], (None, 1)),
            ("days inside Alice's record", [(ALICE, "2010", "2020"), (BOB, "2015-03-01", "2015-03-20")], (None, 1)),
            ("one year inside Alice's record", [(ALICE, "2010", "2020"), (BOB, "2016", "2016")], (None, 1)),
            ("Bob has no end, Alice continues", [(ALICE, "2010", "2020"), (BOB, "2014")], (None, None)),
            ("Alice's next term has no end", [(ALICE, "2010", "2014"), (ALICE, "2014"), (BOB, "2016")], (None, None)),
        ):
            with self.subTest(name):
                self.assertEqual(outcomes(history(*rows), ALICE, CUTOFF, TARGET), expected)

    def test_two_terms_join_only_when_the_dates_meet(self):
        for next_start, expected in (("2015-07-01", 1), ("2015-07-02", None)):
            records = history((ALICE, "2010", "2015-06-30"), (ALICE, next_start, "2020"))
            self.assertEqual(outcomes(records, ALICE, CUTOFF, TARGET), (expected, 1))

    def test_a_short_return_inside_the_period_is_a_change(self):
        records = history((ALICE, "2010", "2014-03"), (BOB, "2014-04", "2014-05"), (ALICE, "2014-06", "2020"))
        self.assertEqual(outcomes(records, ALICE, CUTOFF, TARGET), (0, 1))

    def test_gap(self):
        self.assertFalse(has_gap(history((ALICE, "2010", "2014"), (BOB, "2015", "2018"))))
        self.assertTrue(has_gap(history((ALICE, "2010", "2014"), (BOB, "2016", "2018"))))
        self.assertFalse(has_gap(history((ALICE, "2010"), (BOB, "2016", "2018"))))

    def test_overlap_counts_certain_days(self):
        a, b = history((ALICE, "2010", "2015-07-31"), (BOB, "2015-07-01", "2018"))
        self.assertEqual(overlap(a, b), 30)
        a, b = history((ALICE, "2010", "2015"), (BOB, "2015", "2018"))
        self.assertLessEqual(overlap(a, b), 0)

    def test_returns(self):
        for rows, expected in (
            ([(ALICE, "2010", "2012"), (BOB, "2012", "2014"), (ALICE, "2014", "2016")], "documented"),
            ([(ALICE, "2010"), (BOB, "2012", "2014"), (ALICE, "2014", "2016")], "possible"),
            ([(ALICE, "2010", "2016"), (BOB, "2012", "2014"), (ALICE, "2014", "2016")], "possible"),
            ([(ALICE, "2010", "2012"), (ALICE, "2010-01-01", "2012"), (BOB, "2012", "2014")], None),
        ):
            with self.subTest(rows=rows):
                self.assertEqual(returns(history(*rows)), expected)

    def test_flags_separate_repeats_from_returns(self):
        found = flags(history((ALICE, "2010", "2014"), (ALICE, "2010-05-01", "2014")))
        self.assertEqual([name for name, present in found.items() if present],
                         ["Several records, one value", "Same value in more than one record",
                          "Same value, overlapping records"])

    def test_cases_count_every_eligible_entity_once(self):
        rows = [row(ALICE, "2010", "2020", "Q1"), row(ALICE, "2010", "2015", "Q2"), row(BOB, "2015", None, "Q2"),
                row(ALICE, "2010", None, "Q3")]
        entities = histories(rows, date(2026, 12, 14))[0]
        self.assertEqual(eligible(entities, 2012),
                         ({"Q1": ALICE, "Q2": ALICE}, {"One holder": 2, "No end recorded": 1}))
        self.assertEqual(cases(entities, 2012, 5), {(1, 1, "One holder"): 1, (0, None, "No end recorded"): 1})

    def test_later_dates_can_be_hidden(self):
        entities = {"Q1": history((ALICE, "2010", "2012"), (BOB, "2012", "2018"), (ALICE, "2018", "2020"))}
        seen = without_later_dates(entities, CUTOFF)["Q1"]
        self.assertEqual([(r.value, r.end is None) for r in seen], [(ALICE, False), (BOB, True)])

    def test_row_counts(self):
        rows = [row(ALICE, "1990", "1995"), row(ALICE, "1990", "1995"), row(BOB, "1995"),
                row(ALICE, "2010", "2030", "Q2")]
        full, recent = (count_rows((rows, date(2026, 12, 14)), window) for window in (False, True))
        names = ("Rows", "Entities", "Exact duplicates", "No end", "No end, started before 2000",
                 "End after the download day")
        self.assertEqual([full[name] for name in names], [4, 2, 1, 1, 1, 1])
        self.assertEqual([recent[name] for name in names], [2, 2, 0, 1, 1, 1])

    def cleaned(self, *rows):
        """Each cleaned record as value, first year, last year or None, and raw positions."""
        kept, _ = clean([row(*r) for r in rows], date(2026, 12, 14))
        return [(r.value, r.start[0].year, r.end and r.end[1].year, positions) for r, _, positions in kept["Q1"]]

    def test_duplicates_keep_every_row_reference(self):
        rows = [(ALICE, "2010", "2014"), (BOB, "2014", "2016"), (ALICE, "2010", "2014"), (ALICE, "2010-01-01", "2014")]
        kept, _ = clean([row(*r) for r in rows], date(2026, 12, 14))
        self.assertEqual(sorted(n for tenure in kept["Q1"] for n in tenure.rows), [1, 2, 3, 4])
        self.assertEqual(self.cleaned(*rows[:3]), [(ALICE, 2010, 2014, [1, 3]), (BOB, 2014, 2016, [2])])

    def test_every_row_is_kept_or_excluded_once(self):
        rows = [row(ALICE, "2010", "2014"), row(ALICE, "2010", "2014", "Q2"), row(BOB, "2015", "2013", "Q2"),
                {**row(BOB, "2015", None, "Q3"), "start": "202022-10-22T00:00:00Z"}]
        kept, excluded = clean(rows, date(2026, 12, 14))
        self.assertEqual([tenure.rows for tenure in kept["Q1"]], [[1]])
        self.assertEqual(excluded, {2: ("Q2", "another row of this history cannot be placed"),
                                    3: ("Q2", "end before start"), 4: ("Q3", "start cannot be placed")})
        self.assertEqual(list(kept), ["Q1"])

    def test_unknown_ends_keep_their_reason(self):
        unreadable = {**row(ALICE, "2010", "2014"), "end": "20026-02-28T00:00:00Z"}
        kept, _ = clean([row(ALICE, "2000"), unreadable, row(ALICE, "2020", "2030"), row(ALICE, "2021", "2026")],
                        date(2026, 12, 14))
        self.assertEqual([(t.end_state, t.record.end is None) for t in kept["Q1"]],
                         [("missing", True), ("unreadable", True), ("after download", True), ("recorded", False)])

    def test_terms_join_only_when_they_certainly_meet(self):
        for first_end, second, expected in (
            ("2014-06-30", ("2014-07-01", "2018"), [(ALICE, 2010, 2018, [1, 2])]),
            ("2014-06-30", ("2012", "2013"), [(ALICE, 2010, 2014, [1, 2])]),
            ("2014-06-30", ("2014-07-02", "2018"), [(ALICE, 2010, 2014, [1]), (ALICE, 2014, 2018, [2])]),
            ("2014", ("2014", "2018"), [(ALICE, 2010, 2014, [1]), (ALICE, 2014, 2018, [2])]),
            ("2014-06-30", ("2014-07-01", None), [(ALICE, 2010, 2014, [1]), (ALICE, 2014, None, [2])]),
            (None, ("2014-07-01", "2018"), [(ALICE, 2010, None, [1]), (ALICE, 2014, 2018, [2])]),
        ):
            with self.subTest(first_end=first_end, second=second):
                self.assertEqual(self.cleaned((ALICE, "2010", first_end), (ALICE, *second)), expected)

    def test_three_terms_become_one(self):
        self.assertEqual(self.cleaned((ALICE, "2014-07-01", "2016-01-01"), (ALICE, "2010", "2014-06-30"),
                                      (ALICE, "2016-01-01", "2018")), [(ALICE, 2010, 2018, [1, 2, 3])])

    def test_no_join_across_another_or_unknown_holder(self):
        for other in (BOB, "29f2043d"):
            with self.subTest(other=other):
                found = self.cleaned((ALICE, "2010", "2014-06-30"), (other, "2014-06-30", "2014-07-01"),
                                     (ALICE, "2014-07-01", "2018"))
                self.assertEqual([value for value, *_ in found], [ALICE, other, ALICE])

    def test_rival_starting_on_same_day_blocks_join(self):
        found = self.cleaned((ALICE, "2010-01-01", "2014"), (BOB, "2010-01-01", "2012"),
                             (ALICE, "2013", "2018"))
        self.assertEqual(len(found), 3)

    def test_unknown_holders_are_never_joined(self):
        self.assertEqual(len(self.cleaned(("29f2043d", "2010", "2014-06-30"), ("29f2043d", "2014-07-01", "2018"))), 2)

    def test_joining_does_not_change_the_audit_answers(self):
        rows = [row(ALICE, "2010", "2014-06-30"), row(ALICE, "2014-07-01", "2018"), row(BOB, "2018", "2020")]
        kept, _ = clean(rows, date(2026, 12, 14))
        for horizon in (1, 3, 5):
            self.assertEqual(cases({"Q1": [t.record for t in kept["Q1"]]}, 2012, horizon),
                             cases(histories(rows, date(2026, 12, 14))[0], 2012, horizon))

    def test_record_flags(self):
        for rows, expected in (
            ([(ALICE, "2010", "2014-06-30"), (BOB, "2014-07-01", "2018")], []),
            ([(ALICE, "2010", "2014"), (BOB, "2016", "2018")], ["gap before"]),
            ([(ALICE, "2010", "2014"), (BOB, "2014", "2018")], ["possible gap before", "possible competing holder"]),
            ([(ALICE, "2010", "2014-06-30"), (BOB, "2014-06-15", "2018")], ["short overlap"]),
            ([(ALICE, "2010", "2014-06-30"), (BOB, "2012-06-15", "2018")], ["competing holder"]),
            ([(ALICE, "2010"), (BOB, "2014", "2018")], ["possible gap before", "possible competing holder"]),
            ([(ALICE, "2010", "2014-06-30"), ("29f2043d", "2014-07-01", "2018")], ["unknown holder"]),
        ):
            with self.subTest(rows=rows):
                self.assertEqual(record_flags(history(*rows), 1), expected)

    def labels(self, *rows):
        """Persistence and validity of Alice's cases after one, three and five years."""
        entities = {"Q1": history(*rows)}
        made = [make_label(case, entities["Q1"]) for case in make_cases("P169", entities)]
        return [(label["persistence"], label["validity"]) for label in made]

    def test_case_labels_for_the_four_histories_in_the_plan(self):
        for name, rows, expected in (
            ("stays", [(ALICE, "2010", "2020")], [(1, 1)] * 3),
            ("replaced", [(ALICE, "2010", "2015"), (BOB, "2015", "2020")], [(1, 1), (0, 0), (0, 0)]),
            ("returns", [(ALICE, "2010", "2014"), (BOB, "2014", "2016"), (ALICE, "2016", "2020")],
             [(1, 1), (0, 0), (0, 1)]),
            ("unknown between", [(ALICE, "2010", "2014"), (ALICE, "2016", "2020")], [(1, 1), (None, None), (None, 1)]),
        ):
            with self.subTest(name):
                self.assertEqual(self.labels(*rows), expected)

    def test_handover_still_in_progress_at_target(self):
        # Two holders on December 31. The first term ends the following January.
        rows = [(ALICE, "2010", "2014-01-13"), (BOB, "2013-12-13", "2016-09-23")]
        self.assertEqual(self.labels(*rows), [(None, None), (0, 0), (0, None)])
        self.assertIsNone(self.training((ALICE, "2008", "2011-01-13"),
                                        (BOB, "2010-12-13", "2012-05-01"))[2010])

    def test_uncertain_target_holder_leaves_only_persistence(self):
        self.assertEqual(self.labels((ALICE, "2010", "2015"), (BOB, "2015")), [(1, 1), (0, None), (0, None)])

    def test_no_case_without_a_certain_holder(self):
        for rows in ([(ALICE, "2010")], [(ALICE, "2010", "2012")], [(ALICE, "2010", "2014"), (BOB, "2011", "2014")]):
            with self.subTest(rows=rows):
                self.assertEqual(self.labels(*rows), [])

    def test_cases_hold_no_outcome(self):
        case = next(make_cases("P169", {"Q1": history((ALICE, "2010", "2015"), (BOB, "2015", "2020"))}))
        self.assertEqual(case, {"case": "P169-Q1-2012-2013", "property": "P169", "entity": "Q1", "value": ALICE,
                                "cutoff": CUTOFF, "target": date(2013, 12, 31), "years": 1})

    def test_only_the_confirmed_holder_counts_as_in_office_at_the_cutoff(self):
        records = history((ALICE, "2010", "2015"), (BOB, "2015", "2020"))
        self.assertEqual(seen_at_cutoff(records, ALICE), [records[0]._replace(end=(CUTOFF, CUTOFF))])
        self.assertEqual(seen_at_cutoff(records, None), [records[0]._replace(end=None)])
        self.assertEqual(seen_at_cutoff(history((ALICE, "2010", "2012")), None), history((ALICE, "2010", "2012")))

    def test_later_events_change_neither_cases_nor_training(self):
        past = [(BOB, "2001", "2005-06-30"), (ALICE, "2005-07-01")]
        made = []
        for future in ([(ALICE, "2005-07-01", "2013")],
                       [(ALICE, "2005-07-01", "2019-05-03"), (BOB, "2019-05-03", "2024")],
                       [(ALICE, "2005-07-01", "2014"), (BOB, "2014", "2015"), (ALICE, "2015", "2016")]):
            entities = {"Q1": history(past[0], *future)}
            made.append((list(make_cases("P169", entities)), list(make_training("P169", entities))))
        self.assertEqual(made[0], made[1])
        self.assertEqual(made[0], made[2])

    def training(self, *rows):
        return {line["year"]: line["changed"] for line in make_training("P169", {"Q1": history(*rows)})}

    def test_training_counts_a_year_with_several_changes_once(self):
        found = self.training((ALICE, "2009", "2011-03-01"), (BOB, "2011-03-01", "2011-08-01"),
                              (ALICE, "2011-08-01", "2012-12-31"))
        self.assertEqual(found, {2010: 0, 2011: 1, 2012: 0})

    def test_training_never_turns_a_missing_end_into_no_change(self):
        self.assertEqual(self.training((ALICE, "2005")), {})
        self.assertEqual(self.training((ALICE, "2009", "2011"), (BOB, "2012-06", "2012-09")), {2010: 0, 2011: None})

    def test_rates(self):
        years = {"P169": ["0", "0", "0", "1", ""], "P286": ["1", "0"], "P35": [""]}  # the blanks are unknown
        training = [{"property": p, "changed": changed} for p, found in years.items() for changed in found]
        semantic = {"P169": 0.15, "P286": 0.3, "P35": 0.1, "P488": 0.2, "P6": 0.2}
        rates = {r["property"]: r for r in make_rates(training, semantic)}
        self.assertEqual({r["global"] for r in rates.values()}, {2 / 6})
        self.assertEqual([rates[p]["historical"] for p in ("P169", "P286", "P35", "P488")], [0.25, 0.5, None, None])
        self.assertEqual({p: r["semantic"] for p, r in rates.items()}, semantic)
        self.assertAlmostEqual(rates["P169"]["combined"], 0.2)
        self.assertAlmostEqual(rates["P286"]["combined"], 0.4)
        self.assertIsNone(rates["P35"]["combined"])
        # make_training gives numbers and None, the file gives text and blanks
        numbers = [{**x, "changed": int(x["changed"]) if x["changed"] else None} for x in training]
        self.assertEqual(list(make_rates(numbers, semantic)), list(rates.values()))

    def test_belief(self):
        for m, t, expected in ((0.2, 0, 1), (1, 0, 1), (0, 5, 1), (1, 1, 0), (1, 5, 0), (0.2, 3, 0.512)):
            with self.subTest(m=m, t=t):
                self.assertAlmostEqual(belief(m, t), expected)

    def test_the_four_histories_get_one_prediction(self):
        """They share the past and differ after the cutoff, so the labels differ and the predictions do not."""
        past = [("Q30", "2008", "2010-06-30")]  # one change in the four known years, 2009-2012
        for name, future, expected in (
            ("stays", [(ALICE, "2010-07-01", "2020")], (1, 1)),
            ("replaced", [(ALICE, "2010-07-01", "2015"), (BOB, "2015", "2020")], (0, 0)),
            ("returns", [(ALICE, "2010-07-01", "2014"), (BOB, "2014", "2016"), (ALICE, "2016", "2020")], (0, 1)),
            ("unknown between", [(ALICE, "2010-07-01", "2014"), (ALICE, "2016", "2020")], (None, 1)),
        ):
            with self.subTest(name):
                self.assertEqual(self.labels(*past, *future)[-1], expected)
                entities = {"Q1": history(*past, *future)}
                rates = make_rates(list(make_training("P169", entities)), dict.fromkeys(STUDIED, 0.5))
                found = {(x["condition"], x["t"]): x["B"]
                         for x in make_predictions(make_cases("P169", entities), rates)}
                self.assertEqual(len(found), 12)
                for condition, m in (("global", 0.25), ("semantic", 0.5), ("historical", 0.25), ("combined", 0.375)):
                    for t in (1, 3, 5):
                        self.assertAlmostEqual(found[condition, t], (1 - m) ** t)

    def test_scores(self):
        rows = [{"global": b, "persistence": y} for b, y in ((0.82, 1), (0.88, 0), (0.1, 0), (1, 1), (0, 0))]
        self.assertAlmostEqual(brier(rows, "global", "persistence"), (0.18 ** 2 + 0.88 ** 2 + 0.1 ** 2) / 5)
        self.assertEqual([(i, n) for i, (n, _, _) in bins(rows, "global", "persistence").items()],
                         [(0, 1), (1, 1), (8, 2), (9, 1)])
        # gaps of 0, 0.1, |0.85 - 0.5| and 0, weighted by 1, 1, 2 and 1 cases
        self.assertAlmostEqual(ece(rows, "global", "persistence"), (0.1 + 2 * 0.35) / 5)

    def test_only_known_outcomes_are_scored(self):
        names = ("both", "persistence only", "validity only", "neither")
        cases = [{"case": name, "entity": "Q1", "property": "P169", "years": "1"} for name in names]
        predictions = [{"case": name, "condition": "global", "B": "0.5"} for name in names]
        for blank in ("", None):
            labels = [{"case": name, "persistence": a, "validity": b}
                      for name, a, b in zip(names, ("0", "0", blank, blank), ("1", blank, "1", blank))]
            self.assertEqual(len(join(cases, labels, predictions, OUTCOMES)), 1)
            self.assertEqual(len(join(cases, labels, predictions, OUTCOMES[:1])), 2)

    def test_no_condition_overwrites_the_entity_of_a_case(self):
        cases = [{"case": "1", "entity": "Q1", "property": "P169", "years": "1"}]
        predictions = [{"case": "1", "condition": name, "B": "0.5"} for name in ENTITY_CONDITIONS]
        found = join(cases, [{"case": "1", "persistence": "1", "validity": "1"}], predictions, OUTCOMES)
        self.assertEqual((found[0]["entity"], found[0]["property"], found[0]["years"]), ("Q1", "P169", 1))

    def test_intervals_keep_each_entity_together(self):
        def rows(entities):
            beliefs = {"global": 0.5, "semantic": 0.9, "historical": 0.5, "combined": 0.7}
            return [{"entity": s, "persistence": i % 2, **beliefs} for i, s in enumerate(entities)]
        first = next(iter(differences(rows(["Q1"] * 10), OUTCOMES[:1])))  # one entity leaves nothing to vary
        self.assertAlmostEqual(first["difference"], (0.81 + 0.01) / 2 - 0.25)
        self.assertAlmostEqual(first["low"], first["high"])
        apart = rows([f"Q{i}" for i in range(10)])
        first, second, *_ = differences(apart, OUTCOMES[:1])
        self.assertLess(first["low"], first["high"])
        self.assertEqual((second["low"], second["high"]), (0, 0))  # equal predictions never differ
        self.assertEqual(first, next(iter(differences(apart, OUTCOMES[:1]))))

    def test_own_past_is_weighed_against_the_property_rate(self):
        self.assertAlmostEqual(with_own([1, 0, 1, 0, 0], 0.2), (2 + 5 * 0.2) / 10)
        self.assertAlmostEqual(with_own([0] * 5, 0.2), 0.1)
        self.assertAlmostEqual(with_own([], 0.2), 0.2)

    def test_unknown_years_and_coarse_starts_are_left_out(self):
        seen = {("P169", "Q1"): history((ALICE, "2003", "2012-12-31"))}
        training = [{"property": "P169", "entity": "Q1", "year": year, "changed": changed}
                    for year, changed in (("2005", "0"), ("2006", "1"), ("2007", ""), ("2008", None), ("2009", 0))]
        own, groups = past(training, seen)
        self.assertEqual(own, {("P169", "Q1"): [0, 1, 0]})
        self.assertEqual(groups, {("P169", False): [0, 1], ("P169", True): [0]})  # 1, 2 and 5 years in office
        decade = {**row(ALICE, "2000", "2014"), "start_prec": 8}
        records = histories([decade], date(2026, 12, 14))[0]["Q1"]
        self.assertEqual(holder(records, CUTOFF)[0], ALICE)
        self.assertIsNone(start_year(records, CUTOFF))

    def entity_predictions(self, groups, *rows):
        """Chances of a change in each of the five years, per condition, with a property rate of 0.2."""
        entities = {p: {} for p in STUDIED} | {"P169": {"Q1": history(*rows)}}
        seen = cutoff_view(entities)
        own, _ = past(list(make_training("P169", entities["P169"])), seen)
        found = predict_entity(make_cases("P169", entities["P169"]), {"P169": 0.2}, own, groups, seen)
        return {x["condition"]: ([float(m) for m in x["m"].split()], x["B"]) for x in found if x["t"] == 5}

    def test_forecast_moves_to_the_second_tenure_group(self):
        groups = {("P169", False): [1, 0, 0, 0], ("P169", True): [1, 0]}  # 0.25, then 0.5 from three years on
        # Alice started in 2011, after one known year without and one with a change. 2012 had none.
        found = self.entity_predictions(groups, (BOB, "2009", "2011-06-30"), (ALICE, "2011-07-01", "2016"))
        for condition, m in (("historical", [0.2] * 5), ("entity_history", [(1 + 5 * 0.2) / 8] * 5),
                             ("tenure", [0.25, 0.25, 0.5, 0.5, 0.5]),
                             ("both", [(1 + 5 * q) / 8 for q in (0.25, 0.25, 0.5, 0.5, 0.5)])):
            with self.subTest(condition):
                expected = 1
                for a, b in zip(found[condition][0], m, strict=True):
                    self.assertAlmostEqual(a, b)
                    expected *= 1 - b
                self.assertAlmostEqual(found[condition][1], expected)
        empty = self.entity_predictions({}, (ALICE, "2011-07-01", "2016"))
        self.assertEqual(empty["tenure"], empty["historical"])

    def test_later_events_do_not_change_entity_predictions(self):
        groups = {("P169", False): [1, 0, 0, 0], ("P169", True): [1, 0]}
        made = [self.entity_predictions(groups, (BOB, "2009", "2011-06-30"), *future) for future in (
            [(ALICE, "2011-07-01", "2013")],
            [(ALICE, "2011-07-01", "2019"), (BOB, "2019", "2024")],
            [(ALICE, "2011-07-01", "2014"), (BOB, "2014", "2015"), (ALICE, "2015", "2016")])]
        self.assertEqual(made[0], made[1])
        self.assertEqual(made[0], made[2])

    def test_only_ended_terms_without_a_label_are_assumed_changes(self):
        for name, rows, known, expected in (
            ("ended", [(ALICE, "2010", "2015")], "", "0"),
            ("ended, known to return", [(ALICE, "2010", "2014"), (ALICE, "2016", "2020")], "", ""),
            ("ended in the target year", [(ALICE, "2010", "2017")], "", "0"),
            ("end may be later", [(ALICE, "2010", "2014"), (ALICE, "2014", None)], "", ""),
            ("already known", [(ALICE, "2010", "2020")], "1", "1"),
        ):
            with self.subTest(name):
                case = {"case": "1", "property": "P169", "entity": "Q1", "value": ALICE, "target": "2017-12-31"}
                label = {"case": "1", "persistence": known, "validity": ""}
                found = list(ended_as_changed([case], [label], {"P169": {"Q1": history(*rows)}}))
                self.assertEqual(found, [{**label, "persistence": expected}])


if __name__ == "__main__":
    unittest.main()
