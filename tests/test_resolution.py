import unittest

from src.resolution.evidence import WARM_UP, ours, ours_with_trust
from src.datasets.stock_flight.scenarios import datasets
from src.resolution.revision import conditions, daily, evidence, hard, resolve, soft, speeds, weigh
from experiments.resolution.evaluation import check, differences, real_changes, recoveries, score
from experiments.resolution.trust import BOTH, TRUST, trust_conditions
from src.resolution.trust import weigh_with_trust

ITEM = ("acme", "CEO")


def reports(value, sites):
    """One day on which each of these sites reports the same value."""
    return {ITEM: {site: value for site in sites}}


def versions(days, decide, m):
    return resolve(weigh(days), decide, lambda item: m)[ITEM]


class Scenarios(unittest.TestCase):
    def test_unsupported_incumbent_must_reach_the_top(self):
        self.assertEqual(soft({"Bob": 1}, "Alice", 1), "Alice")
        self.assertEqual(soft({"Bob": 0.8}, "Alice", 0.9), "Alice")
        self.assertEqual(soft({"Bob": 1}, "Alice", 0.9), "Bob")
        self.assertIsNone(soft({"Bob": 1, "Charlie": 1}, "Alice", 0.9))
        self.assertEqual(soft({"Bob": 1}, None, 1), "Bob")

    def test_gaps_and_ties_break_training_transitions(self):
        for gap in ({}, {ITEM: {"a": "Alice", "b": "Bob"}}):
            days = [reports("Alice", "a"), gap, reports("Bob", "a")]
            self.assertEqual(speeds(days), ({}, {}))
            self.assertEqual(speeds(days + [reports("Charlie", "a")]), ({"CEO": 1}, {ITEM: 1}))

    def test_rate_uses_only_the_first_ten_snapshots(self):
        days = [reports("Alice", "a")] * WARM_UP + [reports("Bob", "a")]
        self.assertEqual(speeds(days), ({"CEO": 0}, {ITEM: 0}))

    def test_strong_evidence_overcomes_high_persistence(self):
        self.assertEqual(soft({"Alice": 3.0, "Bob": 5.0, "Charlie": 1.0}, "Alice", 0.85), "Bob")
        days = [reports("Alice", "abc")] * 10 + [reports("Bob", "defgh")]
        self.assertEqual(versions(days, soft, 0.01), [(0, "Alice"), (10, "Bob")])

    def test_weak_evidence_does_not_replace_a_stable_value(self):
        self.assertEqual(soft({"Alice": 3.0, "Bob": 3.5, "Charlie": 1.0}, "Alice", 0.85), "Alice")
        # Three newer reports beat three older ones on evidence alone, by a small fraction of a vote.
        days = [reports("Alice", "abc")] * 10 + [reports("Bob", "def")]
        self.assertEqual(versions(days, evidence, 0.01), [(0, "Alice"), (10, "Bob")])
        self.assertEqual(versions(days, soft, 0.01), [(0, "Alice")])

    def test_low_persistence_allows_a_supported_replacement(self):
        self.assertEqual(soft({"Alice": 3.0, "Bob": 3.5}, "Alice", 0.1), "Bob")
        self.assertEqual(hard({"Alice": 3.0, "Bob": 3.5}, "Alice", 0.1), "Bob")
        self.assertEqual(hard({"Alice": 3.0, "Bob": 3.5}, "Alice", 0.85), "Alice")

    def test_missing_item_history_uses_the_property(self):
        other = {("other", "CEO"): {"a": "Zoe"}}  # never changes, so the property's chance is 0
        days = [other] * 10 + [reports("Alice", "ab"), reports("Bob", "cd")]
        result = {name: accepted[ITEM] for name, accepted in conditions(days).items()}
        self.assertEqual(result, {
            "Evidence only": [(10, "Alice"), (11, "Bob")],
            "Hard individual": [(10, "Alice")],
            "Soft property": [(10, "Alice")],
            "Soft individual": [(10, "Alice")],
        })

    def test_the_item_history_can_decide_differently_from_the_property(self):
        # The other item changes every snapshot, so the property's chance is 50% but this item's is only 18%.
        days = [{**reports("Alice", "ab"), ("other", "CEO"): {"a": day}} for day in range(10)] + [reports("Bob", "cd")]
        result = conditions(days)
        self.assertEqual(result["Soft property"][ITEM], [(0, "Alice"), (10, "Bob")])
        self.assertEqual(result["Soft individual"][ITEM], [(0, "Alice")])

    def test_missing_mutability_leaves_the_evidence_decision(self):
        days = [{}] * 10 + [reports("Alice", "ab"), reports("Bob", "cd")]
        for name, accepted in conditions(days).items():
            with self.subTest(name):
                self.assertEqual(accepted[ITEM], [(10, "Alice"), (11, "Bob")])

    def test_the_warm_up_uses_evidence_only(self):
        days = [reports("Alice", "abc"), reports("Bob", "def")]
        for decide in (hard, soft):
            with self.subTest(decide.__name__):
                self.assertEqual(versions(days, decide, 0.01), [(0, "Alice"), (1, "Bob")])

    def test_a_rejected_value_can_be_accepted_later(self):
        # The chance of a change is 10%, 19%, then 27% after three snapshots.
        days = [reports("Zoe", "a")] * 9 + [reports("Alice", "a")] + [reports("Bob", "a")] * 3
        self.assertEqual(versions(days, hard, 0.1), [(0, "Zoe"), (9, "Alice"), (12, "Bob")])
        # Bob ties with Alice at first, then one more site reports Bob.
        days = [reports("Alice", "abc")] * 10 + [reports("Bob", "def"), reports("Bob", "defg")]
        self.assertEqual(versions(days, soft, 0.01), [(0, "Alice"), (11, "Bob")])

    def test_a_returning_value_keeps_all_three_versions(self):
        days = [reports("Alice", "a")] * 10 + [reports("Bob", "a"), reports("Alice", "a")]
        for decide in (evidence, hard, soft):
            with self.subTest(decide.__name__):
                self.assertEqual(versions(days, decide, 0.5), [(0, "Alice"), (10, "Bob"), (11, "Alice")])

    def test_the_bonus_does_not_change_the_tie_rule(self):
        # Two new values tie and no site supports the stored one, so nothing is stored.
        days = [reports("Alice", "ab")] * 10 + [{ITEM: {"a": "Bob", "b": "Charlie"}}]
        for decide in (evidence, soft):
            with self.subTest(decide.__name__):
                self.assertEqual(versions(days, decide, 0.01), [(0, "Alice"), (10, None)])


