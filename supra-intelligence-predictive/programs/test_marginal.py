import itertools
import unittest
import numpy as np
from marginal import replay
from audit_study import refit, gate

def exact(x, y, table):
    """Independent recursion on subsets of samples, without memoization."""
    def value(rows, remaining):
        hits = np.bincount(y[rows], minlength=16)
        leaf = np.exp(1.5*(hits-len(rows))).mean()
        if not remaining:
            return leaf
        branch = 0.
        for i in remaining:
            branch += np.prod([value(rows[x[rows, i] == b], remaining-{i}) for b in (0, 1)])
        return branch/len(remaining) if table else .5*(leaf+branch/len(remaining))
    root = value(np.arange(len(y)), set(range(x.shape[1])))
    if table == 2:
        return .5*(root+value(np.arange(len(y)), set()))
    return root


def partitions(x, y, batch, table):
    valid = y >= 0
    x, y = x[valid], y[valid]
    cuts = list(range(batch, len(y), batch)) if batch else []
    z = 0.
    for flags in itertools.product((False, True), repeat=len(cuts)):
        start, w = 0, 1.
        for split, stop in zip(flags, cuts):
            if split:
                r = (stop-start)//batch
                w *= exact(x[start:stop], y[start:stop], table)/(2*r*(r+1))
                start = stop
        age = (len(y)-start-1)//batch if batch else 0
        w *= .5+.5/(age+1)
        z += w*exact(x[start:], y[start:], table)
    return z


class MixtureTests(unittest.TestCase):
    def test_all_partitions_and_one_step_predictions(self):
        x = np.array([[0,1],[0,0],[1,0],[0,1],[0,1],[0,0],[1,1]])
        y = np.array([0,1,0,-1,0,3,7])
        for table in (False, True, 2):
            for b in (0, 1, 2, 3, 16):
                w, logz = replay(x, y, b, table)
                z = partitions(x, y, b, table)
                self.assertAlmostEqual(np.log(z), logz, places=11)
                base = partitions(x[:-1], y[:-1], b, table)
                for c in range(16):
                    alt = y.copy()
                    alt[-1] = c
                    ratio = partitions(x, alt, b, table)/base
                    self.assertAlmostEqual(ratio, w[-1,c]+np.exp(-1.5)*(1-w[-1,c]), places=11)

    def test_dimension_six_and_forecast_only(self):
        rng = np.random.default_rng(339)
        x = rng.integers(2, size=(230, 6))
        y = rng.integers(-1, 16, size=len(x))
        y[::3] = -1
        for table in (False, True, 2):
            w, lz = replay(x, y, table=table)
            ii = np.flatnonzero(y >= 0)
            seen = w[ii, y[ii]]
            self.assertAlmostEqual(lz, np.log(seen+(1-seen)*np.exp(-1.5)).sum(), places=9)
            change = y.copy()
            change[101:] = 7
            alt, _ = replay(x, change, table=table)
            np.testing.assert_array_equal(w[:102], alt[:102])
            np.testing.assert_allclose(w, replay(x[:, ::-1], y, table=table)[0], atol=1e-11)

    def test_masking_and_admission(self):
        rng = np.random.default_rng(171)
        bits = rng.integers(2, size=(94, 6))
        audit = np.arange(94) % 2 == 0
        y = rng.integers(16, size=audit.sum())
        for method in ('cart','products','svm'):
            result = refit(bits, audit, y, method)
            self.assertTrue((result[:31] == 0).all())
            alt = y.copy()
            alt[31:] = 0
            np.testing.assert_array_equal(result[:63], refit(bits,audit,alt,method)[:63])
        frozen, bg = np.ones((94,3)), np.zeros((94,3))
        changed = bg.copy()
        changed[~audit] = 1
        np.testing.assert_array_equal(gate(bg,frozen,audit,95)[audit],
                                      gate(changed,frozen,audit,95)[audit])

    def test_reject_bad_input(self):
        for x,y in [([[1]*7], [1]), ([[2]], [0]), ([[0]], [16]), ([[1]], [])]:
            with self.assertRaises(ValueError):
                replay(x,y)

