"""Sanity checks on deterministic switch schedules, not a minimax simulation."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import json
import math
import numpy as np
from track import Tracker

METHODS = ['frozen','tuned','adaptive','released']
CASES = [(0, .125, .10), (1,.125,.10), (5,.125,.10), (5,.0625,.2), (13,.0625,.05)]
N = 8192


def one(arg):
    seed, (s,p,q) = arg
    rng = np.random.default_rng(seed)
    truth = (np.arange(N)*(s+1)//N)%2
    errors = rng.random(N)<q
    audits = np.flatnonzero(rng.random(N)<p)
    obs = truth ^ errors
    learner = Tracker()
    a = math.log((1-q)/q)
    x = p*N/max(s,1)
    h = math.log(x) + math.sqrt(math.log(x))
    score = h-math.sqrt(h)
    tuned = 0
    prev = 0
    masses = np.zeros((N,len(METHODS)))
    began = None
    for end in [*audits,N]:
        background,released = learner.forecast()
        masses[prev:end+1] = (0.,tuned,background,released)
        if end == N:
            break
        y = int(obs[end])
        score = max(0,score + a*(2*(y!=tuned)-1))
        if score>=h:
            score,tuned=0.,1-tuned
        learner.observe(y)
        if learner.open and began is None:
            began = int(end+1)
        prev = end+1
    mistake = np.abs(masses-truth[:,None]).sum(axis=0)
    return [len(audits),began,*mistake.tolist()]


if __name__=='__main__':
    rows=[]
    with ProcessPoolExecutor(max_workers=3) as pool:
        for j,c in enumerate(CASES):
            start=967200+100*j
            v=list(pool.map(one,[(s,c) for s in range(start,start+32)]))
            row=dict(seed=start,switches=c[0],p=c[1],q=c[2],raw=v,
                     mean=np.mean([r[2:] for r in v],axis=0).tolist(),
                     alarms=sum(r[1] is not None for r in v))
            rows.append(row)
            print(c,row['mean'],row['alarms'])
    Path(__file__).with_name('demo.json').write_text(json.dumps(
        dict(T=N,methods=METHODS,experiments=rows),indent=2)+'\n')
