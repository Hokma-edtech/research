"""Exploratory average-risk frontier, separate from the frozen comparisons."""
from time import perf_counter

import numpy as np

from circuits import Law, COST, sample, fit_premises
from planning import Belief, SPENT, VALID, CHILD, STOP, terminal_weights
from study_dag import write_json


def maximize(belief, nodes, delta, lam):
    """Return one maximizer of C - lambda * (R - delta C).

    Free information within the hard budget cannot lower the expected maximum
    of terminal payoffs. Continue on ties.
    """
    answer = (1 + lam * (delta + belief.conf - 1)) > 0
    cov = belief.mass * answer
    err = cov * (1 - belief.conf)
    policy = np.full(belief.shape, STOP, dtype=int)
    groups = np.arange(belief.shape[0])
    for i, actions, branches in nodes:
        c = cov[:, branches].sum(axis=2)
        r = err[:, branches].sum(axis=2)
        j = (c + lam * (delta*c - r)).argmax(axis=1)
        cov[:, i] = c[groups, j]
        err[:, i] = r[groups, j]
        policy[:, i] = actions[j]
    coverage = cov[:, 0].mean()
    slack = err[:, 0].mean() - delta*coverage
    return coverage, slack, coverage - lam*slack, policy, answer


def evaluate(plan, belief, truth, budget):
    weights = terminal_weights(plan[3]) * truth.mass
    wrong = np.where(belief.p >= .5, 1-truth.p, truth.p)
    assert np.max((weights > 0.) * SPENT) <= budget
    accepted = weights * plan[4]
    return np.array([accepted.sum(axis=1).mean(), (accepted * wrong).sum(axis=1).mean(),
                     (weights @ SPENT).mean()])


def frontier(belief, truth, budget=4, delta=.1):
    allowed = VALID & (SPENT[:, None] + COST <= budget)
    nodes = []
    for i in np.flatnonzero(allowed.any(axis=1))[::-1]:
        actions = np.flatnonzero(allowed[i])
        nodes.append((i, actions, CHILD[i, actions]))

    def best(lam):
        return maximize(belief, nodes, delta, lam)

    left, right = 0., 1.
    lo = hi = best(left)
    w = 0.
    if lo[1] > 0:
        hi = best(right)
        while hi[1] > 0:
            right *= 2
            if right > 1e9:
                raise ArithmeticError("failed to bracket multiplier")
            hi = best(right)
        for _ in range(36):
            mid = (left+right)/2
            trial = best(mid)
            if trial[1] > 0:
                lo, left = trial, mid
            else:
                hi, right = trial, mid
        w = -hi[1] / (lo[1]-hi[1])
    lower = w*lo[0] + (1-w)*hi[0]
    upper = min(lo[2], hi[2])
    assert -1e-10 <= upper-lower <= 1e-8
    c, e, price = (w*evaluate(lo, belief, truth, budget)
                   + (1-w)*evaluate(hi, belief, truth, budget))
    return dict(budget=budget, delta=delta, lower=lower, upper=upper,
                weight_left=w, evaluated_coverage=c, evaluated_risk=e/c if c else None,
                evaluated_cost=price)


def run():
    start = perf_counter()
    seen = set()
    fitted = fit_premises(sample([38001], 128, seen))
    sample([38002], 64, seen)
    data = sample(range(38100, 38108), 16, seen)
    model = Belief(fitted.joint(data))
    report = {}
    for name, law in [('ordinary', Law()), ('shift', Law(1.3, -.5, .15, .08)),
                      ('omitted', Law(omitted=.30)), ('impossible', Law(omitted=.50))]:
        actual = Belief(law.joint(data))
        row = {}
        for key, belief in [('true', actual), ('fitted', model)]:
            row[key] = [frontier(belief, actual, budget=b) for b in range(5)]
            print(name, key, [(round(z['evaluated_coverage'], 5),
                               round(z['evaluated_risk'] or 0., 5)) for z in row[key]])
        report[name] = row
    report['seconds'] = perf_counter()-start
    write_json('frontier.json', report)


if __name__ == '__main__':
    run()
