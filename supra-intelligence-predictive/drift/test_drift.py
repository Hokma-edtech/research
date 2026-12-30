import unittest
from drift import distance, ROOT, read, F, gap, counts, coarse, bins, np, interval, fold, json

class RejectionTests(unittest.TestCase):
    def test_exact_witnesses(self):
        raw=json.loads((ROOT/'results.json').read_text())
        repos,data=read()
        for i,r in enumerate(raw['records']):
            rows=data[raw['models'][i//12]]
            train=repos!=raw['repositories'][i%12]
            z,u=bins(rows[train,1:],rows[~train,1:])
            a,b=counts(z,repos[train],16),np.bincount(u,minlength=16)
            self.assertTrue(all(0<=x<=1000000 for x in r['w']))
            self.assertEqual(gap(a,b,r['w']), F(r['gap']))
            self.assertGreater(F(r['gap']),0)
            self.assertLess(abs(r['d']-float(F(r['gap']))),1.1e-6)
            ac,bc=coarse(a),coarse(b)[0]
            if F(r['cgap'])>0:
                self.assertEqual(gap(ac,bc,r['cw']),F(r['cgap']))
                continue
            c=raw['coarse_passes'][str(i)]
            w={int(k):F(v) for k,v in c['weights'].items()}
            self.assertEqual(sum(w.values()),1)
            self.assertGreater(min(w.values()),0)
            for j in range(4):
                self.assertEqual(sum(v*F(int(ac[k,j]),int(ac[k].sum())) for k,v in w.items()),
                                 F(int(bc[j]),int(bc.sum())))
            q=counts(((z//8)*2+(z%4)//2)*2+rows[train,0].astype(int),repos[train],8)
            t=np.bincount(((u//8)*2+(u%4)//2)*2+rows[~train,0].astype(int),minlength=8)
            self.assertEqual(gap(q,t,c['w']),F(c['gap']))
            if F(c['gap'])<=0:
                mix=[F(float(m)).limit_denominator(10**9) for m in distance(q,t)[2]]
                self.assertEqual(sum(mix),1)
                self.assertGreaterEqual(min(mix),0)
                for j in range(8):
                    self.assertEqual(sum(v*F(int(row[j]),int(row.sum())) for v,row in zip(mix,q)),
                                     F(int(t[j]),int(t.sum())))

    def test_label_blind(self):
        repos, data=read()
        rows=next(iter(data.values()))
        altered=rows.copy()
        altered[repos==repos[0],0]=1-altered[repos==repos[0],0]
        a,b=[fold(m,repos,repos[0]) for m in (rows,altered)]
        for k in ('risk','w','d','accepted','coarse','gap'):
            self.assertEqual(a[k],b[k])
        self.assertEqual(a['errors']+b['errors'],a['accepted'])

    def test_one_bin(self):
        q=np.array([[[.2,.8]],[[.5,.5]]])
        np.testing.assert_allclose(interval(q,np.ones(1),.1,np.ones(1)),[.1,.6],atol=1e-8)
        self.assertIsNone(interval(q,np.ones(1),.1,np.zeros(1)))

