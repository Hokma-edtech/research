import itertools
import unittest
import numpy as np
from study import gain, mass, evaluate, calibrate, POLICIES


class Tests(unittest.TestCase):
    def test_information(self):
        rng = np.random.default_rng(0)
        d = 4
        addresses = ((np.arange(2**d)[:,None] >> np.arange(d)) & 1)
        for _ in range(20):
            q = rng.random(d)
            q[0] = rng.integers(2)
            table = rng.integers(2,size=2**d)
            w = np.prod(np.where(addresses,q,1-q),axis=1)
            np.testing.assert_allclose(w,mass(q[None])[0])
            actual = gain(q[None],table[None],addresses)[0]
            for j in range(d):
                joint = np.zeros((2,2))
                np.add.at(joint,(addresses[:,j],table),w)
                prod = np.outer(joint.sum(1),joint.sum(0))
                good = joint>0
                target = (joint[good]*np.log(joint[good]/prod[good])).sum()
                self.assertAlmostEqual(actual[j],target,places=11)

    def test_optimum(self):
        rng = np.random.default_rng(7)
        for d in range(2,8):
            q = rng.random(d)
            m = np.maximum(q,1-q)
            for b in range(d+1):
                best = max(np.prod(m[list(s)]) for s in itertools.combinations(range(d),d-b))
                result = evaluate('entropy',q[None],q[None],np.zeros((1,d),int),
                                  np.zeros((1,2**d)),b,rng)
                self.assertAlmostEqual(result[0,1],best)

    def test_all_queries(self):
        rng = np.random.default_rng(2)
        q = rng.random((20,4))
        bits = rng.integers(2,size=q.shape)
        table = rng.integers(2,size=(20,16))
        for policy in POLICIES[1:]:
            a = evaluate(policy,q,q,bits,table,4,rng)
            np.testing.assert_allclose(a[:,[0,1,2,3,5]],1)
            np.testing.assert_allclose(a[:,4],0)

    def test_calibration(self):
        self.assertIsNone(calibrate(np.zeros((500,2)),420)[1])
        self.assertEqual(calibrate(np.ones((500,2)),420)[0],500)
        self.assertIsNone(calibrate(np.ones((10,2)),420)[1])
