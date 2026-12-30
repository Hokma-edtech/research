import unittest
from itertools import combinations, product
import json
import numpy as np
from rare import ROOT, apply, best_prefix, penalty, draws, lower_bound, summarize


class RareTests(unittest.TestCase):
    def test_rule_and_penalty(self):
        x = np.array(list(product((0,1),repeat=4))*20, dtype=np.int8)
        y = ((x[:,0] == 0) & (x[:,2] == 1)).astype(np.int8)
        rule, score = best_prefix(x,y,np.array([[0,5,8],[0,3,7]]))
        self.assertEqual(rule,[0,5])
        np.testing.assert_array_equal(apply(x,rule),y)
        self.assertAlmostEqual(score,y.sum()-penalty(4,2))
        self.assertEqual(best_prefix(x,np.zeros_like(y),np.array([[0,5]]))[0],[])

    def test_sampling(self):
        rng = np.random.default_rng(167)
        for k,m in [(8,8),(10,13),(13,58)]:
            ids=draws(rng,1024,m,k)
            self.assertTrue((np.diff(np.sort(ids,axis=1),axis=1)>0).all())
            self.assertTrue(((ids>=0) & (ids<m)).all())

    def test_overlap(self):
        # Three clean positive rows among four, one nuisance bit.
        # Average over fixed data before averaging pairs of random draws.
        pairs=list(combinations(range(4),2))
        moments = []
        for z in product((0,1),repeat=3):
            p = sum(j<3 and z[i]!=z[j] for i,j in pairs)/len(pairs)
            moments.append((2*p,2*p+2*p*p,1-(1-p)**2))
        first,second,chance=np.mean(moments,axis=0)
        bound=lower_bound(4,3,1,d=2,plan={2:2})
        self.assertAlmostEqual(bound,first*first/second)
        self.assertLessEqual(bound,chance)
        self.assertEqual(lower_bound(9,2,5),0)

    def test_saved_report(self):
        record=json.loads((ROOT/'rare.json').read_text())
        self.assertEqual(len(record['raw']),24)
        self.assertEqual(summarize(record['raw']),record['summary'])

