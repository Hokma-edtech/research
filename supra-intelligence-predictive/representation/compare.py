"""Paired proposal and held-out rule comparison on independent rotated problems."""
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from features import fit
from recovery import truth
from refine import train


def run_one(arg):
    m,k=arg
    seed=4170000+100*m+k
    rng=np.random.default_rng(seed)
    u,v=np.linalg.qr(rng.normal(size=(6,2)))[0].T
    x=rng.normal(size=(m,6))
    y=truth(x,u,v)^np.where(rng.random(m)<.05,rng.integers(1,16,m),0)
    test=rng.normal(size=(4096,6))
    label=truth(test,u,v)
    old=fit(x,y)
    new=train(x,y,np.random.default_rng(seed+1000000))
    return [float((old.predict(test)!=label).mean()),float((new.predict(test)!=label).mean()),
            int(new.rule.axis==0)]


if __name__=='__main__':
    sizes=(64,128,256,512,1024,2048,4096)
    n=48
    with ProcessPoolExecutor(max_workers=3) as workers:
        r=np.array(list(workers.map(run_one,[(s,i) for s in sizes for i in range(n)]))).reshape(len(sizes),n,3)
    rows=[]
    for size,x in zip(sizes,r):
        gap=x[:,0]-x[:,1]
        rows.append(dict(block=size,reps=n,initial=x[:,0].mean(),refined=x[:,1].mean(),
                       se_gap=gap.std(ddof=1)/np.sqrt(n),chosen=int(x[:,2].sum())))
    Path(__file__).with_name('comparison.json').write_text(json.dumps(rows,indent=2)+'\n')
    print(rows)
