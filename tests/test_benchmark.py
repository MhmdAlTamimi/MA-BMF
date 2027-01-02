import unittest
from collections import Counter

from src.datasets.stock_flight.data import flight_fields, flight_value, join, number, read_value, same
from src.baselines.published import choose, crh, truthfinder
from src.baselines.simple import latest, majority
from src.baselines.waiting import learn_speeds, with_mutability
from src.resolution.evidence import ours, ours_with_trust
from experiments.resolution.benchmark import score

ITEM = ("aapl", "EPS")


class Checks(unittest.TestCase):
    def test_local_flight_times(self):
        for text, expected in {
            "12/1/2011 2:07PM EST": 847, "2:07 PMDec 01": 847,
            "2:07pDec 1": 847, "Thu., Dec.01, 2011 2:07 p.m.": 847,
            "12/1/11 2:07 PM (-05:00)": 847, "12:00 AM": 0, "12:00 PM": 720,
            "Dec 07 - 12:00noon": 720, "23:59": 1439, "24:01": None,
            "January 1, 2012": None, "Cancelled": None, "(-05:00)": None,
        }.items():
            with self.subTest(text=text):
                self.assertEqual(flight_value(text, "Actual arrival"), expected)

    def test_flight_tolerance(self):
        self.assertTrue(same(1435, 5, "Actual arrival"))
        self.assertFalse(same(1435, 6, "Actual arrival"))
        self.assertEqual(join(610, [600], "Scheduled departure"), 600)
        self.assertFalse(same("01", "1", "Departure gate"))

    def test_flight_gates(self):
        for text, expected in {
            " Gate F78 ": "F78", "C-44": "C44", "Terminal D - D60": "D60",
            "Term 2 - 01": "01", "B2-56": "B2-56", "Terminal 2": None,
            "TBA": None, "HOLD": None, "H9/T2": None, "--": None, "": None,
        }.items():
            self.assertEqual(flight_value(text, "Arrival gate"), expected)

    def test_conflicts_are_per_field_and_source(self):
        rows = [("a", "F", "10:00", t, gate, "", "", "") for t, gate in
                [("10:00", ""), ("09:50", "A1"), ("10:10", "A1")]]
        rows.append(("b", "F", "", "10:05", "", "", "", ""))
        values = dict(flight_fields(rows, Counter()))
        self.assertEqual(values, {("F", "Scheduled departure", "a"): 600,
                                  ("F", "Departure gate", "a"): "A1",
                                  ("F", "Actual departure", "b"): 605})
        truth = dict(flight_fields([row[1:] for row in rows[:3]], Counter()))
        self.assertEqual(truth, {("F", "Scheduled departure"): 600, ("F", "Departure gate"): "A1"})

    def test_number(self):
        for text, expected in {
            "$9.04 b": 9.04e9,
            "1.2bn": 1.2e9,
            "19.995mil": 19995000,
            "9.24754561e8": 924754561,
            "vol.  673,614": 673614,
            "$74.24 -0.02 | -0.04%": 74.24,
            "31.23data as of 4:00pm et": 31.23,
            "(-0.04%)": -0.04,
            "$ -0.27": -0.27,
            ".25 %": 0.25,
            "06/01 3:58 pm": None,
            "aapl has not issued dividends in more than 1 year.": None,
            "nm": None,
            "": None,
        }.items():
            with self.subTest(text=text):
                if expected is None:
                    self.assertIsNone(number(text))
                else:
                    self.assertAlmostEqual(number(text), expected, places=2)

    def test_sign_is_dropped_only_for_change(self):
        self.assertEqual(read_value("-0.62", "Change $"), 0.62)
        self.assertEqual(read_value("-0.62", "EPS"), -0.62)

    def test_same(self):
        self.assertTrue(same(10.00, 10.01, "Open price"))
        self.assertFalse(same(10.00, 10.02, "Open price"))
        self.assertTrue(same(100, 101, "Volume"))
        self.assertFalse(same(100, 102, "Volume"))

    def test_join_uses_the_first_label(self):
        labels = []
        self.assertEqual([join(v, labels, "Open price") for v in (10.00, 10.01, 10.02)], [10.00, 10.00, 10.02])

    def test_majority_keeps_the_old_value_on_a_tie(self):
        days = [{ITEM: {"a": 10, "b": 10, "c": 12}}, {ITEM: {"a": 10, "b": 12}}, {ITEM: {"a": 12, "b": 12, "c": 10}}]
        self.assertEqual([stored[ITEM] for stored in majority(days)], [10, 10, 12])

    def test_latest_keeps_the_value_when_nothing_is_reported(self):
        self.assertEqual([stored[ITEM] for stored in latest([{ITEM: {"a": 10}}, {}])], [10, 10])

    def test_ours_counts_silent_sites(self):
        days = [{ITEM: {"a": 10, "b": 10, "c": 10}}, {ITEM: {"a": 12}}, {ITEM: {"b": 12}}]
        self.assertEqual([stored[ITEM] for stored in ours(days)], [10, 10, 12])

    def test_ours_stores_nothing_when_an_unsupported_value_meets_a_tie(self):
        days = [{ITEM: {"a": 10, "b": 10}}, {ITEM: {"a": 11, "b": 12}}]
        self.assertEqual([stored[ITEM] for stored in ours(days)], [10, None])

    def test_trust_uses_only_previous_days_and_the_same_property(self):
        training = {("s", "EPS"): {"a": 1, "b": 2, "c": 1}}
        split = {"a": 10, "b": 12}
        price = ("aapl", "Open price")
        day = {**training, ITEM: split, price: split}
        first, second = ours_with_trust([day, day])
        self.assertEqual(first, next(ours([day])))
        self.assertIsNone(first[ITEM])
        self.assertEqual(second[ITEM], 10)
        self.assertIsNone(second[price])

    def test_trust_keeps_silent_votes_and_replaces_old_reports(self):
        days = [{ITEM: {"a": 10, "b": 10, "c": 10}}, {ITEM: {"a": 12}}, {ITEM: {"b": 12}}]
        self.assertEqual([s[ITEM] for s in ours_with_trust(days)], [10, 10, 12])

    def test_mutability_refuses_a_change_that_comes_too_soon(self):
        # One change in nine comparisons: 1/9 a day, so a change must wait 3 days.
        values = [10] * 9 + [11] + [12] * 4
        answers = list(with_mutability(majority)([{ITEM: {"a": value}} for value in values]))
        self.assertEqual([stored[ITEM] for stored in answers], [10] * 9 + [11, 11, 11, 12, 12])

    def test_first_answer_is_not_a_change(self):
        days = [{ITEM: {"a": 1, "b": 2}}, {ITEM: {"a": 1}}, {ITEM: {"a": 2}}]
        self.assertEqual(learn_speeds(days), {"EPS": 1})

    def test_no_comparisons_leaves_mutability_off(self):
        days = [{}] * 10 + [{ITEM: {"a": 1}}, {ITEM: {"a": 2}}]
        self.assertEqual(list(with_mutability(latest)(days))[-1], {ITEM: 2})

    def test_source_methods_handle_unanimity_and_empty_days(self):
        days = [{}, {ITEM: {"a": 10, "b": 10}}, {}, {ITEM: {"a": 11}}]
        for method in (truthfinder, crh):
            with self.subTest(method=method.__name__):
                self.assertEqual(list(method(days)), [{}, {ITEM: 10}, {ITEM: 10}, {ITEM: 11}])

    def test_truthfinder_with_strong_agreement(self):
        votes = {i: 10 for i in range(54)}
        votes[54] = 12
        self.assertEqual(next(truthfinder([{ITEM: votes}])), {ITEM: 10})

    def test_source_methods_believe_the_reliable_sites(self):
        # a and b agree with the majority everywhere else. c, d and e are often wrong, but agree on ITEM.
        day = {("s", i): {"a": 1, "b": 1, "f": 1, "g": 1, "c": 2 + i, "d": 20 + i, "e": 40 + i} for i in range(20)}
        day[ITEM] = {"a": 10, "b": 10, "c": 12, "d": 12, "e": 12}
        for method in (truthfinder, crh):
            with self.subTest(method=method.__name__):
                self.assertEqual(list(method([day]))[0][ITEM], 10)
        self.assertEqual(list(majority([day]))[0][ITEM], 12)

    def test_weighted_median(self):
        item = ("aapl", "Volume")
        day = {item: {"a": 1, "b": 2, "c": 100}}
        self.assertEqual(choose(day, {"a": 1, "b": 1, "c": 1})[item], 2)
        self.assertEqual(choose(day, {"a": 1, "b": 1, "c": 5})[item], 100)

    def test_score(self):
        days = [{ITEM: {"a": 10}}, {ITEM: {"a": 12, "b": 10}}, {ITEM: {"a": 12, "b": 10}}]
        truths = [{ITEM: 10}, {ITEM: 12}, {ITEM: 12}]
        right, changes, false_claims = score([{ITEM: 10}, {ITEM: 10}, {ITEM: 12}], days, truths, first=1)
        self.assertEqual(right["EPS"]["aapl"], [False, True])
        self.assertEqual(changes, [False])
        self.assertEqual(false_claims, [True, False])


if __name__ == "__main__":
    unittest.main()
