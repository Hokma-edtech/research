import unittest

import numpy as np
from scipy.stats import binom

from circuits import Law
from frontier import frontier
from validation import choose, episodes, exact, freeze, setup, upper


class TestValidation(unittest.TestCase):
    def test_upper_tail(self):
        self.assertEqual(upper(0, 0), 1.)
        self.assertEqual(upper(7, 7), 1.)
        for e in (0, 3, 17):
            self.assertAlmostEqual(binom.cdf(e, 20, upper(e, 20, .001)), .001)

    def test_eligible_or_abstain(self):
        cases = [dict(accepted=0, risk_upper=1.), dict(accepted=9, risk_upper=.11)]
        self.assertIsNone(choose(cases))
        cases += [dict(accepted=7, risk_upper=.08), dict(accepted=8, risk_upper=.10)]
        self.assertEqual(choose(cases), 3)

    def test_frozen_policy_agrees_with_frontier(self):
        data, model = setup()
        policy = freeze(model, .09)
        actual = exact(policy, Law().joint(data))
        omitted = exact(policy, Law(omitted=.30).joint(data))
        self.assertAlmostEqual(actual['coverage'], omitted['coverage'])
        self.assertAlmostEqual(omitted['risk'], .30 + .40*actual['risk'])
        fitted = exact(policy, self._fitted_joint(model))
        self.assertAlmostEqual(fitted['coverage'], frontier(model, model, delta=.09)['lower'])
        self.assertAlmostEqual(fitted['risk'], .09)

    @staticmethod
    def _fitted_joint(model):
        # Replay the fixed fit rather than recover a joint from partial histories.
        from circuits import sample, fit_premises
        data, _ = setup()
        return fit_premises(sample([38001], 128, set())).joint(data)

    def test_rows_reproducible(self):
        data, _ = setup()
        first = np.array(episodes('ordinary', 100, data))
        second = np.array(episodes('ordinary', 100, data))
        np.testing.assert_array_equal(first, second)
