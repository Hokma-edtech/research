"""Model checks using training or independent toy circuits only."""
from functools import lru_cache
import unittest

import numpy as np

from circuits import BITS, COST, BUDGET, Law, sample, execute, essential
from planning import Belief, terminal_weights, MATCH, LEVEL
from study_dag import metrics


class TestDAG(unittest.TestCase):
    def setUp(self):
        self.batch = sample([888881], 10, set())
        self.joint = Law().joint(self.batch)
        self.belief = Belief(self.joint)

    def test_gate_truth_and_dependencies(self):
        y = execute(BITS, np.arange(5), (0, 1, 2))
        for row, label in zip(BITS, y):
            a, b, c, d, e, g = row
            self.assertEqual(label, ((a & b) if d ^ g else (a | c)) ^ e)
        self.assertTrue(all(map(essential, self.batch.tables)))

    def test_split_disjointness(self):
        seen = set()
        for deep in (False, False, True):
            sample([888882], 16, seen, deep)
        self.assertEqual(len(seen), 48)

    def test_correlated_channel(self):
        channel = Law().channel()
        np.testing.assert_allclose(channel.sum(axis=1), 1.)
        self.assertGreater(channel[0] @ (BITS[:, 0] * BITS[:, 1]),
                           (channel[0] @ BITS[:, 0]) * (channel[0] @ BITS[:, 1]))
        np.testing.assert_allclose(self.joint.sum(axis=(1, 2)), 1.)

    def test_bellman_against_raw_enumeration(self):
        joint = self.joint[0]
        for certificate in (False, True):
            @lru_cache(None)
            def value(rows, available, budget):
                mass = joint[list(rows)].sum(axis=0)
                stop = mass.max()
                if certificate:
                    stop = mass.sum() if stop >= LEVEL*mass.sum() else 0.
                choices = [stop]
                for a in available:
                    if COST[a] > budget:
                        continue
                    remaining = tuple(j for j in available if j != a)
                    choices.append(sum(value(tuple(r for r in rows if BITS[r, a] == bit),
                                             remaining, budget-COST[a]) for bit in range(2)))
                return max(choices)

            pi, root = self.belief.bellman(certificate)
            self.assertAlmostEqual(root[0], value(tuple(range(64)), tuple(range(6)), BUDGET))
            records, cov, _ = metrics(self.belief, self.belief, pi)
            np.testing.assert_allclose(root, cov[:, 3] if certificate else records[:, 0])

    def test_uniform_random_probability_conservation(self):
        pi = self.belief.select('random')
        np.testing.assert_allclose(terminal_weights(pi) @ MATCH, 1.)
        pi = pi.copy()
        pi[:, -1] = 0
        with self.assertRaises(ValueError):
            terminal_weights(pi)

    def test_hidden_flip_and_impossibility(self):
        pi = self.belief.select('certificate')
        _, cov, err = metrics(self.belief, self.belief, pi)
        for p in (.3, .5):
            perturbed = Belief(Law(omitted=p).joint(self.batch))
            rows, new_cov, new_err = metrics(self.belief, perturbed, pi)
            np.testing.assert_allclose(cov, new_cov, atol=1e-12)
            np.testing.assert_allclose(new_err, p*cov + (1-2*p)*err, atol=1e-12)
            if p == .5:
                np.testing.assert_allclose(rows[:, 0], .5)
                np.testing.assert_allclose(perturbed.bellman(True)[1], 0.)


if __name__ == '__main__':
    unittest.main()
