"""Independent finite enumeration of the likelihood and alarm inequalities."""
import unittest
import math
import itertools
import numpy as np
from gate import information, radius, first


class MinimaxCheck(unittest.TestCase):
    def test_three_regimes(self):
        for c in (1e-6,.002,.1,.4,.6,math.log(2),1.):
            u=radius(c)
            self.assertLessEqual(u*u/2,information(u)+1e-14)
            self.assertLessEqual(information(u),math.log(2)*u*u+1e-14)
            self.assertAlmostEqual(information(u),min(c,math.log(2)),places=12)

    def test_likelihood_and_waiting(self):
        T=9
        signs=np.array(list(itertools.product((-1.,0.,1.),repeat=T)))
        n=(signs!=0).sum(axis=1)
        for p,x in [(.8,2.),(.3,3.),(.95,4.)]:
            u=radius(x/(p*T))
            null=(p/2)**n*(1-p)**(T-n)
            with np.errstate(divide='ignore'):
                stop=first(np.log1p(u*signs).cumsum(axis=1)>=x)
            self.assertLessEqual(null[stop<=T].sum(),math.exp(-x)+1e-13)
            for mu in (.2*u,.7*u,.95*u):
                loglr=np.log1p(mu*signs).sum(axis=1)
                alt=null*np.exp(loglr)
                m=p*T*information(mu)
                v=T*(p*((1+mu)*math.log1p(mu)**2+
                        (1-mu)*math.log1p(-mu)**2)/2-p*p*information(mu)**2)
                self.assertAlmostEqual(alt.sum(),1.)
                self.assertAlmostEqual(alt@loglr,m)
                self.assertAlmostEqual(alt@((loglr-m)**2),v)
                z=(x+m)/2
                bound=math.exp(z-x)+v/(v+(z-m)**2)
                self.assertLessEqual(alt[stop<=T].sum(),bound+1e-13)
                paid=(signs*(np.arange(T)<stop[:,None])).sum(axis=1)
                cost=mu*(alt@np.minimum(stop,T))
                self.assertAlmostEqual(alt@paid/p,cost)
                self.assertGreaterEqual(cost,T*mu*max(0.,1-bound)-1e-13)
                self.assertLessEqual(cost,min(T,T*u+1/p)+1e-13)


if __name__=='__main__':
    unittest.main()
