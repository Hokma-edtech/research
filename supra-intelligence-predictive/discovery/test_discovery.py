import unittest
import numpy as np
from discover import tracker, expand, plan, fit_rule, births
from evaluate import scores, mix, rolling


class Checks(unittest.TestCase):
    def test_exhaustive_erm_with_ties(self):
        rng=np.random.default_rng(87)
        for n in (1,2,7,16,32):
            for _ in range(12):
                x=rng.integers(0,4,(n,3))
                y=rng.integers(0,4,n)
                best=n
                for z in x.T:
                    for v in np.unique(z):
                        for left in range(4):
                            for right in range(4):
                                best=min(best,np.count_nonzero(np.where(z<=v,left,right)!=y))
                self.assertEqual(best,np.count_nonzero(fit_rule(x,y).predict(x)!=y))

    def test_first_birth_and_prefix(self):
        rng=np.random.default_rng(62)
        x=rng.normal(size=(200,4))
        audit=np.arange(200)%2==1
        y=rng.integers(0,16,100)
        a=list(births(x,audit,y))
        self.assertEqual([(t,m) for t,m,_ in a],[(64,32),(128,32),(128,64),(192,32)])
        y[64:]=15
        x[128:]*=-5
        self.assertEqual(a[:3],list(births(x,audit,y))[:3])

    def test_dyadic_eligibility(self):
        for start in range(180):
            for n in range(64,1025):
                m=32*(1<<((n//64).bit_length()-1))
                a=((start+m-1)//m)*m
                self.assertTrue(start<=a and a+m<=start+n and 2*m<=n<4*m)

    def test_masked_weights(self):
        rng=np.random.default_rng(261)
        for k in (16,17):
            x=rng.random((100,k+2))
            times=np.array([0]*k+[25,75])
            audit=rng.random(100)<.25
            s=plan(100,.25)
            a=tracker(x,times,audit,s)
            x[~audit,:]=np.nan
            x[:25,k]=np.nan
            x[:75,k+1]=np.nan
            b=tracker(x,times,audit,s)
            np.testing.assert_allclose(a,b)
            np.testing.assert_allclose(a.sum(1),1)
            self.assertTrue((a[:25,k:]==0).all() and (a[25,k]>0) and a[74,k+1]==0)
            self.assertAlmostEqual(a[25,k],s['gamma']/2)
            self.assertAlmostEqual(a[75,k+1],s['gamma']/4)

    def test_same_address_same_score(self):
        addr=np.array([[0,1,2,1],[2,2,0,2]])
        result=scores(addr,np.array([0,1]),np.array([[1,1,0],[0,0,1]]))
        np.testing.assert_array_equal(result[:,1],result[:,3])
        np.testing.assert_array_equal(result[0,:,2],[0,.5,1,.5])

    def test_no_future_influence(self):
        rng=np.random.default_rng(81)
        x=expand(rng.normal(size=(280,6)),degree=6)
        audit=np.arange(280)%2==0
        labels=rng.integers(0,16,audit.sum())
        scores0=rng.random((280,16,3))
        def history():
            return mix(x,audit,labels,scores0,plan(280,.25),281)[0],rolling(x,audit,labels)
        a,b=history()
        labels[96:]=1
        x[192:]=0
        scores0[192:]=0
        c,d=history()
        np.testing.assert_allclose(a[:192],c[:192])
        np.testing.assert_array_equal(b[:192],d[:192])

    def test_recover_hidden_product(self):
        rng=np.random.default_rng(488)
        z=rng.uniform(-1,1,(256,6))
        y=np.where(np.prod(z[:,[0,1,2,4]],axis=1)<=0,3,13)
        x=expand(z,6)
        self.assertEqual(x.shape,(256,63))
        np.testing.assert_array_equal(fit_rule(x,y).predict(x),y)
        self.assertGreater(np.mean(fit_rule(x[:,:21],y).predict(x[:,:21])!=y),.2)

    def test_margin_constants(self):
        q=.1
        self.assertGreater(1-(1-q)*np.exp(-.75)-q*np.exp(1.5),0)
        self.assertGreater((1-q)*np.log(1+.5/2)+q*np.log(1-.5),0)


if __name__=='__main__':
    unittest.main()
