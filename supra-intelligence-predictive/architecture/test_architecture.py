import json
import unittest
from itertools import product, combinations, permutations
from collections import Counter
from math import comb
import numpy as np
from recover import (Reconstruction, Incompatible, bound, fixed_design, fixed_size,
                     nonadaptive, shapes, build)
from study import ROOT, world, KINDS, repeat_count


def discrepancies(h):
    return {v for v in product(range(1,len(h)),repeat=3)
            for a,b,c in [v] if h[h[a,b],c]!=h[a,h[b,c]]}


def trees(ids):
    if len(ids)==1:
        yield ids[0]
        return
    # One unordered split per subset containing the smallest element.
    for size in range(len(ids)-1):
        for more in combinations(ids[1:],size):
            a=(ids[0],*more)
            b=tuple(i for i in ids if i not in a)
            for l in trees(a):
                for r in trees(b):
                    yield (l,r)


class Architecture(unittest.TestCase):
    def test_ternary_obstruction(self):
        counts=Counter()
        missing=set()
        for v in product(range(3),repeat=4):
            h=np.array([[0,1,2],[1,*v[:2]],[2,*v[2:]]])
            s=discrepancies(h)
            counts[len(s)]+=1
            if s:
                self.assertGreaterEqual(len(s),2)
                if len(s)==2:
                    a,b=s
                    self.assertLess(sum(i!=j for i,j in zip(a,b)),3)
            if v in ((2,2,1,2),(2,1,1,0)):
                for order in permutations(range(3)):
                    for flips in product(range(2),repeat=3):
                        missing.add(frozenset(tuple(3-w[i] if f else w[i]
                                                    for i,f in zip(order,flips)) for w in s))
        self.assertEqual(counts,{0:11,2:14,3:8,4:18,5:12,6:12,7:4,8:2})
        self.assertEqual(len(missing),24)
        for nonref in combinations(product((1,2),repeat=3),3):
            self.assertTrue(any(x.issubset(nonref) for x in missing))

    def test_singletons(self):
        for q in range(4,9):
            h=np.full((q,q),3)
            h[0,:]=h[:,0]=np.arange(q)
            h[1:4,1:4]=[[1,3,3],[1,2,3],[3,3,3]]
            self.assertEqual(discrepancies(h),{(1,2,1)})

    def test_insertion(self):
        count=0
        for t in trees(tuple(range(6))):
            a=shapes(t)
            def triple(i,j,k):
                for group in sorted(a,key=len):
                    z={i,j,k}-group
                    if len(z)==1:
                        return next(iter(z))
                raise AssertionError
            self.assertEqual(a,shapes(build(6,triple)))
            count+=1
        self.assertEqual(count,945)

    def test_controlled_worlds(self):
        for q in range(2,6):
            for kind in KINDS if q>2 else ('addition','independent','first'):
                ref,t,read,batch=world(50+q,5,kind,q)
                x=np.array(list(product(range(q),repeat=5)))
                for a in (Reconstruction(ref,q,read),Reconstruction(ref,q,read,compact=True),
                          nonadaptive(ref,q,read)):
                    np.testing.assert_array_equal(a.predict(x),batch(x))
                    self.assertLessEqual(len(a.log),bound(5,q))
                    if a.count==1:
                        self.assertEqual(shapes(a.tree),shapes(t))
                self.assertEqual(len(set(fixed_design(ref,q))),fixed_size(5,q))

    def test_unknown_reference_condition(self):
        with self.assertRaises(Incompatible):
            Reconstruction([0]*5,3,lambda x:0)

    def test_invisible_change(self):
        ref,t,read,_=world(211,7,'independent')
        exceptional=tuple((i+1)%4 for i in ref)
        def changed(x):
            return (read(x)+(x==exceptional))%4
        a=Reconstruction(ref,4,read)
        b=Reconstruction(ref,4,changed)
        self.assertEqual(a.log,b.log)
        self.assertNotEqual(b.predict([exceptional])[0],changed(exceptional))

    def test_archive(self):
        for n in (6,12,16,32,64):
            items=json.loads((ROOT/f'worlds{n}.json').read_text())
            for kind,rows in items.items():
                for r in rows:
                    self.assertEqual(r['errors'],0)
                    self.assertLessEqual(r['queries'],bound(n,4))
                    if n==6:
                        self.assertEqual(r['tested']+r['queries'],4**6)
                    if kind in ('symmetric','ordered'):
                        self.assertTrue(r['exact'])
                        self.assertEqual(r['shapes'],1)
                    if kind=='first':
                        self.assertEqual(r['shapes'],comb(2*n-2,n-1)//n)
        self.assertEqual(repeat_count(12,4),9)
