"""Reconstruct the original 17 strategies on exactly the new paired streams."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import json
import numpy as np
from evaluate import T,P,fit,pool,CASES,regime,original_predictions,scores,mix,plan,absolute_stop
from certify import calibrate


def control(row):
    seed,count,*values=row
    rng=np.random.default_rng(seed)
    data=pool(rng,fit(30017),T)
    q=data[:,:,5]
    unchecked=np.argsort(abs(q-.5),axis=1)[:,5:]
    r=np.arange(T)
    z=rng.uniform(-1,1,(T,6))
    rng.uniform(-1,1,z.shape)
    audit=rng.random(T)<P
    assert count==audit.sum()
    table=rng.integers(2,size=(T,512),dtype=np.int8)
    out={}
    for i,case in enumerate(CASES):
        label=CASES.index('product' if case=='placebo' else case)
        correction,_=regime(np.random.default_rng(seed*10+label),z,case)
        b=data[:,:,6].astype(int)
        b[r[:,None],unchecked]^=(correction[:,None]>>np.arange(4))&1
        addr=original_predictions(data[:,:,:5],q,b,audit)
        sc=scores(addr,b@(1<<np.arange(9)),table)
        assert abs(values[i][0]-sc[:,0,1].mean())<1e-8
        assert abs(values[i][4]-sc[r,correction,1].mean())<1e-8
        stop=absolute_stop((audit & (sc[:,0,0]>0))[None],P,.025)[0]
        hist=mix(None,audit,None,sc,plan(T,P),stop)[0]
        out[case]=hist.mean(axis=0).tolist()
    return out


if __name__=='__main__':
    folder=Path(__file__).parent
    inputs=[json.loads(line) for line in (folder/'fresh.jsonl').read_text().splitlines()]
    with ProcessPoolExecutor(max_workers=3) as workers:
        rows=list(workers.map(control,inputs))
    out={'noise':calibrate(30017,999703),'fixed17':{}}
    for i,case in enumerate(CASES):
        v=np.array([row[case] for row in rows])
        d=v[:,1]-np.array([a[i+2][3] for a in inputs])
        out['fixed17'][case]=dict(route=v[:,0].mean(),value=v[:,1].mean(),loss=v[:,2].mean(),
                                 value_gap_vs_combined=d.mean(),paired_value_se=d.std(ddof=1)/np.sqrt(len(rows)))
    (folder/'fresh_control.json').write_text(json.dumps(out,indent=2)+'\n')
