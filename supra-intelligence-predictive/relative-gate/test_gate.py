import itertools, math, unittest
import numpy as np
from gate import information, radius, relative_stop, absolute_stop, tracking_step, schedule, gate_rates
from study_gate import rare_features, PRIOR, fit, predictions, best_one, simulate
from monitor import alarm


class TestGate(unittest.TestCase):
    def test_radius_and_chord(self):
        for u in (.0001,.03,.15,.5,.9,.999):
            self.assertAlmostEqual(radius(information(u)),u,places=11)
            h=math.atanh(u)
            self.assertAlmostEqual(h*u-math.log(math.cosh(h)),information(u))
            grid=np.linspace(-1,1,2001)
            self.assertGreaterEqual((np.log1p(grid*u)-grid*h+np.log(np.cosh(h))).min(),-1e-12)
        self.assertEqual(radius(math.log(2)),1.)

    def test_enumerated_audits_and_null(self):
        T,p,alpha=9,.65,.25
        gap=np.array(list(itertools.product([-1,0,1],repeat=T)),dtype=float)
        count=(gap!=0).sum(1)
        probability=(p/2)**count*(1-p)**(T-count)
        stop=relative_stop(gap,p,alpha)
        self.assertAlmostEqual(probability.sum(),1.)
        self.assertLessEqual(probability[stop<=T].sum(),alpha)
        self.assertGreater(probability[stop<=T].sum(),0.)
        u=gate_rates(T,p,alpha)[0]
        h=np.arctanh(u)
        before=np.arange(T)[None,:]<stop[:,None]
        gate_paid=(before*gap).sum(axis=1)
        bound=(np.log(2/alpha)+(before & (gap!=0)).sum(axis=1)*np.log(np.cosh(h)))/h+1
        self.assertTrue(np.all(gate_paid<=bound+1e-12))
        data=gap.copy()
        data[:,5:]=1
        self.assertTrue(np.array_equal(stop<=5,relative_stop(data,p,alpha)<=5))

    def test_absolute_reference(self):
        rng=np.random.default_rng(53)
        hits=rng.random((200,200))<rng.uniform(0,.2,(200,1))
        np.testing.assert_array_equal(absolute_stop(hits,.25),alarm(hits,.0125))

    def test_lower_bound_instance(self):
        f,q,b=rare_features(fit(17),np.array([False,True]))
        for theta in (np.zeros((2,5)),np.tile([.3,.2,0.,0.,0.],(2,1))):
            pred=predictions(f,q,b,theta)
            np.testing.assert_array_equal(pred[:,0],[511,255])
            np.testing.assert_array_equal(pred[:,-1],[511,511])

    def test_audited_tracking_pathwise(self):
        rng=np.random.default_rng(78)
        n,T=50,120
        a=rng.random((n,T))<.25
        losses=rng.random((n,T,17))
        gamma,eta,D=schedule(T,.25,PRIOR)
        w=np.tile(PRIOR,(n,1))
        g=np.zeros_like(a,dtype=float)
        for t in range(T):
            g[:,t]=(w*losses[:,t]).sum(1)
            observed=np.where(a[:,t,None],losses[:,t],np.nan)
            w=tracking_step(w,observed,a[:,t],PRIOR,gamma,eta)
            np.testing.assert_allclose(w.sum(1),1.)
        audited=losses*a[:,:,None]
        self.assertTrue(np.all((g*a).sum(1)-best_one(audited)<=D/eta+eta*a.sum(1)/8))
        self.assertTrue(np.isfinite(w).all())

    def test_signed_example(self):
        loss=np.ones((1,90,17))
        loss[0,:30,0]=loss[0,60:,0]=loss[0,30:60,1]=0
        self.assertEqual(best_one(loss)[0],30.)
        self.assertEqual(loss.min(axis=2).sum(),0.)

    def test_two_limits(self):
        self.assertTrue(np.all(relative_stop(np.zeros((2,5)),.01)==6))
        for fraction in (.01,.4,.9,.999):
            for u in (.01,.5,.85,1.):
                self.assertLessEqual(information(fraction*u),fraction*information(u)+1e-12)
        row=simulate(50,'subthreshold',723,n=8)
        self.assertEqual(row['best_mean'],0.)


if __name__=='__main__':
    unittest.main()
