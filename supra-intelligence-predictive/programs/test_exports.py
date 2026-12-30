"""Replay the compact experiment exports and the saved program examples."""
import itertools
import json
import unittest
import numpy as np
from audit_study import CASES, METHODS, SEEDS, ROOT, summarize
from readout import execute, extract
from digit_probe import codebook


class ExportTests(unittest.TestCase):
    def test_all_summaries_against_streams(self):
        rows = [[seed, None, []] for seed in SEEDS]
        for case in CASES:
            raw = (ROOT/(case+'.jsonl')).read_text().splitlines()
            self.assertEqual(len(raw),len(SEEDS))
            for row,line in zip(rows,raw):
                seed,n,metrics = json.loads(line)
                self.assertEqual(row[0],seed)
                self.assertIn(row[1],(None,n))
                row[1] = n
                row[2].append(metrics)
        result = summarize(rows)
        saved = json.loads((ROOT/'summary.json').read_text())
        self.assertEqual(saved['audits'],result['audits'])
        for case in CASES:
            for name in METHODS:
                for k,v in saved['results'][case][name].items():
                    np.testing.assert_allclose(v,result['results'][case][name][k],
                                               atol=2e-10,rtol=0.)

    def test_readout_cube(self):
        data = json.loads((ROOT/'readout.json').read_text())
        cube = np.array(list(itertools.product((0,1), repeat=6)))
        for record in data['cases'].values():
            example = record['example']
            mismatches = (execute(example['rule'],cube) != example['target']).sum()
            self.assertEqual(mismatches,record['raw'][0][-1][0])
        x = np.repeat(cube,4,axis=0)
        y = np.where(x[:,2],x[:,0],x[:,1])
        np.testing.assert_array_equal(execute(extract(x,y),x),y)

    def test_decoder_counts(self):
        probe = json.loads((ROOT/'digit_probe.json').read_text())
        self.assertEqual(len(set(map(tuple,codebook()))), 10)
        np.testing.assert_array_equal(probe['codebook'], codebook())
        for k,v in probe['accuracy'].items():
            self.assertAlmostEqual(sum(f['correct'][k] for f in probe['folds'])/1797,v)

