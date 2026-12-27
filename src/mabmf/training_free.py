"""Training-free replacement score, in years. No graph, labels or fitted files.

The default constants are assumptions, not estimates from data. Only use this
for single-valued changes with a credible incumbent, not memory corrections.
"""
import numpy as np


def assess(annual, changes, exposure, gap, previous=False, independent=False,
           agrees=False, *, error=.10):
    """Accept scalar or array arguments. Exposure ends at last confirmation.

    previous means this candidate was formerly stored. Independent means
    one additional, contemporaneous report is known to be independent.
    """
    m, n, t, d, old, extra, same = np.broadcast_arrays(
        annual, changes, exposure, gap, previous, independent, agrees)
    if (not 0 < error < 1 or not all(np.isfinite(a).all() for a in (m, n, t, d))
            or np.any((m < 0) | (m >= 1) | (n < 0) | (t < 0) | (d < 0))):
        raise ValueError("Expected annual in [0,1), error in (0,1), nonnegative counts and times")

    # Gamma(shape=1, rate=(1-M)/M) gives exactly M after one year.
    # This rearrangement avoids division by M at the immutable boundary.
    change = -np.expm1(-(1 + n) * np.log1p(d * m / (1 - m + t * m)))

    # Given earlier turnover, suppose 1/10 of genuine transitions are
    # returns, and half of errors mention a previously held value.
    possible = (n > 0) | old.astype(bool)
    genuine_share = np.where(possible, np.where(old, .10, .90), 1.)
    error_share = np.where(possible, .50, 1.)
    support = change * (1 - error) * genuine_share
    opposition = error * error_share

    # An independent reporter is assumed to match a wrong candidate with
    # probability error/10 for novel values, error for superseded values.
    collision = np.where(old, error, error / 10)
    evidence = np.where(extra, np.where(same, (1-error)/collision,
                                        error/(1-collision)), 1.)
    score = support * evidence / (support * evidence + opposition)
    return dict(change=change, support=support, opposition=opposition,
                evidence=evidence, score=score)
