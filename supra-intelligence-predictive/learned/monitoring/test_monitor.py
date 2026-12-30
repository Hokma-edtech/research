import unittest
import itertools
import numpy as np
from monitor import alarm, T, STARTS, ALPHA, ALT


class Tests(unittest.TestCase):
    def test_mixture(self):
        sequences = np.array([np.zeros(T), np.ones(T), np.arange(T)%3==0,
                              np.arange(T)>51],dtype=bool)
        for p in (.05,.0125,.03125):
            stops = alarm(sequences,p)
            for row,stop in zip(sequences,stops):
                lr = np.ones((len(STARTS),len(ALT)))
                expected = T+1
                for t,hit in enumerate(row):
                    lr[STARTS<=t] *= ALT/p if hit else (1-ALT)/(1-p)
                    if lr.mean()>=1/ALPHA:
                        expected=t+1
                        break
                self.assertEqual(stop,expected)

    def test_sharp_bounds(self):
        for errors in itertools.product([0,1],repeat=4):
            k=sum(errors)
            for rho in (0,.5,1):
                prob=sum(rho*v/4 for v in errors)+(1-rho)*int(k>0)/4
                self.assertLessEqual(prob,(rho+(1-rho)/4)*int(k>0))
                self.assertAlmostEqual(prob,(rho*k+(1-rho)*int(k>0))/4)

    def test_observational_equivalence(self):
        from monitor import run
        rows=run()['cases']
        for name in ('single_hidden','all_hidden'):
            for key in ('alarms','early','detected','median_detected_delay'):
                self.assertEqual(rows[name]['methods']['checked_proxy'][key],
                                 rows['stable']['methods']['checked_proxy'][key])
