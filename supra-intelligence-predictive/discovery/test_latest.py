import unittest
import numpy as np
from combined import latest
from discover import fit_rule


class RecentRuleCheck(unittest.TestCase):
    def test_exact_timing(self):
        x=np.arange(100)[:,None]
        audit=np.ones(100,bool)
        y=np.repeat([3,9,12,4],[32,32,32,4])
        np.testing.assert_array_equal(latest(x,audit,y),np.repeat([0,3,9,12],[32,32,32,4]))

    def test_adaptive_slot(self):
        rng=np.random.default_rng(20)
        x=rng.uniform(size=(240,5))
        audit=rng.random(240)<.75
        labels=rng.integers(0,16,audit.sum())
        y=latest(x,audit,labels)
        for t in range(240):
            end=(audit[:t].sum()//32)*32
            if end==0:
                self.assertEqual(y[t],0)
            else:
                train=np.flatnonzero(audit)[end-32:end]
                rule=fit_rule(x[train],labels[end-32:end])
                self.assertEqual(y[t],rule.predict(x[t:t+1])[0])
