from copy import deepcopy
from itertools import product
import unittest

from cost import HERE,np,json,F,historical,system
from frontier import verify
from greedy import greedy,run as run_greedy
from replay import run as replay


class CostChecks(unittest.TestCase):
    def test_complete_curve(self):
        p=historical()
        curve=json.loads((HERE/'curve.json').read_text())
        self.assertEqual(verify(p,curve),14)
        changed=deepcopy(curve)
        changed['segments'][3]['bitmap']='0x1'
        with self.assertRaises(AssertionError):
            verify(p,changed)
        changed=deepcopy(curve)
        changed['bounds'][-2]['prices'][1]=['0']*len(p.b)
        with self.assertRaises(AssertionError):
            verify(p,changed)

    def test_costs(self):
        rows=json.loads((HERE/'replay.json').read_text())
        self.assertEqual(replay(),rows)
        self.assertEqual(rows[3]['priced']['total'],'3292')
        self.assertEqual(rows[3]['minimum'],'2320')
        self.assertEqual(rows[3]['shared']['total'],'3529')

    def test_greedy(self):
        actual=run_greedy()
        self.assertEqual(json.loads((HERE/'greedy.json').read_text()),actual)
        for r in actual:
            self.assertTrue(F(r['optimum'])<=F(r['cost'])<=F(r['optimum'])*F(51,50))

    def test_exhaustive_three_models(self):
        # All 512 complete tables. Every feasible submask is considered for
        # each optimum. Keep a fixed sample of tables for the greedy comparison.
        rank=np.array([[1,2,0],[0,1,2],[2,0,1]])
        g=np.array([[5,1,1],[2,1,6],[1,2,3]])
        c=np.array([3,6,9])
        sets=np.array(list(product((0,1),repeat=9)))
        costs=sets@g.ravel()+sets.reshape(-1,3,3).any(axis=1)@c
        for k,y in enumerate(sets):
            a,b=system(rank,y.reshape(3,3),(1,3))
            feasible=(a@sets.T>=b[:,None]).all(axis=0)
            optimum=costs[feasible].min()
            if k%5==0:
                z=greedy(a,b,g,c)
                price=g[z].sum()+c[z.any(axis=0)].sum()
                self.assertGreaterEqual(price,optimum)
                self.assertLessEqual(6*price,11*optimum)
