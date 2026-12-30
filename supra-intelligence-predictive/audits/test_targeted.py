import unittest
import itertools
from targeted import lower,decide
from shared import json,np,HERE,inputs,schedule,SIZES
from certificate import verify,system


class Adaptive(unittest.TestCase):
    def test_certificate(self):
        a,b,labels=system()
        w=json.loads((HERE/'certificate.json').read_text())
        self.assertEqual(w['labels'],[labels[i] for i in w['rows']])
        self.assertEqual(verify(a,b,w),w['proof'])

    def test_robust_to_all_unqueried(self):
        names,rank,y=inputs()
        inspected={}
        def reveal(i,j):
            self.assertNotIn((i,j),inspected)
            inspected[i,j]=int(y[i,j])
            return inspected[i,j]
        totals,traces=schedule(rank,reveal,SIZES,list(range(len(names))))
        self.assertEqual(totals,json.loads((HERE/'shared.json').read_text())['totals'])
        self.assertEqual(len(inspected),1263)
        for v in (0,1):
            modified=np.full_like(y,v)
            for pair,label in inspected.items():
                modified[pair]=label
            for i,records in enumerate(traces):
                for r in records:
                    flags=modified[i,rank[i]<r['n']]
                    self.assertEqual(bool(10*(flags==0).sum()<=len(flags)),r['passes'])

    def test_minimum_nested_exhaustive(self):
        # Exhaust a small threshold menu. Compute the number of decisive
        # observations directly by checking all submasks of each population.
        masks=np.arange(1<<10)
        counts=np.array([int(k).bit_count() for k in masks])
        for label in range(1<<10):
            ok=np.ones(len(masks),bool)
            for n in (4,10):
                prefix=(1<<n)-1
                flags=label&prefix
                if flags.bit_count()>=n-n//10:
                    ok &= counts[masks&flags]>=n-n//10
                else:
                    ok &= counts[masks&(prefix^flags)]>n//10
            for reverse in (False,True):
                trace,order=decide(list(range(10)),lambda j:label>>j&1,(4,10),reverse)
                self.assertEqual(lower(trace),int(counts[ok].min()))
                self.assertGreaterEqual(len(order),lower(trace))

    def test_shared_exhaustive(self):
        for y in itertools.product((0,1),repeat=6):
            rank=np.array([[0,1,2],[1,2,0]])
            table=np.array(y).reshape(2,3)
            _,traces=schedule(rank,lambda i,j:table[i,j],[1,3],[0,1])
            for i,rows in enumerate(traces):
                for r in rows:
                    self.assertEqual(r['passes'],bool(table[i,rank[i]<r['n']].all()))
