"""Independent checks on primal and dual selective-risk calculations."""
import unittest

import numpy as np

from circuits import Law, sample
from planning import Belief
from frontier import frontier


class TestFrontier(unittest.TestCase):
    def test_randomization(self):
        # With no measurements, one public context is always correct and
        # the other has error .4. At delta=.1, answer 1/3 of the latter.
        joint = np.ones((2, 64, 2)) * np.array([[[1., 0.]], [[.6, .4]]]) / 64
        model = Belief(joint)
        result = frontier(model, model, budget=0)
        self.assertAlmostEqual(result['evaluated_risk'], .10)
        self.assertAlmostEqual(result['evaluated_coverage'], 2/3)
        self.assertAlmostEqual(result['upper'], 2/3)

    def test_monotone_and_dominating_pointwise(self):
        model = Belief(Law().joint(sample([9845], 10, set())))
        result = [frontier(model, model, b) for b in range(5)]
        for r in result:
            self.assertAlmostEqual(r['lower'], r['evaluated_coverage'])
            self.assertLessEqual(r['evaluated_risk'] or 0., .1+1e-10)
        self.assertTrue(np.all(np.diff([r['lower'] for r in result]) >= -1e-9))
        self.assertGreaterEqual(result[-1]['lower']+1e-9, model.bellman(True)[1].mean())
