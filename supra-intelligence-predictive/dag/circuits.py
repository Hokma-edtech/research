"""Executable circuits, one-shot sensor kernels and a fitted premise model."""
from dataclasses import dataclass
from itertools import product

import numpy as np
from scipy.special import expit
from sklearn.linear_model import LogisticRegression

BITS = np.array(list(product((0, 1), repeat=6)), dtype=np.int8)
COST = np.array([1, 1, 1, 2, 2, 2])
BUDGET = 4
OPS = (np.bitwise_and, np.bitwise_or, np.bitwise_xor)


def execute(x, roles, ops):
    a, b, c, d, e = x[:, roles].T
    p, q = OPS[ops[0]](a, b), OPS[ops[1]](a, c)
    if len(ops) == 5:
        p = OPS[ops[3]](p, c)
        q = OPS[ops[4]](q, b)
    return OPS[ops[2]](np.where(d ^ x[:, 5], p, q), e)


def essential(y):
    return all(np.any(y != y[np.arange(64) ^ (1 << i)]) for i in range(6))


@dataclass
class Batch:
    scores: np.ndarray
    tables: np.ndarray
    seeds: np.ndarray


def sample(seeds, size, seen, deep=False):
    """One labelled circuit and one score vector per item, disjoint truth tables."""
    scores, tables, groups = [], [], []
    for seed in seeds:
        rng = np.random.default_rng(seed)
        accepted = 0
        for _ in range(100000):
            roles = rng.permutation(5)
            ops = rng.integers(3, size=5 if deep else 3)
            y = execute(BITS, roles, ops)
            key = y.tobytes()
            if key in seen or not essential(y):
                continue
            seen.add(key)
            tables.append(y)
            scores.append(rng.normal(size=6))
            groups.append(seed)
            accepted += 1
            if accepted == size:
                break
        else:
            raise RuntimeError("Not enough unused truth tables")
    return Batch(np.array(scores), np.array(tables), np.array(groups))


@dataclass(frozen=True)
class Law:
    slope: float = .8
    intercept: float = .2
    common: float = .05
    local: float = .03
    omitted: float = 0.

    def prior(self, scores):
        return expit(self.slope * scores + self.intercept)

    def channel(self):
        """Rows are true vectors, columns are full potential sensor transcripts."""
        d = (BITS[:, None, :] != BITS[None, :, :]).sum(axis=-1)
        clean = self.local**d * (1 - self.local)**(6-d)
        return (1 - self.common) * clean + self.common * clean[:, ::-1]

    def joint(self, batch):
        p = self.prior(batch.scores)[:, None, :]
        prob = np.where(BITS, p, 1-p).prod(axis=2)
        label = self.omitted + (1-2*self.omitted) * batch.tables
        channel = self.channel()
        return np.stack([(prob * (1-label)) @ channel, (prob * label) @ channel], axis=2)


def fit_premises(batch):
    """The true bits are supervised during training only. No hidden noise labels."""
    rng = np.random.default_rng(np.random.SeedSequence([38001, 1]))
    z = np.repeat(batch.scores, 64, axis=0)
    x = (rng.random(z.shape) < Law().prior(z)).astype(np.int8)
    sensors = x ^ (rng.random((len(x), 1)) < .05) ^ (rng.random(x.shape) < .03)
    model = LogisticRegression(C=1., max_iter=1000).fit(z.reshape(-1, 1), x.ravel())
    sign = 1. - 2. * (x ^ sensors)
    # E[sign_i sign_j] = (1-2*local)^2 for i != j.
    corr = ((sign.sum(axis=1)**2 - 6) / 30).mean()
    bias = np.sqrt(np.clip(corr, .0001, .9999))
    common = np.clip((1-sign.mean()/bias)/2, .0001, .4999)
    return Law(float(model.coef_[0, 0]), float(model.intercept_[0]),
               float(common), float((1-bias)/2))
