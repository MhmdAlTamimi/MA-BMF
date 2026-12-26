"""Exploratory transfer diagnostics. Run after phase3.py.
The cross-fitted rates use other subjects' complete recorded histories.
They are a retrospective sensitivity check, not deployable estimates.
"""
import json

import numpy as np

from phase3 import OUT, predict, replay, save, paired
from phase3_data import wikidata


def crossfit(panel):
    ids, index = np.unique(panel.entity, return_inverse=True)
    folds = np.random.default_rng(872).permutation(len(ids))[index] % 5
    changed = ((panel.truth[1:] != panel.truth[:-1]) & panel.observed[1:]).sum(axis=0)
    watched = panel.observed.sum(axis=0)
    estimated = np.zeros(len(index))
    rates = []
    for group in np.unique(panel.group):
        select = panel.group == group
        for fold in range(5):
            other = select & (folds != fold)
            # Jeffreys smoothing for small strata.
            estimated[select & (folds == fold)] = (changed[other].sum()+.5)/(watched[other].sum()+1)
        rates.append(dict(relation=group, slots=select.sum(), exposure=watched[select].sum(),
                          transitions=changed[select].sum(), initial=panel.rate[select][0],
                          observed=changed[select].sum()/watched[select].sum()))
    return estimated, rates, folds


def past_only(panel, folds):
    """For each calendar year, use other folds' changes ending strictly earlier.
    Give the original relation estimate 100 subject-years of initial weight.
    """
    year, slot = np.nonzero(panel.observed)
    dates = panel.first_year[slot] + year
    changes = panel.truth[year, slot] != panel.truth[year-1, slot]
    prior = np.zeros(panel.truth.shape)
    for relation in np.unique(panel.group):
        same = panel.group[slot] == relation
        for f in range(5):
            other = same & (folds[slot] != f)
            here = same & (folds[slot] == f)
            n = np.bincount(dates[other], minlength=2026).cumsum()
            k = np.bincount(dates[other & changes], minlength=2026).cumsum()
            before = dates[here] - 1
            prior[year[here], slot[here]] = (
                k[before] + 100 * panel.rate[slot[here]]) / (n[before] + 100)
    return prior


def main():
    p = wikidata()
    estimates, rates, folds = crossfit(p)
    save("rates", rates)
    i, x, target, year = replay(p)
    models = json.loads((OUT / "models.json").read_text("utf8"))
    # Raw panel contains continuous annual snapshots with an audit each year.
    # Remove the current one-year gap when measuring *earlier* stability.
    stable = np.rint(np.exp(x[:,0])) - 1
    modified = x.copy()
    modified[:,1] = np.log(.001 + estimates[i])
    alternative = predict(models["full"], modified)
    scores = {name: predict(models[name], x) for name in ("time_H", "full")}
    scores["empirical"] = alternative
    prior = past_only(p, folds)[year, i]
    modified[:,1] = np.log(.001 + prior)
    scores["past_only"] = predict(models["full"], modified)
    rows, audit = [], []
    for group, mask in [("all", year > 0), ("stable5", stable >= 5), ("stable10", stable >= 10),
                        *[(g, p.group[i] == g) for g in np.unique(p.group)]]:
        entity = p.entity[i[mask]]
        y = target[mask]
        # One randomly selected conflict per subject for a paired planning pilot.
        # Independence remains an assumption if subjects share events or sources.
        order = np.random.default_rng(228).permutation(len(entity))
        _, picked = np.unique(entity[order], return_index=True)
        use = order[picked]
        diff = ((scores["past_only"][mask][use] >= .5) !=
                (scores["time_H"][mask][use] >= .5))
        audit.append(dict(group=group, entities=len(use), positive_subjects=len(np.unique(entity[y])),
                          negative_subjects=len(np.unique(entity[~y])),
                          disagreement=diff.mean(), pilot_disagreements=diff.sum(),
                          planned_n_2pp=(int(np.ceil(2.8**2 * diff.mean() / .02**2))
                                         if diff.sum() >= 30 and diff.mean() >= .02 else None)))
        for name, prob in scores.items():
            accept = prob[mask] >= .5
            ok = accept == y
            ref = (scores["time_H"][mask] >= .5) == y
            delta, low, high = next(paired(entity, [ok.astype(int)-ref], np.ones(len(y))))
            rows.append(dict(group=group, model=name, n=len(y), subjects=len(np.unique(entity)),
                             true_subjects=len(np.unique(entity[y])), true_count=y.sum(),
                             false_count=(~y).sum(), accuracy=ok.mean(),
                             recall=accept[y].mean() if y.any() else None,
                             fpr=accept[~y].mean() if (~y).any() else None,
                             delta_vs_history=delta, low=low, high=high))
    save("transfer", rows)
    save("audit", audit)


if __name__ == "__main__":
    main()
