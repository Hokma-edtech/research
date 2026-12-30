"""Additional paired control using the most recent 32 labels, no weighting or gate."""
import json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from evaluate import T,P,M0,fit,pool,regime,CASES,expand,fit_rule

def replay(row):
    rng=np.random.default_rng(row['seed'])
    data=pool(rng,fit(row['training_seed']),T)
    q=data[:,:,5]
    unchecked=np.argsort(abs(q-.5),axis=1)[:,5:]
    r=np.arange(T)
    z=rng.uniform(-1,1,(T,6))
    placebo=rng.uniform(-1,1,z.shape)
    audit=rng.random(T)<P
    times=np.flatnonzero(audit)
    assert len(times)==row['audits']
    table=rng.integers(2,size=(T,512),dtype=np.int8)
    powers=1<<np.arange(9)
    out={}
    for case in CASES:
        label=CASES.index('product' if case=='placebo' else case)
        correction,truth=regime(np.random.default_rng(row['seed']*10+label),z,case)
        assert truth==row['cases'][case]['truth']
        x=expand(placebo if case=='placebo' else z,6)
        b=data[:,:,6].astype(int)
        b[r[:,None],unchecked]^=(correction[:,None]>>np.arange(4))&1
        residual=np.take_along_axis((q>=.5)!=b,unchecked,axis=1)@(1<<np.arange(4))
        y=residual[audit]
        target=b@powers
        masks=np.zeros(T,dtype=int)
        for end in range(M0,len(times)+1,M0):
            start=times[end-1]+1
            until=times[end+M0-1]+1 if end+M0<=len(times) else T
            model=fit_rule(x[times[end-M0:end]],y[end-M0:end])
            masks[start:until]=model.predict(x[start:until])
        def score(h):
            addr=target^((((residual^h)[:,None]>>np.arange(4))&1)*powers[unchecked]).sum(axis=1)
            return np.array([(addr!=target).mean(),(table[r,addr]!=table[r,target]).mean()])
        m=row['cases'][case]['methods']
        assert np.allclose(score(correction),[m['oracle']['route'],m['oracle']['value']])
        result=score(masks)
        out[case]=[float(result[0]),float(result[1]),float(result.mean()-m['synth']['loss'])]
    return out

if __name__=='__main__':
    folder=Path(__file__).parent
    data=[json.loads(l) for l in (folder/'runs3.jsonl').read_text().splitlines()]
    with ProcessPoolExecutor(max_workers=3) as workers:
        rows=list(workers.map(replay,data))
    out={}
    for k in CASES:
        v=np.array([row[k] for row in rows])
        out[k]=dict(route=v[:,0].mean(),value=v[:,1].mean(),excess_loss_vs_synth=v[:,2].mean(),
                    paired_se=v[:,2].std(ddof=1)/np.sqrt(len(rows)))
        print(k,*[round(float(x),5) for x in out[k].values()])
    (folder/'short.json').write_text(json.dumps(out,indent=2)+'\n')
