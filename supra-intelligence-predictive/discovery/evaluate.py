"""Run with OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python evaluate.py."""
import json,sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from discover import M0,expand,fit_rule,births,tracker,plan
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'relative-gate'))
from gate import absolute_stop,relative_stop
sys.path.insert(0,str(ROOT/'learned/monitoring/adaptation'))
from experiment import pool,fit,predictions

T=2400
P=.25
N=24
CASES=('stable','threshold','product','recurrence','placebo','parity3','higher','oblique')
METHODS=('fixed17','growing_raw','growing','rolling_rule','rolling_cart','oracle','shared_pairs','synth','cart_all','rolling_all')


def regime(rng,z,case):
    n=len(z)
    r=np.zeros(n,dtype=int)
    info=[]
    def hidden(kind):
        i,j,k=map(int,rng.choice(z.shape[1],3,replace=False))
        c=float(rng.uniform(-.25,.25))
        a,b=map(int,rng.choice(np.arange(1,16),2,replace=False))
        if kind=='threshold':
            flag=z[:,i]<=c
        elif kind=='higher':
            cols=rng.choice(z.shape[1],int(rng.integers(4,7)),replace=False)
            flag=z[:,cols].prod(axis=1)<=0
            info.append(dict(kind=kind,indices=cols.tolist(),cut=0.,outputs=[a,b]))
            return np.where(flag,a,b)
        elif kind=='oblique':
            normal=rng.normal(size=z.shape[1])
            flag=z@normal<=0
            info.append(dict(kind=kind,normal=normal.tolist(),cut=0.,outputs=[a,b]))
            return np.where(flag,a,b)
        elif kind=='parity3':
            flag=z[:,i]*z[:,j]*z[:,k]<=0
        else:
            flag=z[:,i]*z[:,j]<=c
        info.append(dict(kind=kind,indices=[i,j,k][:1 if kind=='threshold' else 3 if kind=='parity3' else 2],
                         cut=0. if kind=='parity3' else c,outputs=[a,b]))
        return np.where(flag,a,b)
    if case=='stable':
        return r,info
    if case=='recurrence':
        a=hidden('product')
        b=hidden('threshold')
        r[n//4:n//2]=a[n//4:n//2]
        r[n//2:3*n//4]=b[n//2:3*n//4]
        r[3*n//4:]=a[3*n//4:]
    else:
        r[n//4:]=hidden(case)[n//4:]
    return r,info


def original_predictions(f,q,b,audit):
    """Reconstruct ridge using only previous full audits."""
    gram=np.eye(5)
    rhs=np.zeros(5)
    theta=np.zeros((len(b),5))
    start=0
    for t in np.flatnonzero(audit):
        theta[start:t+1]=np.linalg.solve(gram,rhs)
        gram=.85*gram+.15*np.eye(5)+f[t].T@f[t]
        rhs=.85*rhs+f[t].T@(2*b[t]-1)
        start=t+1
    theta[start:]=np.linalg.solve(gram,rhs)
    return predictions(f,q,b,theta)


def scores(address,target,table):
    r=np.arange(len(address))
    diff=address!=target[:,None]
    value=table[r[:,None],address]!=table[r,target][:,None]
    return np.stack([diff.astype(float),value.astype(float),.5*diff+.5*value],axis=2)


def rolling(x,audit,observed):
    logs=np.zeros((len(x),2),dtype=int)
    t=np.flatnonzero(audit)
    for end in range(M0,len(t)+1,M0):
        s=t[end-1]+1
        e=t[end+M0-1]+1 if end+M0<=len(t) else len(x)
        if e<=s:
            break
        b=max(0,end-128)
        xx=x[t[b:end]]
        yy=observed[b:end]
        logs[s:e,0]=fit_rule(xx,yy).predict(x[s:e])
        tree=DecisionTreeClassifier(max_depth=3,min_samples_leaf=4,random_state=1).fit(xx,yy)
        logs[s:e,1]=tree.predict(x[s:e])
    return logs


def mix(x,audit,observed,original,setup,old_stop):
    n=len(audit)
    created=[] if x is None else list(births(x,audit,observed))
    indices=np.zeros((n,len(created)),dtype=int)
    for j,(s,size,h) in enumerate(created):
        indices[s:,j]=h.predict(x[s:])
    new=original[np.arange(n)[:,None],indices]
    all_scores=np.concatenate([original,new],axis=1)
    times=np.array([0]*original.shape[1]+[s for s,_,_ in created])
    w=tracker(all_scores[:,:,2],times,audit,setup)
    hist=np.einsum('tk,tkj->tj',w,all_scores)
    gaps=np.where(audit,original[:,0,2]-hist[:,2],0.)
    trigger=min(old_stop,relative_stop(gaps[None],P,.025)[0])
    hist[:trigger]=original[:trigger,0]
    return hist,created,int(trigger)


def trial(args):
    seed,training_seed=args
    rng=np.random.default_rng(seed)
    data=pool(rng,fit(training_seed),T)
    f,q=data[:,:,:5],data[:,:,5]
    order=np.argsort(abs(q-.5),axis=1)
    unchecked=order[:,5:]
    powers=1<<np.arange(9)
    r=np.arange(T)
    z=rng.uniform(-1,1,(T,6))
    placebo=rng.uniform(-1,1,z.shape)
    audit=rng.random(T)<P
    table=rng.integers(2,size=(T,512),dtype=np.int8)
    setup=plan(T,P)
    result=dict(seed=seed,training_seed=training_seed,audits=int(audit.sum()),cases={})
    for case in CASES:
        # The placebo shares the underlying rule and outcomes with product.
        label=CASES.index('product' if case=='placebo' else case)
        correction,truth=regime(np.random.default_rng(seed*10+label),z,case)
        visible=placebo if case=='placebo' else z
        x=expand(visible)
        b=data[:,:,6].astype(int)
        b[r[:,None],unchecked]^=(correction[:,None]>>np.arange(4))&1
        target=b@powers
        addr=original_predictions(f,q,b,audit)
        base=scores(addr,target,table)
        raw_residual=np.take_along_axis((q>=.5)!=b,unchecked,axis=1)@(1<<np.arange(4))
        observed=raw_residual[audit]
        assert np.array_equal(addr[r,raw_residual],target)
        old_stop=int(absolute_stop((audit & (base[:,0,0]>0))[None],P,.025)[0])
        rec=dict(truth=truth,methods={})
        def record(name,hist):
            rec['methods'][name]=dict(route=float(hist[:,0].mean()),value=float(hist[:,1].mean()),
                 loss=float(hist[:,2].mean()),last_quarter=float(hist[3*T//4:,2].mean()))
        for name,fx in zip(METHODS[:3],(None,visible,x)):
            hist,created,stop=mix(fx,audit,observed,base,setup,old_stop)
            record(name,hist)
            rec['methods'][name].update(births=len(created),alarm=stop)
            if name=='growing' and seed in (80100,90100):
                rec['learned_rules']=[dict(first_round=s+1,audit_count=size,**vars(h)) for s,size,h in created]
        full=expand(visible,degree=6)
        for name,fx in [('shared_pairs',x),('synth',full)]:
            hist,created,stop=mix(fx,audit,observed,base[:,:16],dict(setup,eta=1.5),old_stop)
            record(name,hist)
            rec['methods'][name].update(births=len(created),alarm=stop)
            if name=='synth' and seed==100100:
                rec['synthesis']=[dict(first_round=s+1,audit_count=size,**vars(h)) for s,size,h in created]
        rich=rolling(full,audit,observed)
        record('cart_all',base[r,rich[:,1]])
        record('rolling_all',base[r,rich[:,0]])
        recent=rolling(x,audit,observed)
        for j,name in enumerate(METHODS[3:5]):
            record(name,base[r,recent[:,j]])
        record('oracle',base[r,correction])
        result['cases'][case]=rec
    return result


def summarize(runs):
    output={}
    for case in CASES:
        scores_by_model={k:np.array([[a['cases'][case]['methods'][k][f] for f in
                      ('route','value','loss','last_quarter')] for a in runs]) for k in METHODS}
        output[case]={}
        for k,v in scores_by_model.items():
            diff=v[:,2]-scores_by_model['synth'][:,2]
            output[case][k]=dict(zip(('route','value','loss','last_quarter'),v.mean(axis=0)))
            output[case][k].update(mean_difference_vs_synth=diff.mean(),paired_se=diff.std(ddof=1)/np.sqrt(len(diff)))
    return output


if __name__=='__main__':
    args=[(80100+i+10000*j,17+10000*j) for j in range(3) for i in range(N)]
    with ProcessPoolExecutor(max_workers=4) as workers:
        runs=list(workers.map(trial,args))
    out=dict(T=T,p=P,plan=plan(T,P),summary=summarize(runs),
             first=summarize(runs[:N]),replication=summarize(runs[N:2*N]),holdout=summarize(runs[2*N:]))
    folder=Path(__file__).parent
    (folder/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
    for j in range(3):
        (folder/f'runs{j+1}.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in runs[j*N:(j+1)*N]))
    print(out['plan'])
    for case,results in out['summary'].items():
        print(case,[(k,round(float(v['loss']),4)) for k,v in results.items()])
