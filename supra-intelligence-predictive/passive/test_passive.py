import json
from itertools import product,permutations
import unittest
import numpy as np
from collapse import Stats,apply,node,recover
from study import ROOT,summary,run
from peel import chain,trial


def cube(d):
    return np.array(list(product((0,1),repeat=d)),dtype=np.int8)


class Passive(unittest.TestCase):
    def test_cell_table(self):
        # Non-byte-aligned rows, including empty cells.
        rng=np.random.default_rng(7)
        x=rng.integers(2,size=(37,7),dtype=np.int8)
        x[:,0]=0
        y=rng.integers(2,size=37,dtype=np.int8)
        s=Stats(x,y)
        for i,j in permutations(range(7),2):
            a,b=[apply(s.trees[k],x) for k in (i,j)]
            values=[]
            for u,v in ((0,0),(1,0),(0,1),(1,1)):
                z=y[(a==u)&(b==v)]
                values.append(z.mean() if len(z) else .5)
            np.testing.assert_allclose(values,s.cells(i,j))

    def test_complete_three_variable(self):
        x=cube(3)
        for signs in product((-1,1),repeat=3):
            for i,j,k in permutations(np.arange(1,4)*signs):
                for a,b in [('or','and'),('and','or')]:
                    truth=node(a,int(i),node(b,int(j),int(k)))
                    y=apply(truth,x)
                    self.assertEqual(recover(x,y),truth)
                    self.assertEqual(chain(x,y),truth)

    def test_product_class_noise(self):
        # Full weighted cube with P(X_i=1)=2/3. The ten replications
        # give class-dependent error rates exactly 0.1 and 0.2.
        x=cube(5)
        x=np.repeat(x,2**x.sum(1),axis=0)
        tree=node('or',node('and',1,-2),node('and',-3,node('or',4,-5)))
        f=apply(tree,x)
        y=np.concatenate([f^(j<1+f) for j in range(10)])
        self.assertEqual(recover(np.tile(x,(10,1)),y),tree)

    def test_hard_pair(self):
        for d in range(3,11):
            x=cube(d)
            a=node('and',1,node('or',2,3))
            b=node('and',2,node('or',1,3))
            for j in range(4,d+1):
                op='or' if j%2==0 else 'and'
                a,b=node(op,j,a),node(op,j,b)
            y=apply(a,x)
            self.assertEqual(int((y!=apply(b,x)).sum()),2)
            self.assertEqual(chain(x,y),a)

    def test_archive(self):
        data=json.loads((ROOT/'results.json').read_text())
        for case,row in data.items():
            self.assertEqual(summary(row['rows']),row['summary'])
            self.assertEqual(len(row['rows']),row['design'][-1])
        row=run(('small',827001))
        for m,vals in row['methods'].items():
            self.assertEqual(vals['error'],data['small']['rows'][0]['methods'][m]['error'])
        for row in json.loads((ROOT/'chains.json').read_text()):
            self.assertEqual(row['exact'],sum(x[1] for x in row['rows']))
            self.assertEqual(row['error'],sum(x[2] for x in row['rows'])/(8192*len(row['rows'])))
        entry=json.loads((ROOT/'chains.json').read_text())[0]
        self.assertEqual(trial(828001,16,32768),entry['rows'][0])

    def test_parity_failure(self):
        x=cube(8)
        y=np.bitwise_xor.reduce(x,axis=1)
        self.assertEqual(Stats(x,y).cells(0,1),(.5,)*4)
        self.assertFalse(np.array_equal(apply(recover(x,y),x),y))

