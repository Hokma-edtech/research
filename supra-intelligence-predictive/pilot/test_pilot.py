import json
import unittest
from math import prod
from itertools import combinations
from score import ROOT, score, read, numerator, OPTIONS


class PilotChecks(unittest.TestCase):
    def test_disjoint_labels(self):
        snapshot = json.loads((ROOT.parent/'language'/'facts.json').read_text())
        index = {r[1]: r for r in snapshot['rows'][-96:]}
        used = []
        for i,(num,year,*pair) in enumerate(read('evidence'),1):
            self.assertEqual(i,num)
            j = 2*snapshot['years'].index(year)
            for name,code,zone,jan,jul in pair:
                row = index[code]
                self.assertEqual([name,code,zone], row[:3])
                self.assertEqual([jan,jul], row[3][j:j+2])
                used.append(code)
        self.assertEqual(sorted(used), sorted(index))

    def test_budget_and_allocation(self):
        for i,row in enumerate(read('rates'),1):
            self.assertEqual(i,row[0])
            for a,b,c,d in row[1:]:
                self.assertTrue(15<=a<b<=99 and 15<=c<d<=99)
            for premium in combinations(range(4),2):
                choice = ''.join(str(i+1) for i in premium)
                self.assertIn(choice,OPTIONS)
                idx = [int(k in premium) for k in range(4)]
                self.assertEqual(4+sum(1+x for x in idx),10)
                by_state = [prod(row[k+1][idx[k]+z] for k in range(4)) for z in (0,2)]
                self.assertEqual(numerator(row,choice),sum(by_state))
            self.assertEqual(numerator(row,'123'),0)

    def test_replay(self):
        self.assertEqual(score(),json.loads((ROOT/'results.json').read_text()))
        self.assertEqual([len(x.split()) for x in
            json.loads((ROOT/'choices.json').read_text()).values()], [48]*3)
