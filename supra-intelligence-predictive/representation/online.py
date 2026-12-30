"""Prospective evaluation with shared audit, address and value streams."""
import json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from sklearn.svm import SVC
from features import fit as learn_split, expand, fit_rule
from evaluate import fit,pool,scores,absolute_stop,relative_stop,plan,tracker

T=4096
P=.25
CASES=('stable','raw_product','linear','squares','rotated','return','placebo')
METHODS=('old','old_half','shuffled','learned','svm','oracle')
BLOCK=32


def make_rule(z,seed,case):
    """Only the simulator sees the selected directions."""
    rng=np.random.default_rng(seed)
    a,b=map(int,rng.choice(np.arange(1,16),size=2,replace=False))
    u,v=np.linalg.qr(rng.normal(size=(z.shape[1],2)))[0].T
    if case=='squares':
        u,v=np.eye(z.shape[1])[rng.choice(z.shape[1],size=2,replace=False)]
    if case=='linear':
        sign=z@u
    elif case=='raw_product':
        sign=np.prod(z[:,rng.choice(z.shape[1],3,replace=False)],axis=1)
    else:
        sign=(z@u)**2-(z@v)**2
    h=np.where(sign>0,a,b)
    h[:len(z)//4]=0
    if case=='stable':
        h[:]=0
    if case=='return':
        h[len(z)//2:3*len(z)//4]=0
    return h,u,v,a,b


def fit_predictions(x,y,test,method,rng):
    if method=='refined':
        from refine import train
        fitted=train(x,y,rng)
        return fitted.predict(test),None
    if method in ('svm','poly2','poly2_low','poly2_high'):
        if len(np.unique(y))<2:
            return np.full(len(test),y[0]),None
        kernel='rbf' if method=='svm' else 'poly'
        cost={'poly2_low':.3,'poly2_high':30.}.get(method,3.)
        model=SVC(C=cost,gamma='scale',kernel=kernel,degree=2,coef0=0.)
        return model.fit(x,y).predict(test),None
    if method in ('old','old_half'):
        start=0 if method=='old' else len(x)//2
        r=fit_rule(expand(x[start:],6),y[start:])
        return r.predict(expand(test,6)),None
    model=learn_split(x,y,permute=rng if method=='shuffled' else None)
    return model.predict(test),model


def generate(x,audit,y,method,rng,trace=False):
    times=np.flatnonzero(audit)
    if len(y)!=len(times):
        raise ValueError('only audited labels are admissible')
    recent=np.zeros(len(x),dtype=int)
    slots=[]
    log=[]
    for end in range(BLOCK,len(times)+1,BLOCK):
        s=times[end-1]+1
        if s>=len(x):
            break
        size=BLOCK
        while end%size==0:
            rows=times[end-size:end]
            pred,model=fit_predictions(x[rows],y[end-size:end],x[s:],method,rng)
            if size==BLOCK:
                recent[s:]=pred
            slots.append((s,pred))
            if trace and model is not None:
                r=model.rule
                log.append(dict(first=int(s+1),size=size,training_start=int(rows[0]+1),
                                feature=model.selected,axis=int(r.axis),cut=float(r.cut),
                                outputs=[int(r.left),int(r.right)],
                                positive=model.transform.positive.tolist(),
                                negative=model.transform.negative.tolist()))
            size*=2
    return recent,slots,log


def release(sc,audit,recent,slots,stop):
    n=len(sc)
    masks=np.zeros((n,len(slots)+1),dtype=int)
    masks[:,0]=recent
    for j,(s,pred) in enumerate(slots,1):
        masks[s:,j]=pred
    all_scores=np.concatenate([sc,sc[np.arange(n)[:,None],masks]],axis=1)
    times=np.array([0]*17+[s for s,_ in slots])
    w=tracker(all_scores[:,:,2],times,audit,dict(plan(n,P),eta=1.5))
    mixed=np.einsum('tk,tkj->tj',w,all_scores)
    gap=np.where(audit,sc[:,0,2]-mixed[:,2],0.)
    first=min(stop,relative_stop(gap[None],P,.025)[0])
    mixed[:first]=sc[:first,0]
    return mixed


def trial(seed,methods=METHODS,cases=CASES):
    rng=np.random.default_rng(seed)
    data=pool(rng,fit(40017+(seed//1000-121)*10000),T)
    q=data[:,:,5]
    unchecked=np.argsort(abs(q-.5),axis=1)[:,5:]
    r=np.arange(T)
    z=rng.normal(size=(T,6))
    dummy=rng.normal(size=z.shape)
    audit=rng.random(T)<P
    table=rng.integers(2,size=(T,512),dtype=np.int8)
    powers=1<<np.arange(9)
    masks=(np.arange(16)[:,None]>>np.arange(4))&1
    out={'seed':seed,'audits':int(audit.sum()),'cases':{}}
    for case in cases:
        oracle,u,v,a,b=make_rule(z,1000000+seed,case)
        public=dummy if case=='placebo' else z
        target=data[:,:,6].astype(int)
        target[r[:,None],unchecked]^=(oracle[:,None]>>np.arange(4))&1
        base=target.copy()
        base[r[:,None],unchecked]=q[r[:,None],unchecked]>=.5
        addr=(base@powers)[:,None]^(powers[unchecked]@masks.T)
        sc=scores(addr,target@powers,table)
        residual=np.take_along_axis((q>=.5)!=target,unchecked,axis=1)@(1<<np.arange(4))
        assert np.array_equal(addr[r,residual],target@powers)
        y=residual[audit]
        old_stop=absolute_stop((audit & (sc[:,0,0]>0))[None],P,.025)[0]
        records={}
        for method in methods:
            if method=='oracle':
                hist=sc[r,oracle]
            else:
                trace=method=='learned' and case=='rotated' and seed==121000
                recent,slots,log=generate(public,audit,y,method,np.random.default_rng(seed+9),trace)
                hist=release(sc,audit,recent,slots,old_stop)
                if trace:
                    out['trace']=dict(u=u.tolist(),v=v.tolist(),labels=[a,b],candidates=log)
            records[method]=[float(hist[:,0].mean()),float(hist[:,1].mean()),
                             float(hist[:,2].mean()),float(hist[3*T//4:,1].mean())]
        out['cases'][case]=records
    return out


def summary(rows):
    results={}
    for c in CASES:
        values={m:np.array([s['cases'][c][m] for s in rows]) for m in METHODS}
        results[c]={}
        for m,x in values.items():
            d=x[:,1]-values['learned'][:,1]
            results[c][m]=dict(zip(('route','value','loss','late_value'),x.mean(axis=0)))
            results[c][m].update(gap_vs_learned=d.mean(),paired_se=d.std(ddof=1)/np.sqrt(len(d)))
    return results


if __name__=='__main__':
    seeds=[121000+batch*1000+i for batch in range(2) for i in range(12)]
    with ProcessPoolExecutor(max_workers=4) as workers:
        rows=list(workers.map(trial,seeds))
    root=Path(__file__).parent
    trace=rows[0].pop('trace')
    (root/'trace.json').write_text(json.dumps(trace,indent=2)+'\n')
    results=dict(horizon=T,per_batch=12,audits=sum(r['audits'] for r in rows),
                 pooled=summary(rows),first=summary(rows[:12]),second=summary(rows[12:]))
    (root/'online.json').write_text(json.dumps(results,indent=2)+'\n')
    with (root/'streams.jsonl').open('w') as f:
        for row in rows:
            f.write(json.dumps([row['seed'],row['audits'],*[[round(row['cases'][case][m][1],9)
                for m in METHODS] for case in CASES]])+'\n')
    for c,v in results['pooled'].items():
        print(c,*[round(float(v[m]['value']),4) for m in METHODS])
