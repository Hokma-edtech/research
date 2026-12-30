"""Additional finite-menu validation. Run after freezing all candidate policies."""
import hashlib

import numpy as np
from scipy.stats import beta

from circuits import Law, sample, fit_premises
from planning import Belief, VALID, CHILD, MATCH, SPENT, terminal_weights
from frontier import maximize
from study_dag import write_json

TARGETS = (.005, .01, .02, .03, .04, .05, .06, .07, .08, .09, .095, .10)
LAWS = {'ordinary': (Law(), 852401), 'shift': (Law(1.3, -.5, .15, .08), 852402),
        'omitted': (Law(omitted=.30), 852403)}
N, ALPHA, LIMIT = 65536, .05, .10
TAIL = ALPHA / (len(TARGETS) * len(LAWS))


def setup():
    seen = set()
    fitted = fit_premises(sample([38001], 128, seen))
    sample([38002], 64, seen)
    data = sample(range(38100, 38108), 16, seen)
    return data, Belief(fitted.joint(data))


def compile_plan(plan, model):
    """Compile a budget-four policy to a replay table. Column order follows BITS."""
    route = terminal_weights(plan[3])
    np.testing.assert_allclose(route @ MATCH, 1.)
    assert np.max((route > 0) * SPENT) <= 4
    decision = np.where(plan[4], (model.p >= .5).astype(int), -1)
    result = ((route * decision) @ MATCH).astype(np.int8)
    result.setflags(write=False)
    return result


def freeze(model, target):
    """Use only the previously fitted posterior. No validation labels here."""
    nodes = []
    for i in np.flatnonzero(VALID.any(axis=1))[::-1]:
        actions = np.flatnonzero(VALID[i])
        nodes.append((i, actions, CHILD[i, actions]))

    def solve(lam):
        return maximize(model, nodes, target, lam)

    low, high = 0., 1.
    lo = hi = solve(low)
    w = 0.
    if lo[1] > 0:
        hi = solve(high)
        while hi[1] > 0:
            high *= 2.
            if high > 1e9:
                raise ArithmeticError('No feasible policy found')
            hi = solve(high)
        for _ in range(36):
            mid = (low + high) / 2
            test = solve(mid)
            if test[1] > 0:
                lo, low = test, mid
            else:
                hi, high = test, mid
        w = -hi[1] / (lo[1] - hi[1])
    return float(w), compile_plan(lo, model), compile_plan(hi, model)


def episodes(name, n=N, data=None):
    """Return circuit index, potential-sensor pattern index, true bit and policy coin."""
    data = setup()[0] if data is None else data
    law, seed = LAWS[name]
    rng = np.random.default_rng(seed)
    i = rng.integers(len(data.tables), size=n)
    cdf = law.joint(data).reshape(len(data.tables), -1).cumsum(axis=1)
    cdf[:, -1] = 1.
    draw = (rng.random((n, 1)) >= cdf[i]).sum(axis=1)
    return i, draw // 2, draw % 2, rng.random(n)


def upper(errors, accepted, tail=TAIL):
    if accepted == 0 or errors == accepted:
        return 1.
    return float(beta.isf(tail, errors+1, accepted-errors))


def score(plan, rows):
    w, lo, hi = plan
    i, sensor, y, coin = rows
    pred = np.where(coin < w, lo[i, sensor], hi[i, sensor])
    answered = pred >= 0
    a = int(answered.sum())
    e = int(((pred != y) & answered).sum())
    return dict(accepted=a, errors=e, coverage=a/len(i), risk=e/a if a else None,
                risk_upper=upper(e, a))


def exact(plan, joint):
    w, lo, hi = plan
    cov = err = 0.
    for ratio, pred in [(w, lo), (1-w, hi)]:
        mass = ratio*joint/len(joint)
        answered = pred[:, :, None] >= 0
        cov += (answered * mass).sum()
        err += (answered * (pred[:, :, None] != np.arange(2)) * mass).sum()
    return dict(coverage=float(cov), risk=float(err/cov) if cov else None)


def choose(scores):
    eligible = [i for i, r in enumerate(scores) if r['accepted'] and r['risk_upper'] <= LIMIT]
    return max(eligible, key=lambda i: scores[i]['accepted'], default=None)


def digest(rows):
    return hashlib.sha256(np.column_stack(rows).astype('<f8').tobytes()).hexdigest()


def run():
    data, fitted = setup()
    menu = tuple(freeze(fitted, target) for target in TARGETS)
    result = dict(n_per_law=N, alpha=ALPHA, one_sided_tail=TAIL, limit=LIMIT,
                  targets=TARGETS, weight_left=[p[0] for p in menu], laws={})
    for name, (law, seed) in LAWS.items():
        rows = episodes(name, data=data)
        scores = [score(p, rows) for p in menu]
        j = choose(scores)
        # True risks are evaluated after selection. They do not enter the choice.
        truth = law.joint(data)
        for r, p, target in zip(scores, menu, TARGETS):
            r.update(target=target, exact=exact(p, truth))
        winner = (scores[j] if j is not None else
                  dict(target=None, accepted=0, errors=0, coverage=0., risk=None,
                       risk_upper=None, exact=dict(coverage=0., risk=None)))
        result['laws'][name] = dict(seed=seed, sha256=digest(rows), candidates=scores,
                                    chosen_index=j, chosen=winner)
        print(name, winner)
    write_json('validation.json', result)


if __name__ == '__main__':
    run()
