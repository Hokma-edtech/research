"""Small deterministic checks and archive reconstruction. No model refits."""
from itertools import combinations, product
import json
import unittest

import numpy as np

from benchmark_wide import CASES, METHODS, N, ROOT, TEST, summarize
from screen import cutoff, extensions, pair_scores, predict, select, signs


class ScreenTests(unittest.TestCase):
    def test_blocked_matches_dense(self):
        rng = np.random.default_rng(107)
        for d in (1, 7, 19):
            x = signs(rng.integers(2, size=(53, d)))
            y = signs(rng.integers(2, size=53))
            dense = np.abs(x.T @ (y[:, None] * x))
            np.fill_diagonal(dense, 0)
            for block in (1, 4, 7, 256):
                np.testing.assert_allclose(pair_scores(x, y, block), dense.max(1) / 53)

    def test_extension_matches_direct_products(self):
        rng = np.random.default_rng(113)
        x = signs(rng.integers(2, size=(127, 11)))
        y = signs(rng.integers(2, size=127))
        chosen = [7, 3, 9]
        expected = []
        for k in range(len(chosen) + 1):
            for subset in combinations(chosen, k):
                term = y * x[:, subset].prod(axis=1)
                expected.append(np.abs(term @ x) / len(y))
        np.testing.assert_allclose(extensions(x, y, chosen), np.max(expected, axis=0))

    def test_selector_on_full_cube(self):
        x = np.array(list(product((0, 1), repeat=7)) * 8, dtype=np.int8)
        y = np.where(x[:, 0], x[:, 1] == x[:, 2], x[:, 3] == x[:, 4]).astype(np.int8)
        chosen, steps = select(x, y)
        self.assertEqual(steps, [[1, 2, 3, 4], [0]])
        self.assertEqual(chosen, list(range(5)))
        self.assertEqual(select(x, y, pairs=False)[0], [])
        self.assertEqual(select(x, y, closure=False)[0], [1, 2, 3, 4])
        self.assertEqual(select(x, y, cap=2)[0], [1, 2])
        np.testing.assert_array_equal(predict(x, y, x, chosen), y)

    def test_tied_and_missing_cells(self):
        x = np.array([[0, 0], [0, 0], [1, 1]], dtype=np.int8)
        y = np.array([0, 1, 1], dtype=np.int8)
        test = np.array([[0, 0], [1, 0], [1, 1]], dtype=np.int8)
        np.testing.assert_array_equal(predict(x, y, test, [1, 0]), [0, 1, 1])
        np.testing.assert_array_equal(predict(x, y, test, []), [1, 1, 1])
        np.testing.assert_array_equal(predict(x[:2], y[:2], test, []), [0, 0, 0])

    def test_archived_summaries(self):
        saved = json.loads((ROOT / 'results.json').read_text())
        self.assertEqual([saved[k] for k in ('n', 'test', 'd', 'seed_count')],
                         [N, TEST, 1024, 24])
        records = {seed: {} for seed in range(731001, 731025)}
        for case in CASES:
            log = (ROOT / (case + '.jsonl')).read_text().splitlines()
            self.assertEqual(len(log), len(records))
            for line in log:
                seed, methods = json.loads(line)
                self.assertNotIn(case, records[seed])
                self.assertEqual(set(methods), set(METHODS) - ({'oracle'} if case == 'dense' else set()))
                screen = methods['screen']
                chosen = [i for step in screen['steps'] for i in step]
                self.assertLessEqual(len(chosen), 8)
                self.assertEqual(len(chosen), len(set(chosen)))
                self.assertEqual(sorted(chosen) == screen['active'], screen['exact'])
                records[seed][case] = methods
        rebuilt = summarize(list(records.items()))
        self.assertEqual(set(saved['cases']), set(rebuilt))
        for case, methods in rebuilt.items():
            self.assertEqual(set(saved['cases'][case]), set(methods))
            for method, stats in methods.items():
                archived = saved['cases'][case][method]
                self.assertEqual(set(archived), set(stats))
                for name, value in stats.items():
                    if name in ('wins', 'recovered'):
                        self.assertEqual(archived[name], value)
                    else:
                        np.testing.assert_allclose(archived[name], value, rtol=1e-10, atol=1e-12)
        expected = [(d, seed) for d in (64, 256, 1024, 4096) for seed in range(732001, 732009)]
        self.assertEqual([(r['d'], r['seed']) for r in saved['scaling']], expected)
        for row in saved['scaling']:
            self.assertAlmostEqual(row['threshold'], cutoff(N, row['d']))


if __name__ == '__main__':
    unittest.main()
