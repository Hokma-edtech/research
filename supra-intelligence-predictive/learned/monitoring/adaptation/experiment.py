"""Run from this directory with OPENBLAS_NUM_THREADS=1."""
import sys,json
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from monitor import alarm, fit, sample, features

T=200
P=.25
K=17
ETA=1.5
SHARE=.01
N=250


def pool(rng,model,n):
    result=[]
    while n:
        x,p,b=sample(rng,min(12000,2*n+100),9)
        f=features(x).reshape(len(x),9,5)
        q=model.predict_proba(f.reshape(-1,5))[:,1].reshape(b.shape)
        order=np.argsort(abs(q-.5),axis=1)
        conf=np.take_along_axis(.5+abs(q-.5),order[:,5:],axis=1).prod(axis=1)
        keep=conf>=.9
        new=rng.logistic(size=p.shape)<(-x[:,:,0]-2*x[:,:,1]+2*f[:,:,4])
        pack=np.concatenate([f,q[:,:,None],b[:,:,None],new[:,:,None]],axis=2)[keep][:n]
        result.append(pack)
        n-=len(pack)
    return np.concatenate(result)


def predictions(f,q,b,theta):
    # Only the five entries selected by each expert are revealed to it.
    r=np.arange(len(q))[:,None]
    order=np.argsort(abs(q-.5),axis=1)
    base=q>=.5
    base[r,order[:,:5]]=b[r,order[:,:5]]
    powers=1<<np.arange(9)
    masks=((np.arange(16)[:,None]>>np.arange(4))&1)
    corrections=powers[order[:,5:]]@masks.T
    addr=(base@powers)[:,None]^corrections
    z=np.einsum('ndf,nf->nd',f,theta)
    idx=np.argsort(abs(z),axis=1)[:,:5]
    learned=z>=0
    learned[r,idx]=b[r,idx]
    return np.column_stack([addr,learned@powers])


def update(w,loss,checked,share):
    u=w*np.exp(-ETA*loss*checked[:,None])
    u/=u.sum(axis=1,keepdims=True)
    return (1-share[:,None])*u+share[:,None]/K


def best_one(loss):
    cs=np.concatenate([np.zeros((len(loss),1,K)),loss.cumsum(axis=1)],axis=1)
    return (cs.min(axis=2)+(cs[:,-1:]-cs).min(axis=2)).min(axis=1)


def simulate(seed,model_seed,n=N):
    rng=np.random.default_rng(seed)
    data=pool(rng,fit(model_seed),n*T).reshape(n,T,9,8)
    audit=rng.random((n,T))<P
    # Fresh public table per episode. Values are only used after address selection.
    table=rng.integers(2,size=(n,T,512),dtype=np.int8)
    powers=1<<np.arange(9)
    rows=np.arange(n)
    result={}
    for case in ('stable','single','dense','global','return'):
        bits=data[:,:,:,6].astype(int).copy()
        active=np.arange(T)>=50
        if case=='return':
            active &= np.arange(T)<125
        q=data[:,:,:,5]
        if case in ('global','return'):
            bits[:,active]=data[:,:,:,7][:,active]
        if case in ('single','dense'):
            j=np.argsort(abs(q-.5),axis=2)[:,:,-(1 if case=='single' else 4):]
            bits[rows[:,None,None],np.arange(50,T)[None,:,None],j[:,50:]]^=1
        # Baseline alarm is observable from full audits alone.
        order=np.argsort(abs(q-.5),axis=2)
        bad=np.take_along_axis((q>=.5)!=bits,order[:,:,5:],axis=2).any(axis=2)
        stop=alarm(audit & bad,.05*P)
        eye=np.eye(5)
        gram=np.tile(eye,(n,1,1))
        rhs=np.zeros((n,5))
        names=['fixed_share','alarm_share','gated','balanced']
        weights={k:np.tile(np.r_[.9,np.full(K-1,.1/(K-1))],(n,1)) for k in names}
        weights["balanced"]=np.tile(np.r_[.45,np.full(15,.10/15),.45],(n,1))
        logs={k:[] for k in ['frozen','ridge']+names}
        losses=[]
        for t in range(T):
            f=data[:,t,:,:5]
            theta=np.linalg.solve(gram,rhs[:,:,None])[:,:,0]
            pred=predictions(f,q[:,t],bits[:,t],theta)
            target=bits[:,t]@powers
            route=(pred!=target[:,None]).astype(float)
            value=(table[rows[:,None],t,pred]!=table[rows,t,target][:,None]).astype(float)
            loss=(route+value)/2
            losses.append(loss)
            metrics=np.stack([route,value,loss],axis=2)
            logs['frozen'].append(metrics[:,0])
            logs['ridge'].append(metrics[:,-1])
            for k in names:
                w=weights[k]
                observed=np.einsum('nk,nkj->nj',w,metrics)
                if k in ('gated','balanced'):
                    observed=np.where((stop>t)[:,None],metrics[:,0],observed)
                logs[k].append(observed)
                share=np.where((k=='alarm_share') & (stop==t+1),.5,SHARE)
                weights[k]=update(w,loss,audit[:,t],share)
                if k=='balanced':
                    prior=np.r_[.45,np.full(15,.10/15),.45]
                    weights[k]+=SHARE*(prior-1/K)
            # A discounted ridge expert learns only from completed audits.
            a=audit[:,t,None]
            gram=np.where(a[:,:,None],.85*gram+.15*eye+f.transpose(0,2,1)@f,gram)
            rhs=np.where(a,.85*rhs+np.einsum('ndf,nd->nf',f,2*bits[:,t]-1),rhs)
        comparator=best_one(np.stack(losses,axis=1))
        out={'alarms':int((stop<=T).sum()),'best_one_switch':float(comparator.mean())}
        hist={k:np.stack(v,axis=1) for k,v in logs.items()}
        for k,v in hist.items():
            sums=v.sum(axis=1)
            diff=sums[:,2]-hist['frozen'][:,:,2].sum(axis=1)
            out[k]=dict(route_errors=sums[:,0].mean(),value_errors=sums[:,1].mean(),
                loss=sums[:,2].mean(),regret=(sums[:,2]-comparator).mean(),
                paired_se_vs_frozen=diff.std(ddof=1)/np.sqrt(n),
                first50=v[:,:50,2].mean(),middle75=v[:,50:125,2].mean(),last75=v[:,125:,2].mean())
        result[case]=out
    return dict(seed=seed,model_seed=model_seed,streams=n,mean_audits=audit.sum(axis=1).mean(),cases=result)


if __name__=='__main__':
    runs=[simulate(9381,17),simulate(19381,10017),simulate(29381,20017)]
    Path(__file__).with_name('results.json').write_text(json.dumps(runs,indent=2)+'\n')
    for run in runs:
        for k,v in run['cases'].items():
            print(k,v['alarms'],round(v['best_one_switch'],2),[(m,round(v[m]['loss'],2),round(v[m]['value_errors'],2)) for m in ('frozen','ridge','fixed_share','alarm_share','gated','balanced')])
