import unittest
import numpy as np
from experiment import predictions, update, best_one, simulate, K, SHARE


class Tests(unittest.TestCase):
    def test_unseen_bits(self):
        rng=np.random.default_rng(12)
        f=rng.normal(size=(12,9,5))
        theta=rng.normal(size=(12,5))
        q=rng.random((12,9))
        bits=rng.integers(2,size=(12,9))
        original=predictions(f,q,bits,theta)
        for score,group in [(abs(q-.5),slice(0,16)),(abs(np.einsum('ndf,nf->nd',f,theta)),16)]:
            other=bits.copy()
            other[np.arange(12)[:,None],np.argsort(score,axis=1)[:,5:]]^=1
            np.testing.assert_array_equal(original[:,group],predictions(f,q,other,theta)[:,group])

    def test_no_audit(self):
        w=np.full((2,K),1/K)
        share=np.full(2,SHARE)
        a=update(w,np.eye(2,K),np.zeros(2),share)
        np.testing.assert_allclose(a,w)
        u=update(w,np.eye(2,K),np.ones(2),share)
        self.assertLess(u[0,0],u[0,1])
        np.testing.assert_allclose(u.sum(axis=1),1.)

    def test_comparator(self):
        loss=np.random.default_rng(1).random((3,8,K))
        for x,v in zip(loss,best_one(loss)):
            expected=min(x[:s,i].sum()+x[s:,j].sum()
                         for i in range(K) for j in range(K) for s in range(9))
            self.assertAlmostEqual(v,expected)

    def test_no_shift_before_change(self):
        cases=simulate(71,17,8)['cases']
        for row in cases.values():
            for method in ('balanced','gated','alarm_share','fixed_share','ridge','frozen'):
                self.assertAlmostEqual(row[method]['first50'],cases['stable'][method]['first50'])
