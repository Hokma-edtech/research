"""Passive architecture experiment on disjoint simulated test rows."""
import json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from time import process_time
import numpy as np
from scipy.stats import t
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.tree import DecisionTreeClassifier
from collapse import apply,node,recover,static

DESIGN={
    'primary':(24,5,32768,825001,24),
    'large':(48,6,131072,826001,8),
    'small':(24,5,2048,827001,8),
    'chain':(16,15,32768,828001,8),
    'parity':(12,0,32768,829001,8)
}
ROOT=Path(__file__).resolve().parent


def draw_tree(rng,d,h,chain=False):
    paths=['']
    while len(paths)<d:
        p=paths[-1] if chain else str(rng.choice([p for p in paths if len(p)<h]))
        paths.remove(p)
        paths.extend([p+'0',p+'1'])
    inputs=rng.permutation(np.arange(1,d+1))*rng.choice([-1,1],d)
    leaf=dict(zip(paths,map(int,inputs)))
    root=int(rng.integers(2))
    def grow(p):
        if p in leaf:
            return leaf[p]
        return node(('and','or')[(root+len(p))%2],grow(p+'0'),grow(p+'1'))
    return grow(''),max(map(len,paths))


def run(args):
    case,seed=args
    d,h,n,first,reps=DESIGN[case]
    structure,design,noise,test=map(np.random.default_rng,np.random.SeedSequence(seed).spawn(4))
    x=design.integers(2,size=(n,d),dtype=np.int8)
    xt=test.integers(2,size=(8192,d),dtype=np.int8)
    if case=='parity':
        ideal,clean=np.bitwise_xor.reduce(x,axis=1),np.bitwise_xor.reduce(xt,axis=1)
        truth,depth=None,None
    else:
        truth,depth=draw_tree(structure,d,h,case=='chain')
        ideal,clean=apply(truth,x),apply(truth,xt)
    y=ideal^(noise.random(n)<.05)
    row=dict(seed=seed,depth=depth,prevalence=clean.mean(),methods={})
    methods=row['methods']
    for name,f in [('contraction',recover),('static',static)]:
        start=process_time()
        tree=f(x,y)
        pred=apply(tree,xt)
        methods[name]=dict(error=(pred!=clean).mean(),cpu=process_time()-start,
                           exact=tree==truth if truth else None)
        if case=='primary' and seed==first and name=='contraction':
            row['example']=dict(target=truth,fitted=tree)
    methods['majority']=dict(error=((y.mean()>.5)!=clean).mean())
    if case=='primary':
        for name,m in [('cart',DecisionTreeClassifier(min_samples_leaf=10,random_state=seed)),
                    ('extra',ExtraTreesClassifier(n_estimators=32,min_samples_leaf=2,
                                              random_state=seed,n_jobs=1))]:
            start=process_time()
            pred=m.fit(x,y).predict(xt)
            methods[name]=dict(error=(pred!=clean).mean(),cpu=process_time()-start)
    return row


def summary(rows):
    methods={}
    for name in rows[0]['methods']:
        values=[row['methods'][name] for row in rows]
        methods[name]={'error':np.mean([v['error'] for v in values])}
        if values[0].get('exact') is not None:
            methods[name]['exact']=sum(v['exact'] for v in values)
        if 'cpu' in values[0]:
            methods[name]['cpu']=np.mean([v['cpu'] for v in values])
    diff=np.array([r['methods']['static']['error']-r['methods']['contraction']['error']
                   for r in rows])
    margin=t.ppf(.975,len(rows)-1)*diff.std(ddof=1)/np.sqrt(len(rows))
    return dict(methods=methods,gap=diff.mean(),
                ci=[diff.mean()-margin,diff.mean()+margin])


if __name__=='__main__':
    out={}
    with ProcessPoolExecutor(max_workers=3) as pool:
        for case,(d,h,n,first,reps) in DESIGN.items():
            rows=list(pool.map(run,[(case,seed) for seed in range(first,first+reps)]))
            out[case]=dict(design=DESIGN[case],summary=summary(rows),rows=rows)
            print(case,out[case]['summary'],flush=True)
    (ROOT/'results.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
