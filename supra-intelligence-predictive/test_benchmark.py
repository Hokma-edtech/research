import itertools
import unittest
import numpy as np
from benchmark import truth, posterior, values_and_reach, certificate, epig, run_episode


class PredictiveCertificateTests(unittest.TestCase):
    def test_exhaustive_marginals_witness_and_information_gain(self):
        rng = np.random.default_rng(42)
        d = 2
        n = 2**(d+1)-1
        worlds = np.array(list(itertools.product([0, 1], repeat=n)))
        targets = np.array([truth(w,d) for w in worlds])
        for noise in (0., .1, .25):
            for _ in range(20):
                signed = rng.integers(-3,4,size=n)
                q = posterior(signed,noise)
                mass = np.prod(np.where(worlds,q,1-q),axis=1)
                expected = float(mass @ targets)
                p = float(values_and_reach(q,d)[0][0])
                self.assertAlmostEqual(p,expected,places=13)
                _, bit, lower = certificate(q,d)
                self.assertLessEqual(lower, (expected if bit else 1-expected)+1e-13)
                def H(x):
                    return -sum(v*np.log(v) for v in [x,1-x] if v>0)
                gain = epig(q,d,noise)
                for i in range(n):
                    likelihood = np.where(worlds[:,i],1-noise,noise)
                    s = float(mass @ likelihood)
                    after = 0.
                    for l in (likelihood,1-likelihood):
                        m = mass*l
                        weight = m.sum()
                        if weight > 0:
                            after += weight*H(np.clip(m @ targets/weight,0,1))
                    self.assertAlmostEqual(float(gain[i]),H(np.clip(expected,0,1))-after,places=11)

    def test_noiseless_certificate_all_worlds(self):
        d = 2
        rng = np.random.default_rng(23)
        for w in itertools.product([0,1],repeat=7):
            answer, brier, cert, wrong, calls, *_ = run_episode(np.array(w),d,d+1,"certificate",rng)
            self.assertTrue(answer and cert and not wrong)
            self.assertEqual(calls,d+1)
            self.assertEqual(brier,0.)

    def test_robust_witness_monotone(self):
        rng = np.random.default_rng(81)
        for _ in range(100):
            signed = rng.integers(-5,6,size=15)
            path,bit,lower = certificate(posterior(signed,.2),3)
            p = posterior(signed,.05)
            other_path,other_bit,exact = certificate(p,3)
            self.assertEqual(path,other_path)
            self.assertEqual(bit,other_bit)
            self.assertLessEqual(lower,exact+1e-14)


if __name__ == "__main__":
    unittest.main()
