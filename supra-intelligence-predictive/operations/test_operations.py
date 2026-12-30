"""Deterministic checks of orientation, symmetry, noise handling and transfer."""
import json
import unittest
import numpy as np
from experiment import world, Queries, ROOT, BOUND, GRID, threshold, error, disconnected
from infer import (R, N, EDGES, TASKS, TEST, CUTS, LAYOUT, ROWS, Uncertain,
                   infer, repair_plan, alignments, distinguishing, Program)
from persistent import robust, bound, witness_margin


class Tests(unittest.TestCase):
    def test_layout_inverses(self):
        for c in CUTS:
            x,y = ROWS[c]
            np.testing.assert_array_equal(LAYOUT[c][x,y], GRID)
        self.assertEqual(len(TEST),4)
        self.assertEqual(BOUND,27664)

    def test_heldout_and_cache(self):
        truth = world(760001)
        book = Queries(truth,1,'cycle')
        with self.assertRaises(ValueError):
            book.ask(TEST[0],GRID[:5])
        model = infer(book,EDGES,780001)
        self.assertEqual(model.cut,truth.cut)
        self.assertEqual(error(model,truth),0)
        self.assertEqual(book.calls,book.distinct)
        self.assertLessEqual(book.calls,BOUND)
        before = book.calls
        model.check(book)
        self.assertEqual(book.calls,before)
        book.ask(EDGES[0],np.flatnonzero(book.cache[EDGES[0]] >= 0))
        self.assertEqual(book.calls,before)

    def test_no_hidden_task_duplicates(self):
        for rigid in (False,True):
            for seed in range(760001,760033):
                truth = world(seed,rigid)
                tables = {np.packbits(truth.predict(e,GRID)).tobytes() for e in TASKS}
                self.assertEqual(len(tables),9)

    def test_saved_example(self):
        obj=json.loads((ROOT/'example.json').read_text())
        def read(k):
            return {int(i):np.array(h).ravel() for i,h in obj[k].items()}
        model = Program(obj['cut'],read('left'),read('right'),np.array(obj['top']))
        self.assertEqual(error(model,world(760001)),0.)

    def test_symmetry_and_bridge_depth(self):
        h = world(760001).top
        transforms, depth, plan = repair_plan(h,h)
        self.assertEqual((len(transforms),depth),(8,3))
        for idx, (_, p) in enumerate(transforms):
            possible = h[:,p].ravel()
            node = plan
            while not isinstance(node,int):
                node = node[1+possible[node[0]]]
            self.assertEqual(node,idx)
        average = np.mean([h[:,p] for _,p in transforms],axis=0)
        np.testing.assert_allclose(average,.5)
        for rigid, expected in [(False,3),(True,0)]:
            record = disconnected(760001,rigid)
            self.assertEqual(record['extra'],expected)
            self.assertEqual(record['error'],0.)
        self.assertEqual(len(alignments(world(760001,True).top,world(760001,True).top)),1)

    def test_ambiguity_and_alias(self):
        with self.assertRaises(Uncertain):
            distinguishing(np.zeros((R,R),dtype=int))
        trivial = world(760001)
        trivial.top[:] = 0
        with self.assertRaises(Uncertain):
            infer(Queries(trivial,10,'cycle'),EDGES,11)

    def test_noise_bound(self):
        self.assertEqual([threshold(q) for q in (.03,.1)],[4,7])
        for q in (.03,.1):
            self.assertLess(BOUND*(q/(1-q))**threshold(q),.05)
        self.assertLess(bound(),.000326)
        truth = world(770001)
        self.assertTrue(witness_margin(truth))
        book = Queries(truth,810001,'persistent03')
        book.h=1
        model = robust(book,790001)
        self.assertEqual(book.calls,book.distinct)
        self.assertEqual(error(model,truth),0.)
        self.assertLessEqual(book.calls,98304)

