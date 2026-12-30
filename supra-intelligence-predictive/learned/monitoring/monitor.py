"""Sequential monitoring on accepted addresses. Costs are per accepted episode."""
import sys
from pathlib import Path
import json
import numpy as np
from scipy.stats import beta
from scipy.special import expit
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from study import fit, sample, features

N, T, CHANGE = 500, 200, 50
RISK, ALPHA = .05, .05
STARTS = np.arange(0,T,10)
ALT = np.array([.08,.15,.25,.45,.75])


def accepted(model, rng, count):
    parts = []
    left = count
    while left:
        x,p,b = sample(rng, min(20000,2*left+100),9)
        q = model.predict_proba(features(x))[:,1].reshape(p.shape)
        rank = np.argsort(abs(q-.5),axis=1)
        def ordered(a):
            return np.take_along_axis(a,rank,axis=1)
        keep = (.5+abs(ordered(q)[:,5:]-.5)).prod(axis=1)>=.90
        z = -x[:,:,0]-2*x[:,:,1]+2*x[:,:,2]*x[:,:,3]
        shifted = rng.random(p.shape)<expit(z)
        out = np.stack([ordered(b!=(q>=.5)),ordered(shifted!=(q>=.5))],axis=1)
        parts.append(out[keep][:left])
        left -= len(parts[-1])
    return np.concatenate(parts)


def alarm(events, null):
    # Uniform mixture of likelihood ratios over candidate starts and alternatives.
    choices = ALT[ALT>null]
    if not len(choices):
        raise ValueError("empty alternative family")
    cs = np.cumsum(events,axis=1,dtype=float)
    base = np.column_stack([np.zeros(len(cs)),cs])
    lengths = np.arange(1,cs.shape[1]+1)
    wealth = np.zeros_like(cs)
    for s in STARTS:
        hits = cs[:,s:]-base[:,s,None]
        miss = lengths[s:]-s-hits
        wealth[:,:s] += len(choices)
        for a in choices:
            wealth[:,s:] += np.exp(np.minimum(500.,hits*np.log(a/null)+miss*np.log((1-a)/(1-null))))
    cross = wealth >= len(choices)*len(STARTS)/ALPHA
    return np.where(cross.any(axis=1),cross.argmax(axis=1)+1,cs.shape[1]+1)


def run(seed=479,model_seed=17):
    rng = np.random.default_rng(seed)
    model = fit(model_seed)
    cal = accepted(model,rng,20000)[:,0,4]
    upper = float(beta.ppf(.999,int(cal.sum())+1,len(cal)-int(cal.sum())))
    data = accepted(model,rng,N*T).reshape(N,T,2,9)
    after = np.arange(T)>=CHANGE
    select = rng.integers(4,size=(N,T))
    audit = rng.random((N,T))<.25
    # Exact in law for the route's value on a fresh independent fair table.
    differ = rng.random((N,T))<.5
    partial = rng.random((N,T))<.5
    out = dict(seed=seed,model_seed=model_seed,streams=N,horizon=T,
               change_after=CHANGE,proxy_upper=upper,proxy_cal_errors=int(cal.sum()),cases={})
    for case in ('stable','global','single_hidden','all_hidden'):
        err = data[:,:,0,:].copy()
        if case=='global':
            err[:,after,:] = data[:,after,1,:]
        elif case=='single_hidden':
            err[:,after,-1] ^= True
        elif case=='all_hidden':
            err[:,after,5:] ^= True
        hidden = err[:,:,5:]
        wrong = hidden.any(axis=2)
        value_wrong = wrong & differ
        row = dict(route_error=float(wrong[:,after].mean()),
                   value_error=float(value_wrong[:,after].mean()),methods={})
        for name,events,null,cost in [
            ('checked_proxy',err[:,:,4],upper,np.zeros_like(wrong)),
            ('one_bit',np.take_along_axis(hidden,select[:,:,None],axis=2)[:,:,0],RISK,np.ones_like(wrong)),
            ('quarter_full',audit & wrong,RISK/4,4*audit),
            ('mixed',np.where(partial,np.take_along_axis(hidden,select[:,:,None],axis=2)[:,:,0],audit & wrong),RISK*.625,np.where(partial,1,4*audit)),
            ('full',wrong,RISK,4*np.ones_like(wrong))]:
            stop = alarm(events,null)
            valid = stop>CHANGE
            detected = valid & (stop<=T)
            end = np.minimum(stop,T)
            exposure = after & (np.arange(T)[None,:]<end[:,None])
            delay = stop[detected]-CHANGE
            row['methods'][name]=dict(early=int((~valid).sum()),alarms=int((stop<=T).sum()),
                detected=int(detected.sum()),eligible=int(valid.sum()),
                median_detected_delay=float(np.median(delay)) if len(delay) else None,
                restricted_mean_delay=float((end[valid]-CHANGE).mean()),
                mean_value_errors_through_stop=float((value_wrong & exposure).sum(1)[valid].mean()),
                mean_audit_calls_through_stop=float((cost*exposure).sum(1)[valid].mean()))
        out['cases'][case]=row
    return out


if __name__=='__main__':
    results=[run(),run(10479,10017)]
    Path(__file__).with_name('results.json').write_text(json.dumps(results,indent=2)+'\n')
    for result in results:
        print(result['proxy_upper'])
        for k,row in result['cases'].items():
            print(k,round(row['route_error'],4),round(row['value_error'],4))
            for m,r in row['methods'].items():
                print(m,*[round(v,3) if v is not None else '-' for v in r.values()])
