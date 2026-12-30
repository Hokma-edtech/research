"""Exploratory chain-specific learner with hidden signed variables and gate types."""
from pathlib import Path
import json
from itertools import product
import numpy as np
from collapse import apply,node
from study import draw_tree


def chain(x,y):
    if x.shape[1]<2:
        raise ValueError('need at least two leaves')
    remain=list(range(x.shape[1]))
    prefix=[]
    while len(remain)>2:
        n=y.size
        s=int(y.sum())
        m=x.sum(axis=0)
        z=x[y>0].sum(axis=0)
        rates=[]
        for j in remain:
            for b,count,k in [(0,n-m[j],s-z[j]),(1,m[j],z[j])]:
                p=k/count if count else .5
                rates.append((min(p,1-p),j,b,int(p>.5)))
        _,j,b,g=min(rates)
        prefix.append(('or' if g else 'and',j+1 if b==g else -(j+1)))
        remain.remove(j)
        keep=x[:,j]!=b
        x,y=x[keep],y[keep]
    i,j=[v+1 for v in remain]
    options=[node(op,i*a,j*b) for a,b,op in product((-1,1),(-1,1),('and','or'))]
    fitted=min(options,key=lambda t:int((apply(t,x)!=y).sum()))
    for op,leaf in reversed(prefix):
        fitted=node(op,leaf,fitted)
    return fitted


def trial(seed,d,n):
    rng,rows,noise,test=map(np.random.default_rng,np.random.SeedSequence(seed).spawn(4))
    truth,_=draw_tree(rng,d,d-1,True)
    x=rows.integers(2,size=(n,d),dtype=np.int8)
    xt=test.integers(2,size=(8192,d),dtype=np.int8)
    y=apply(truth,x)^(noise.random(n)<.05)
    tree=chain(x,y)
    return [seed,int(tree==truth),int((apply(tree,xt)!=apply(truth,xt)).sum())]


if __name__=='__main__':
    out=[]
    for d,n,seed,count in [(16,32768,828001,8),(16,32768,830001,24),
                            (16,262144,831001,24),(16,1048576,832001,16),
                            (12,16384,833001,24),(8,1024,834001,24)]:
        items=[trial(s,d,n) for s in range(seed,seed+count)]
        out.append(dict(d=d,n=n,rows=items,exact=sum(v[1] for v in items),
                        error=sum(v[2] for v in items)/(8192*count)))
        print(d,n,seed,out[-1]['exact'],out[-1]['error'],flush=True)
    Path(__file__).with_name('chains.json').write_text(json.dumps(out,indent=2)+'\n')
