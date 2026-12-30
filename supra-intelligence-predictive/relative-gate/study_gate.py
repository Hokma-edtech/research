"""Reuses the release protocol and supervised model of the previous study."""
import sys,json
from pathlib import Path
import numpy as np
from scipy.special import expit
from gate import absolute_stop, relative_stop, schedule, tracking_step
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'learned/monitoring/adaptation'))
from experiment import fit, predictions, best_one, pool

P=.25
PRIOR=np.r_[.45,np.full(15,.1/15),.45]
HORIZONS=(200,800,3200,12800)
CASES=('subthreshold','stable','global','single','return')
N=64


def rare_features(model,rare):
    x=np.zeros((len(rare),9,5))
    x[:,:5,0]=.1
    x[:,5:,0]=3.
    x[rare,8,0]=0.
    x[rare,8,1]=4.
    q=expit(x@model.coef_[0]+model.intercept_[0])
    assert np.all(np.prod(np.maximum(q[:,5:],1-q[:,5:]),axis=1)>=.9)
    assert np.all(np.max(abs(q[:,:5]-.5),axis=1)<np.min(abs(q[:,5:]-.5),axis=1))
    assert np.array_equal((q[:,5:]<.5).any(axis=1),rare)
    return x,q,np.ones_like(q,dtype=int)


def simulate(T,case,seed,n=N,model_seed=17):
    rng=np.random.default_rng(seed)
    model=fit(model_seed)
    audits=rng.random((n,T))<P
    losses=np.empty((n,T,17))
    baseline=np.empty((n,T))
    background=np.empty((n,T))
    bad=np.empty((n,T),bool)
    gamma,eta,D=schedule(T,P,PRIOR)
    w=np.tile(PRIOR,(n,1))
    gram=np.tile(np.eye(5),(n,1,1))
    rhs=np.zeros((n,5))
    powers=1<<np.arange(9)
    rows=np.arange(n)
    for t in range(T):
        if case=='subthreshold':
            f,q,b=rare_features(model,rng.random(n)<.04)
        else:
            if t%100==0:
                batch=pool(rng,model,n*min(100,T-t)).reshape(-1,n,9,8)
            data=batch[t%100]
            f=data[:,:,:5]
            q=data[:,:,5]
            changed=t>=T//4 and (case=='global' or (case=='return' and t<5*T//8))
            b=data[:,:,7 if changed else 6].astype(int)
            if case=='single' and t>=T//4:
                b[rows,np.argsort(abs(q-.5),axis=1)[:,-1]]^=1
        theta=np.linalg.solve(gram,rhs[:,:,None])[:,:,0]
        pred=predictions(f,q,b,theta)
        target=b@powers
        wrong=pred!=target[:,None]
        # A fair independent table needs values only at these 17 proposed addresses.
        # First 16 are distinct. The ridge address can coincide with one of them.
        diff=rng.integers(2,size=pred.shape,dtype=np.int8)
        same=pred[:,:16]==pred[:,16,None]
        diff[:,-1]=np.where(same.any(axis=1),diff[rows,same.argmax(axis=1)],diff[:,-1])
        loss=wrong*(.5+.5*diff)
        if case=='subthreshold':
            assert not wrong[:,-1].any()
        losses[:,t]=loss
        baseline[:,t]=loss[:,0]
        background[:,t]=(w*loss).sum(axis=1)
        bad[:,t]=wrong[:,0]
        w=tracking_step(w,loss,audits[:,t],PRIOR,gamma,eta)
        a=audits[:,t,None]
        gram=np.where(a[:,:,None],.85*gram+.15*np.eye(5)+f.transpose(0,2,1)@f,gram)
        rhs=np.where(a,.85*rhs+np.einsum('ndf,nd->nf',f,2*b-1),rhs)
    best=best_one(losses)
    gap=np.where(audits,baseline-background,0.)
    absolute=absolute_stop(audits & bad,P)
    relative=relative_stop(gap,P)
    dual=np.minimum(absolute_stop(audits & bad,P,.025),relative_stop(gap,P,.025))
    out=dict(case=case,T=T,n=n,seed=seed,model_seed=model_seed,p=P,gamma=gamma,eta=eta,D=D,
             best_mean=float(best.mean()),mean_audits=float(audits.sum(axis=1).mean()))
    for name,stop in [('frozen',np.full(n,T+1)),('background',np.zeros(n,int)),
                      ('absolute',absolute),('relative',relative),('dual',dual)]:
        incurred=np.where(np.arange(T)[None,:]<stop[:,None],baseline,background)
        r=(incurred.sum(axis=1)-best)/T
        summary=dict(mean_regret_rate=float(r.mean()),mc_se=float(r.std(ddof=1)/np.sqrt(n)),
                     mean_loss=float(incurred.sum(axis=1).mean()))
        if name not in ('background','frozen'):
            summary.update(alarms=int((stop<=T).sum()),mean_frozen_rounds=float(np.minimum(stop,T).mean()),
                mean_excess_over_background=float((incurred-background).sum(axis=1).mean()))
        out[name]=summary
    return out


if __name__=='__main__':
    out=[]
    for i,T in enumerate(HORIZONS):
        for j,case in enumerate(CASES):
            row=simulate(T,case,77000+10*i+j)
            print(T,case,*[round(row[m]['mean_regret_rate'],5) for m in
                     ('frozen','background','absolute','relative','dual')],flush=True)
            out.append(row)
    Path(__file__).with_name('horizons.json').write_text(json.dumps(out,indent=2)+'\n')
