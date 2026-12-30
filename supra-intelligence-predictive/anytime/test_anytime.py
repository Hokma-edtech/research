import json
import unittest
from pathlib import Path
import numpy as np
from track import Tracker, expert
from demo import one


class Tracking(unittest.TestCase):
    def test_wake(self):
        t=Tracker()
        self.assertEqual(t.forecast(),(0.,0.))
        t.observe(1)
        np.testing.assert_equal(t.models[1:],expert(1))
        self.assertEqual(list(t.wealth),[1.])
        self.assertGreater(t.forecast()[0],0.)
        self.assertEqual(t.forecast()[1],0.)

    def test_conservation(self):
        t=Tracker()
        for i in range(1,257):
            t.observe(i%2)
            self.assertAlmostEqual(t.models[:,3].sum()+.5/t.next,1.)
            self.assertTrue(np.all(t.models[:,3]>=0))
            self.assertAlmostEqual(t.priors.sum()+1/(len(t.priors)+1),1.)
            self.assertEqual(len(t.wealth),i.bit_length())
        self.assertFalse(t.open)

    def test_release(self):
        t=Tracker()
        for i in range(100):
            if t.open:
                break
            self.assertEqual(t.forecast()[1],0.)
            t.observe(1)
        self.assertTrue(t.open)
        self.assertGreaterEqual(t.priors@t.wealth+1/(len(t.wealth)+1),1/t.alpha)
        self.assertEqual(t.forecast()[0],t.forecast()[1])
        for i in range(200):
            t.observe(0)
        self.assertTrue(t.open)
        self.assertLess(t.forecast()[1],.1)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            Tracker(alpha=0)
        with self.assertRaises(ValueError):
            Tracker().observe(3)

    def test_replay(self):
        rows=json.loads(Path(__file__).with_name("demo.json").read_text())['experiments']
        for case in rows:
            np.testing.assert_allclose(np.mean([v[2:] for v in case['raw']],0),case['mean'])
            self.assertEqual(sum(v[1] is not None for v in case['raw']),case['alarms'])
        r=rows[1]
        np.testing.assert_allclose(one((r['seed'],(r['switches'],r['p'],r['q']))),r['raw'][0])
