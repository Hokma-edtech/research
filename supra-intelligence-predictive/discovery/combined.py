"""Additional control and fresh replication after observing the short-window results."""
import json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from evaluate import T,P,M0,fit,pool,regime,CASES,expand,fit_rule,mix,plan,absolute_stop,scores

METHODS=('base','recent','synth','combined','oracle')


def latest(x,audit,observed):
    t=np.flatnonzero(audit)
    h=np.zeros(len(x),dtype=int)
    for end in range(M0,len(t)+1,M0):
        start=t[end-1]+1
        until=t[end+M0-1]+1 if end+M0<=len(t) else len(x)
        model=fit_rule(x[t[end-M0:end]],observed[end-M0:end])
        h[start:until]=model.predict(x[start:until])
    return h


def trial(arg):
    seed,training_seed=arg
    rng=np.random.default_rng(seed)
    data=pool(rng,fit(training_seed),T)
    q=data[:,:,5]
    unchecked=np.argsort(abs(q-.5),axis=1)[:,5:]
    r=np.arange(T)
    z=rng.uniform(-1,1,(T,6))
    placebo=rng.uniform(-1,1,z.shape)
    audit=rng.random(T)<P
    table=rng.integers(2,size=(T,512),dtype=np.int8)
    powers=1<<np.arange(9)
    setup=dict(plan(T,P),eta=1.5)
    out={'seed':seed,'training_seed':training_seed,'audits':int(audit.sum()),'cases':{}}
    for case in CASES:
        label=CASES.index('product' if case=='placebo' else case)
        correction,truth=regime(np.random.default_rng(seed*10+label),z,case)
        x=expand(placebo if case=='placebo' else z,6)
        b=data[:,:,6].astype(int)
        b[r[:,None],unchecked]^=(correction[:,None]>>np.arange(4))&1
        observed=np.take_along_axis((q>=.5)!=b,unchecked,axis=1)[audit]@(1<<np.arange(4))
        base=b.copy()
        base[r[:,None],unchecked]=q[r[:,None],unchecked]>=.5
        masks=(np.arange(16)[:,None]>>np.arange(4))&1
        address=(base@powers)[:,None]^(powers[unchecked]@masks.T)
        sc=scores(address,b@powers,table)
        old_stop=int(absolute_stop((audit & (sc[:,0,0]>0))[None],P,.025)[0])
        last=latest(x,audit,observed)
        recent=sc[r,last]
        synth=mix(x,audit,observed,sc,setup,old_stop)[0]
        merged=np.concatenate([sc,recent[:,None,:]],axis=1)
        combined=mix(x,audit,observed,merged,setup,old_stop)[0]
        records=[sc[:,0],recent,synth,combined,sc[r,correction]]
        out['cases'][case]={k:v.mean(axis=0).tolist() for k,v in zip(METHODS,records)}
    return out


def summarize(rows):
    out={}
    for c in CASES:
        scores={k:np.array([row['cases'][c][k] for row in rows]) for k in METHODS}
        out[c]={}
        for k,v in scores.items():
            d=v-scores['combined']
            out[c][k]=dict(zip(('route','value','loss'),v.mean(axis=0)))
            out[c][k].update(loss_gap_vs_combined=d[:,2].mean(),
                paired_loss_se=d[:,2].std(ddof=1)/np.sqrt(len(rows)),
                paired_value_se=d[:,1].std(ddof=1)/np.sqrt(len(rows)))
    return out


if __name__=='__main__':
    folder=Path(__file__).parent
    args=[(100100+10000*j+i,20017+10000*j) for j in range(2) for i in range(24)]
    with ProcessPoolExecutor(max_workers=4) as workers:
        runs=list(workers.map(trial,args))
    results=dict(exploratory=summarize(runs[:24]),fresh=summarize(runs[24:]))
    previous=json.loads((folder/'holdout.json').read_text())
    short=json.loads((folder/'short.json').read_text())
    for c in CASES:
        for m,source in [('synth',previous[c]['synth']),('recent',short[c]),('oracle',previous[c]['oracle'])]:
            for k in ('route','value'):
                assert abs(results['exploratory'][c][m][k]-source[k])<1e-10
    (folder/'combined.json').write_text(json.dumps(results,indent=2)+'\n')
    with (folder/'fresh.jsonl').open('w') as f:
        for row in runs[24:]:
            f.write(json.dumps([row['seed'],row['audits'],*[[round(row['cases'][c][k][1],9) for k in METHODS] for c in CASES]])+'\n')
    for k,row in results['fresh'].items():
        print(k,*[round(float(v['value']),5) for v in row.values()])