class Trust(unittest.TestCase):
    # Seven sites agree on another CEO for ten days, and the first three also report Alice.
    # Trust is then 21/22 for a, b and c, and 11/12 for d, e, f and g.
    warm_up = [{**reports("Alice", "abc"), ("other", "CEO"): dict.fromkeys("abcdefg", "Zoe")}] * 10

    def test_the_bonus_can_flip_a_close_decision(self):
        result = trust_conditions(self.warm_up + [reports("Bob", "defg")])
        self.assertEqual(result[TRUST][ITEM], [(0, "Alice"), (10, "Bob")])
        self.assertEqual(result[BOTH][ITEM], [(0, "Alice")])

    def test_strong_evidence_overcomes_the_bonus(self):
        days = [{**day, ("third", "CEO"): {"h": "Yan", "i": "Yan"}} for day in self.warm_up]
        result = trust_conditions(days + [reports("Bob", "defghi")])
        self.assertEqual(result[BOTH][ITEM], [(0, "Alice"), (10, "Bob")])

    def test_trust_is_learned_from_the_answers_without_the_bonus(self):
        # The bonus keeps Alice on day 10, but d, e, f and g still agree with Bob, the answer without it.
        weights = list(weigh_with_trust(self.warm_up + [reports("Bob", "defg")] * 2))
        self.assertAlmostEqual(weights[10][ITEM]["Bob"], 4 * 11 / 12)
        self.assertAlmostEqual(weights[11][ITEM]["Bob"], 4 * 12 / 13)


class Scoring(unittest.TestCase):
    def test_counts(self):
        item = ("acme", "EPS")
        # Snapshot index 9 is in the warm-up and index 13 has no true value.
        truths = [{}] * 9 + [{item: x} for x in (1, 2, 2, 2)] + [{}, {item: 2}]
        answers = {"Evidence only": [1, 1, 2, 2, 2, 2], "Soft individual": [1, 2, 1, None, 2, 2]}
        rights = {name: check([{}] * 9 + [{item: x} for x in stored], truths) for name, stored in answers.items()}
        self.assertEqual(list(rights["Soft individual"].values()), [True, False, False, True])
        self.assertEqual(real_changes(truths), [(10, item)])
        # The wrong answer at index 12 is not counted, because the next snapshot has no true value.
        self.assertEqual(recoveries(rights["Soft individual"]), [False])
        evidence_only, individual = score(rights, real_changes(truths))
        self.assertEqual([evidence_only[x] for x in ("right", "changes_right", "recovered")], [3, 0, 1])
        self.assertEqual((individual["right"], individual["prevented"], individual["lost"]), (2, 1, 2))
        evidence_only, _ = score(rights, [], baseline="Soft individual")
        self.assertEqual((evidence_only["prevented"], evidence_only["lost"]), (2, 1))

    def test_properties_count_equally_and_equal_methods_do_not_differ(self):
        right = {(10, ("acme", "EPS")): True, (11, ("acme", "EPS")): True, (10, ("acme", "Yield")): False}
        names = ("Evidence only", "Hard individual", "Soft property", "Soft individual")
        self.assertEqual(next(score({name: right for name in names}, []))["accuracy"], 50)
        rows = list(differences({**{name: right for name in names}, "Soft individual": {key: True for key in right}}))
        self.assertEqual([(x["difference"], x["low"], x["high"]) for x in rows], [(50, 50, 50)] * 3 + [(0, 0, 0)])


class RealData(unittest.TestCase):
    """Needs the cleaned Flight and Stock data, and the raw Stock data."""

    @classmethod
    def setUpClass(cls):
        cls.days = {name: days for name, days, _ in datasets()}

    def test_evidence_only_equals_the_original_method(self):
        for name, days in self.days.items():
            with self.subTest(name):
                self.assertEqual(daily(resolve(weigh(days), evidence, lambda item: None), len(days)), list(ours(days)))

    def test_trust_without_the_bonus_equals_the_original_method(self):
        for name, days in self.days.items():
            weights = list(weigh_with_trust(days))
            for decide in (evidence, soft):  # without a rate there is no bonus
                with self.subTest(name, decide=decide.__name__):
                    answers = daily(resolve(weights, decide, lambda item: None), len(days))
                    self.assertEqual(answers, list(ours_with_trust(days)))

    def test_later_reports_do_not_change_earlier_decisions(self):
        stop = WARM_UP + 5
        for run in (conditions, trust_conditions):
            for name, days in self.days.items():
                early = run(days[:stop])
                for condition, accepted in run(days).items():
                    with self.subTest(name, condition=condition):
                        self.assertEqual(daily(accepted, len(days))[:stop], daily(early[condition], stop))


if __name__ == "__main__":
    unittest.main()
