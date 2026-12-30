import json
from pathlib import Path
import tempfile
import unittest
import numpy as np
from facts import YEARS, TRAIN, DEV, TEST, ROOT, load
from model import External, ROUTES, Tiny, answer_prompt, encode
from study import Tools, gold, plan, coverage, training


class ControlledQA(unittest.TestCase):
    def setUp(self):
        self.rows = load()
        self.tools = Tools(self.rows[120:])
        self.name, self.code, self.zone, self.offsets = self.rows[120]
        self.q = self.tools.start(self.name, TEST[0], 'same', [95,80,10,90])

    def test_split_and_mapping(self):
        self.assertEqual(len(self.rows), 216)
        for i in range(3):
            self.assertEqual(len({r[i] for r in self.rows}), 216)
        self.assertEqual(len(set(TRAIN+DEV+TEST)), len(YEARS))
        self.assertTrue(all(len(r[3]) == 2*len(YEARS) for r in self.rows))

    def test_plan_and_cost(self):
        self.assertEqual(plan(self.q['availability_percent']), 'SP')
        for r in ROUTES:
            values, calls, cost = self.tools.fetch(self.q, r, [True]*4)
            self.assertEqual(calls, 4)
            self.assertLessEqual(cost, 5)
            self.assertEqual(values, self.offsets[10:12])
            missing, _, _ = self.tools.fetch(self.q, r, [True,True,False,False])
            self.assertIsNone(missing)
        with self.assertRaises(ValueError):
            self.tools.fetch(self.q, 'PP', [True]*4)

    def test_maximum(self):
        for p in np.random.default_rng(1).integers(101, size=(100,4)):
            self.assertAlmostEqual(coverage(p,plan(p)),
                                   max(p[0]*p[2],p[1]*p[2],p[0]*p[3])/10000)

    def test_no_identity_or_label_input(self):
        self.assertNotIn('minutes', self.q)
        self.assertNotIn('label', self.q)
        self.assertEqual(encode(self.q), encode({**self.q, 'region':'elsewhere', 'year':1817}))
        self.assertNotEqual(gold([0,30], 'same'), gold([0,30], 'different'))
        model = Tiny(5).train(training(self.rows[:2]), steps=2)
        self.assertIn(model.next_token(self.q), ROUTES)
        self.assertIn(model.next_token(answer_prompt(self.q,'SS',[0,0])), ['YES','NO'])

    def test_json_lines(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as d:
            f = Path(d)/'mock'
            f.write_text('#!/usr/bin/env python3\nimport json,sys\n'
                         'for line in sys.stdin:\n'
                         ' q=json.loads(line)\n'
                         ' print(json.dumps({"token":q["choices"][0],"input_tokens":3}),flush=True)\n')
            f.chmod(0o700)
            engine = External(str(f))
            try:
                self.assertEqual(engine.next_token(self.q), 'SS')
                self.assertEqual(engine.next_token(answer_prompt(self.q,'SS',[0,0])), 'NO')
                self.assertEqual(engine.usage['input_tokens'], 6)
            finally:
                engine.close()

    def test_result_accounting(self):
        report = json.loads((ROOT/'results.json').read_text())
        primary = report['primary']
        self.assertAlmostEqual(np.mean(list(primary['deltas_by_code'].values())),
                               primary['planned_minus_native'])
        self.assertEqual(len(primary['deltas_by_code']), 96)
        self.assertTrue(all(record['released_on_omission']==0 for record in report['seeds']))
        integrity = json.loads((ROOT/'integrity.json').read_text())
        for label in integrity:
            for values in integrity[label]['counts']:
                self.assertEqual(values['reader']['total'], 768)
                self.assertLessEqual(values['keyed_agree']['released'], values['agree']['released'])

