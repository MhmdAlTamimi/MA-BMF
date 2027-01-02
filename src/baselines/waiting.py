"""Legacy exponential waiting rule for the eight-method comparison."""
from collections import Counter
from math import exp

from src.baselines.simple import majority
from src.resolution.evidence import MIN_CHANCE, WARM_UP


def with_mutability(method):
    """From day 11, refuse a change that comes too soon for this kind of property."""
    def careful(days):
        speed = learn_speeds(days[:WARM_UP])
        stored, since = {}, {}
        for today, proposed in enumerate(method(days)):
            for item, value in proposed.items():
                if item not in stored:
                    stored[item], since[item] = value, today
                elif value != stored[item]:
                    rate = speed.get(item[1])
                    if today >= WARM_UP and stored[item] is not None and rate is not None:
                        if 1 - exp(-rate * (today - since[item])) < MIN_CHANCE:
                            continue
                    stored[item], since[item] = value, today
            yield dict(stored)
    return careful


def learn_speeds(days):
    """Changes per day of each property's majority value."""
    compared, changed = Counter(), Counter()
    answers = list(majority(days))
    for before, after in zip(answers, answers[1:]):
        for item in before:
            if before[item] is None or after[item] is None:
                continue
            compared[item[1]] += 1
            changed[item[1]] += before[item] != after[item]
    return {p: changed[p] / compared[p] for p in compared}
