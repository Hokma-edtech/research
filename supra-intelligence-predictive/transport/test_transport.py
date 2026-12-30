from pathlib import Path
import json
import unittest
import numpy as np
from certified import (interval,compatible,fit_probe,first_probe,robust,TAIL,DELTA)
from information import solve,optimal,saddle
from circuits import BITS


class Transfer(unittest.TestCase):
    def test_regions(self):
        self.assertAlmostEqual(TAIL,0.0005)
        self.assertEqual(interval(0,0),(0.,1.))
        np.testing.assert_allclose(compatible((.1,.2),(.5,.6),(.3,.4)),[.25,.75])
        np.testing.assert_allclose(compatible((.5,.6),(.1,.2),(.3,.4)),[.25,.75])
        self.assertIsNone(compatible((.1,.2),(.1,.2),(.4,.7)))
        self.assertEqual(compatible((.1,.4),(.1,.4),(.2,.2)),(0.,1.))

    def test_policies(self):
        hist=[[dict(cmin=.4,gmax=-.04),dict(cmin=1.,gmax=.04)]]*2
        choice=robust(hist,(0.,1.))
        self.assertAlmostEqual(choice['lower'],.7,places=5)
        self.assertFalse(robust(hist,(0.,1.),hidden=.05)['weights'])
        self.assertFalse(robust(hist,None)['weights'])

    def test_probe(self):
        rng=np.random.default_rng(9317)
        a,b=rng.dirichlet(np.ones(128),2).reshape(2,2,64)
        bit,cost=fit_probe(a,b)
        single,_=first_probe(a,b)
        self.assertLessEqual(cost.max(),4)
        self.assertGreaterEqual(((b-a)*bit).sum(),((b-a)*single).sum()-1e-10)
        self.assertLessEqual(((b-a)*bit).sum(),np.abs(b-a).sum()/2+1e-10)

    def test_information(self):
        # One informative measurement with known inverse slope variance.
        a=np.where(BITS[:,0],.2,.8)[None]/32
        b=np.where(BITS[:,0],.8,.2)[None]/32
        opt=saddle(a,b)
        self.assertAlmostEqual(opt['center'],.5)
        self.assertAlmostEqual(opt['lower_asymptotic'],.25/.6**2)
        self.assertAlmostEqual(opt['upper_all_n'],.25/.6**2)
        self.assertEqual(optimal(a,a)[0],0.)
        with self.assertRaises(ValueError):
            saddle(a,a)
        for w in (.1,.4,.9):
            info,der,_,_=solve(a,b,w)
            approx=(solve(a,b,w+1e-5)[0]-solve(a,b,w-1e-5)[0])/2e-5
            self.assertAlmostEqual(der,approx)

    def test_archive(self):
        res=json.loads(Path(__file__).with_name('results.json').read_text())
        for case in res['tests']:
            for item in case['selected'].values():
                lo,hi=item['region']
                self.assertTrue(lo<=case['weight']<=hi)
                if not item['weights']:
                    self.assertEqual(item['lower'],0.)
                    continue
                self.assertAlmostEqual(sum(item['weights']),1.)
                self.assertGreaterEqual(min(item['weights']),0.)
                truth=item['check']
                self.assertGreaterEqual(truth['coverage'],item['lower'])
                self.assertLessEqual(truth['risk']+item['hidden']/truth['coverage'],DELTA)
                self.assertGreaterEqual(truth['unseen_flip_risk'],.30)
                for v in (lo,hi):
                    g,c=0.,0.
                    for s,prob in enumerate((1-v,v)):
                        for w,cal in zip(item['weights'],res['calibration'][s]):
                            g+=prob*w*cal['gmax']
                            c+=prob*w*cal['cmin']
                    self.assertLessEqual(g+item['hidden'],0.)
                    self.assertGreaterEqual(c+1e-12,item['lower'])
        selected=res['tests'][2]['selected']
        self.assertAlmostEqual(selected['dynamic']['lower']-selected['none']['lower'],.09731,places=5)
