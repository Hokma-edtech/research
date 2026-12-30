"""Checks on the theorem's mechanisms and the experimental chronology."""
import json
import unittest
from itertools import product
from pathlib import Path

import numpy as np
from features import fit, fit_rule, learn, expand
from online import generate, release
from refine import contrast, improve, orthogonalize, train
from confirm_rotated import SEEDS, summarize

ROOT = Path(__file__).parent


class RepresentationTests(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(777)
        self.x = self.rng.normal(size=(128, 6))
        self.y = np.where(self.x[:, 0]**2 > self.x[:, 1]**2, 5, 13)

    def test_square_free_lower_bound(self):
        signs = np.array(list(product((-1., 1.), repeat=6)))
        x = np.vstack([signs * scale for scale in ([2,1,1,1,1,1], [1,2,1,1,1,1])])
        y = np.where(x[:, 0]**2 > x[:, 1]**2, 5, 13)
        z = expand(x, 6)
        self.assertEqual(z.shape[1], 63)
        fitted = fit_rule(z, y)
        self.assertEqual(np.mean(fitted.predict(z) != y), .25)

    def test_second_moment(self):
        x = self.rng.normal(size=(100000, 6))
        y = np.where(x[:, 0]**2 > x[:, 1]**2, 5, 13)
        g = np.where(y == 5, 1., -1.)
        expected = (2 / np.pi) * np.diag([1., -1., 0., 0., 0., 0.])
        moment = learn(x, y).matrix * np.sign(g.sum())
        np.testing.assert_allclose(moment, expected, atol=.02)

    def test_orthogonal_search(self):
        pairs = orthogonalize(self.rng.normal(size=(16, 2, 6)))
        np.testing.assert_allclose(pairs @ pairs.transpose(0, 2, 1),
                                   np.tile(np.eye(2), (16, 1, 1)), atol=1e-12)
        labels = np.argsort(-np.bincount(self.y), kind='stable')[:2]

        def errors(pair):
            pred = np.where(contrast(self.x, pair) > 0, *labels)
            return (pred != self.y).sum()

        final = improve(self.x, self.y, pairs[0], self.rng)
        self.assertLessEqual(errors(final), errors(pairs[0]))
        np.testing.assert_allclose(final @ final.T, np.eye(2), atol=1e-12)
        np.testing.assert_allclose(contrast(self.x, final), contrast(self.x, -final))

    def test_selection_does_not_change_proposals(self):
        other = self.y.copy()
        other[64:] = 0
        a, b = [train(self.x, y, np.random.default_rng(42)) for y in (self.y, other)]
        np.testing.assert_array_equal(a.pair, b.pair)
        np.testing.assert_array_equal(a.raw.matrix, b.raw.matrix)
        self.assertTrue(np.all(b.predict(self.x) == 0))
        self.assertTrue(np.all(fit(self.x, other).predict(self.x) == 0))

    def test_no_early_entry_or_future_training(self):
        audit = np.arange(len(self.x)) % 2 == 0
        labels = self.y[audit]
        with self.assertRaises(ValueError):
            generate(self.x, audit, self.y, 'refined', self.rng)
        altered = labels.copy()
        altered[32:] = 0
        data = [generate(self.x, audit, y, 'refined', np.random.default_rng(72))
                for y in (labels, altered)]
        first, second = data
        self.assertEqual([start for start, _ in first[1]], [63, 127, 127])
        self.assertTrue(np.all(first[0][:63] == 0))
        np.testing.assert_array_equal(first[0][:127], second[0][:127])
        np.testing.assert_array_equal(first[1][0][1], second[1][0][1])

    def test_hidden_losses_cannot_change_later_weights(self):
        n = len(self.x)
        audit = np.arange(n) % 3 == 0
        loss = self.rng.random((n, 16, 3))
        recent = self.rng.integers(0, 16, n)
        other = loss.copy()
        other[~audit] = 1. - other[~audit]
        result = [release(sc, audit, recent, [], 1) for sc in (loss, other)]
        np.testing.assert_array_equal(result[0][audit], result[1][audit])

    def test_replication_seeds_and_aggregation(self):
        self.assertFalse(set(SEEDS).intersection(s + 9 for s in SEEDS))
        record = json.loads((ROOT / 'replication.json').read_text())
        self.assertEqual([row[0] for row in record['rows']], list(SEEDS))
        stats = summarize(record['rows'])['summary']
        for name, values in stats.items():
            for key, value in values.items():
                np.testing.assert_allclose(value, record['summary'][name][key], atol=1e-12)


if __name__ == '__main__':
    unittest.main()
