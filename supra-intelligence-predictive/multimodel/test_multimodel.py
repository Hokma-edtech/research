import json
from math import comb
import unittest
import numpy as np
from pair_route import predictors
from replay_agents import ROOT, upper_count, read, evaluate, validate, RANK_SEED, AUDIT_SEED
from verify_sources import check_blob


class ReplayChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.repos, cls.rows = read()
        cls.tie = np.random.default_rng(RANK_SEED).permutation(500)

    def test_sources_and_aggregates(self):
        self.assertEqual(len(self.rows),11)
        self.assertEqual(sum(len(v) for v in self.rows.values()),5500)
        self.assertEqual(len(np.unique(self.repos)),12)
        with self.assertRaises(ValueError):
            check_blob(b'{}', 'bad')

    def test_hypergeom_exhaustive(self):
        for total in range(1,13):
            for sampled in range(total+1):
                for failed in range(sampled+1):
                    weights = []
                    for k in range(total+1):
                        left = sum(comb(k,j)*comb(total-k,sampled-j)
                                   for j in range(failed+1))
                        if left*880 >= comb(total,sampled):
                            weights.append(k)
                    self.assertEqual(upper_count(total,sampled,failed,1/880),max(weights))

    def test_holdout(self):
        data = next(iter(self.rows.values()))
        label = next(iter(self.rows))
        result = evaluate(self.repos,data,self.tie)
        self.assertEqual(result['kept'],[129,252,380,500])
        saved = json.loads((ROOT/'metrics.json').read_text())
        for m,values in result['risk'].items():
            np.testing.assert_allclose(values,saved['models'][label][m],atol=1e-12)

    def test_hidden_audit_labels(self):
        sample = np.random.default_rng(AUDIT_SEED).permutation(500)<125
        for v in self.rows.values():
            alt = v.copy()
            alt[~sample,0] = 1-v[~sample,0]
            before,after = [validate(d,self.tie,sample,.05/44) for d in (v,alt)]
            self.assertEqual(before['chosen'],after['chosen'])
            for a,b in zip(before['candidates'],after['candidates']):
                self.assertEqual(a['upper'],b['upper'])

    def test_pair_class_orientation(self):
        # When low-call records favor B and high-call records favor A, the
        # assignment gain for B should be higher in the low-call group.
        x = np.tile([[10.,.2],[50.,1.]],(50,1))
        y = (x[:,0]>30).astype(int)
        s = predictors(x,y,1-y,x[:2])
        self.assertGreater(s['program'][0],.95)
        self.assertLess(s['program'][1],-.95)

    def test_pair_file(self):
        info = json.loads((ROOT/'pairs.json').read_text())
        self.assertEqual(len(set(map(tuple,info['pairs']))),110)
        self.assertTrue(all(a!=b for a,b in info['pairs']))
        x = np.array(info['pair_values'])
        for j,m in enumerate(info['methods']):
            for col,metric in enumerate(info['metrics']):
                self.assertAlmostEqual(info['summary'][m][metric], x[:,j,col].mean())
        self.assertTrue(np.all(x[:,-1,0,None] >= x[:,:,0]-1e-8))
        self.assertAlmostEqual(info['summary']['uniform']['resolution'],info['average_single'][0])

    def test_single_model_control(self):
        from single import run
        stored = json.loads((ROOT/'single.json').read_text())
        replayed = run()
        self.assertEqual(len(replayed['pairs']),110)
        np.testing.assert_allclose(stored['pairs'],replayed['pairs'],atol=1e-12)
        np.testing.assert_allclose(np.mean(stored['pairs'],axis=0),stored['mean'])

    def test_cross_model_report(self):
        records = json.loads((ROOT/'folds.json').read_text())
        summary = json.loads((ROOT/'metrics.json').read_text())
        for name, folds in records.items():
            self.assertEqual(sum(v['size'] for v in folds.values()),500)
            self.assertEqual(sum(v['kept'] for v in folds.values()),252)
            for method,risk in summary['models'][name].items():
                value = sum(r['failures'][method] for r in folds.values())/252
                self.assertAlmostEqual(risk[1],value)
        for method, risk in summary['mean_risk'].items():
            np.testing.assert_allclose(risk,
                np.mean([v[method] for v in summary['models'].values()],axis=0))

