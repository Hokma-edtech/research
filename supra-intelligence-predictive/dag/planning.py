"""Finite joint posteriors, exact acquisition policies and one-step imitation."""
from itertools import product

import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from scipy.special import xlogy

from circuits import BITS, BUDGET, COST

# -1 denotes an unused measurement. Use topological order, sorted by price spent.
HISTORY = np.array(sorted([h for h in product((-1, 0, 1), repeat=6)
                           if (np.array(h) >= 0) @ COST <= BUDGET],
                          key=lambda h: int((np.array(h) >= 0) @ COST)))
INDEX = {tuple(h): i for i, h in enumerate(HISTORY)}
SPENT = (HISTORY >= 0) @ COST
CALLS = (HISTORY >= 0).sum(axis=1)
VALID = (HISTORY < 0) & (COST + SPENT[:, None] <= BUDGET)
# Nonexistent transitions index the root, and are masked before every selection.
CHILD = np.zeros((len(HISTORY), 6, 2), dtype=int)
for i, j in zip(*np.where(VALID)):
    for s in (0, 1):
        h = HISTORY[i].copy()
        h[j] = s
        CHILD[i, j, s] = INDEX[tuple(h)]
MATCH = ((HISTORY[:, None] < 0) | (HISTORY[:, None] == BITS)).all(axis=2).astype(float)
H, A = np.where(VALID)
STOP = -1
RANDOM = -2
LEVEL = .90


def entropy(p):
    return -xlogy(p, p) - xlogy(1-p, 1-p)


class Belief:
    def __init__(self, joint):
        mass = MATCH @ joint
        self.mass = mass.sum(axis=2)
        self.p = mass[:, :, 1] / self.mass
        self.conf = np.maximum(self.p, 1-self.p)
        self.shape = self.p.shape

    def bellman(self, certificate, targets=False):
        """Conditional utility at a node equals optimal mass divided by node mass."""
        terminal = self.conf >= LEVEL if certificate else self.conf
        utility = self.mass * terminal
        action = np.full(self.shape, STOP)
        for i in range(len(HISTORY)-1, -1, -1):
            feasible = np.flatnonzero(VALID[i])
            if not len(feasible):
                continue
            q = utility[:, CHILD[i, feasible]].sum(axis=-1)
            best = q.argmax(axis=1)
            action[:, i] = feasible[best]
            utility[:, i] = q.max(axis=1)
            if certificate:
                met = self.conf[:, i] >= LEVEL
                action[met, i] = STOP
                utility[met, i] = self.mass[met, i]
        if targets:
            y = utility[:, CHILD[H, A]].sum(axis=-1) / self.mass[:, H]
            return action, utility[:, 0], y
        return action, utility[:, 0]

    def quantities(self):
        child = CHILD[H, A]
        prob = self.mass[:, child] / self.mass[:, H, None]
        p = self.p[:, H]
        nxt = self.p[:, child]
        info = entropy(p) - (prob * entropy(nxt)).sum(axis=2)
        # Cross-class edge masses remaining in each outcome are proportional
        # to prob**2 * nxt * (1-nxt), averaged with outcome masses prob.
        cut = p * (1-p) - (prob**3 * nxt * (1-nxt)).sum(axis=2)
        return prob, nxt, info, cut

    def features(self):
        prob, nxt, info, cut = self.quantities()
        both = self.conf[:, CHILD[H, A]]
        one_step = (prob * (both >= LEVEL)).sum(axis=2)
        expected = (prob * both).sum(axis=2)
        data = (self.conf[:, H], BUDGET-SPENT[H], COST[A], CALLS[H],
                VALID[H].sum(axis=1), ((COST == 1) & VALID[H]).sum(axis=1),
                prob[:, :, 0], both[:, :, 0], both[:, :, 1],
                expected, one_step, info, cut, abs(nxt[:, :, 1]-nxt[:, :, 0]))
        return np.stack(np.broadcast_arrays(*data), axis=-1)

    def select(self, method, model=None):
        if method == 'passive':
            return np.full(self.shape, STOP)
        if method == 'random':
            return np.broadcast_to(np.where(VALID.any(axis=1), RANDOM, STOP), self.shape)
        if method in ('forced', 'certificate'):
            return self.bellman(method == 'certificate')[0]
        if method == 'rank':
            x = self.features()
            values = model.predict(x.reshape(-1, x.shape[-1])).reshape(x.shape[:2])
        elif method in ('epig', 'ec2'):
            _, _, info, cut = self.quantities()
            values = (info if method == 'epig' else cut) / COST[A]
        else:
            raise ValueError(method)
        scores = np.full((*self.shape, 6), -np.inf)
        scores[:, H, A] = values
        policy = scores.argmax(axis=2)
        policy[:, ~VALID.any(axis=1)] = STOP
        if method == 'rank':
            policy[self.conf >= LEVEL] = STOP
        return policy


def fit_rank(belief):
    """Distil computed action values, excluding states where commitment is immediate."""
    _, _, q = belief.bellman(True, targets=True)
    fit = belief.conf[:, H] < LEVEL
    x = belief.features()[fit]
    y = q[fit]
    model = HistGradientBoostingRegressor(max_iter=100, max_depth=5, max_leaf_nodes=20,
                                          early_stopping=False, random_state=38003)
    return model.fit(x, y), len(y)


def terminal_weights(policy):
    """Conditional route coefficients, with the sensor vector held fixed."""
    weights = np.zeros_like(policy, dtype=float)
    weights[:, 0] = 1
    for i, valid in enumerate(VALID):
        a = policy[:, i]
        if not np.all((a == STOP) | ((a == RANDOM) & valid.any()) | ((a >= 0) & valid[a])):
            raise ValueError('infeasible query')
        for j in np.flatnonzero(valid):
            prob = np.where(a == RANDOM, 1./valid.sum(), (a == j).astype(float))
            weights[:, CHILD[i, j]] += (prob * weights[:, i])[:, None]
    return weights * (policy == STOP)
