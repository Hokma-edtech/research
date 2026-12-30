"""A hidden evaluator, discrete probes and held-out predictions."""
from collections import Counter
from math import comb
from pathlib import Path
import json
from itertools import product
import numpy as np
from scipy.stats import binom
from sklearn.tree import DecisionTreeClassifier
from recover import Reconstruction, Incompatible, associative, bound, shapes, evaluate

ROOT=Path(__file__).parent
KINDS=('symmetric','ordered','independent','addition','first')


def gate(rng,q,kind):
    i,j=np.indices((q,q))
    if kind=='addition':
        return (i+j)%q
    if kind=='first':
        return np.where(i>0,i,j)
    while True:
        h=rng.integers(q,size=(q,q))
        h[:,0]=h[0,:]=np.arange(q)
        if kind=='independent':
            return h
        if kind=='symmetric':
            h=np.where(i<j,h.T,h)
        if np.array_equal(h,h.T)==(kind=='symmetric') and not associative(h):
            return h


def world(seed,n,kind,q=4):
    rng=np.random.default_rng(seed)
    maps=np.array([rng.permutation(q) for _ in range(n)])
    ref=tuple(map(int,np.argmin(maps,axis=1)))
    out=rng.permutation(q)
    common=gate(rng,q,kind)
    blocks=list(range(n))
    while len(blocks)>1:
        l=blocks.pop(rng.integers(len(blocks)))
        r=blocks.pop(rng.integers(len(blocks)))
        blocks.append((l,r,gate(rng,q,kind) if kind=='independent' else common))
    tree=blocks[0]
    def value(node,x):
        if isinstance(node,int):
            return maps[node,x[node]]
        return node[2][value(node[0],x),value(node[1],x)]
    def query(x):
        return int(out[value(tree,x)])
    def batch(x):
        return out[evaluate(tree,maps,x)]
    return ref,tree,query,batch


def repeat_count(n,q):
    r=1
    while binom.sf(r//2,r,.05)*bound(n,q)>.05:
        r+=2
    return r


def noisy(seed,n,q,ref,tree,query,r):
    rng=np.random.default_rng(seed+1000000*r)
    calls=0
    def vote(x):
        nonlocal calls
        y=query(x)
        errors=int(rng.binomial(r,.05))
        calls+=r
        if errors<=r//2:
            return y
        alternatives=(y+rng.integers(1,q,size=errors))%q
        counts=np.bincount(alternatives,minlength=q)
        counts[y]+=r-errors
        return int(np.argmax(counts))
    try:
        a=Reconstruction(ref,q,vote)
        exact=(shapes(a.tree)==shapes(tree) and
               all(query(x)==y for x,y in a.log.items()))
        return ['exact' if exact else 'other',calls]
    except Incompatible:
        return ['rejected',calls]


def test_set(n,q,seed,log):
    if n==6:
        return np.array([x for x in product(range(q),repeat=n) if x not in log])
    rng=np.random.default_rng(seed+810000)
    data=[]
    while len(data)<4096:
        x=tuple(map(int,rng.integers(q,size=n)))
        if x not in log:
            data.append(x)
    return np.array(data)


def trial(seed,n,kind):
    q=4
    ref,tree,query,batch=world(seed,n,kind,q)
    a=Reconstruction(ref,q,query)
    pair=Reconstruction(ref,q,query,use_triples=False)
    assert len(a.log)<=bound(n,q)
    x=test_set(n,q,seed,a.log)
    y=batch(x)
    row=dict(seed=seed,queries=len(a.log),triples=a.comparisons,shapes=a.count,
             exact=shapes(a.tree)==shapes(tree),pair_exact=shapes(pair.tree)==shapes(tree),
             tested=len(y),errors=int((a.predict(x)!=y).sum()),
             pair_errors=int((pair.predict(x)!=y).sum()))
    if n<=12:
        def hot(z):
            return np.eye(q,dtype='int8')[z].reshape(len(z),-1)
        fitted=DecisionTreeClassifier(random_state=seed).fit(hot(np.array(list(a.log))),
                                                            list(a.log.values()))
        row['cart_errors']=int((fitted.predict(hot(x))!=y).sum())
    if n==12 and kind=='symmetric':
        for r in (1,repeat_count(n,q)):
            row['votes_'+str(r)]=noisy(seed,n,q,ref,tree,query,r)
    return row


if __name__=='__main__':
    for n,start,size in [(12,862001,32),(6,863001,8),(16,864001,4),
                         (32,864001,4),(64,864001,4)]:
        data={}
        for kind in (KINDS if n<=12 else KINDS[:1]):
            rows=[trial(s,n,kind) for s in range(start,start+size)]
            data[kind]=rows
            print(n,kind,sum(t['exact'] for t in rows),sum(t['pair_exact'] for t in rows),
                  sum(t['tested'] for t in rows),np.mean([t['queries'] for t in rows]),
                  [sum(t.get(k,0) for t in rows) for k in ('errors','pair_errors','cart_errors')],
                  rows[0]['shapes'],flush=True)
            for k in rows[0]:
                if k.startswith('votes_'):
                    print(k,Counter(t[k][0] for t in rows),np.mean([t[k][1] for t in rows]))
        (ROOT/f'worlds{n}.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
