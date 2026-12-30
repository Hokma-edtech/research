"""Hidden address prediction. Run with python study.py."""
import json
from pathlib import Path
import numpy as np
from scipy.special import expit, xlogy
from scipy.stats import beta
from sklearn.linear_model import LogisticRegression

GRID = np.array([0, .65, .75, .80, .85, .90, .92, .94, .95, .96, .97, .98, .99, .995])
POLICIES = ('passive','random','entropy','epig','oracle_rank')
DELTA, ALPHA = .05, .05


def sample(rng, n, d, shift=False):
    x = rng.normal(size=(n, d, 4))
    z = 3*x[:,:,0] - 2*x[:,:,1] + 2*x[:,:,2]*x[:,:,3]
    if shift:
        z = z - 4*x[:,:,0]
    q = expit(z)
    bits = (rng.random(q.shape) < q).astype(int)
    return x, q, bits


def features(x):
    return np.column_stack([x.reshape(-1,4), (x[:,:,2]*x[:,:,3]).ravel()])


def fit(seed):
    x, _, b = sample(np.random.default_rng(seed), 3000, 3)
    return LogisticRegression(C=1, tol=1e-9).fit(features(x), b.ravel())


def entropy(p):
    p = np.clip(p, 0, 1)
    return -xlogy(p,p)-xlogy(1-p,1-p)


def mass(q):
    w = np.ones((len(q),1))
    for col in q.T:
        w = np.concatenate([w*(1-col[:,None]), w*col[:,None]], axis=1)
    return w


def gain(q, table, addresses):
    w = mass(q)
    positive = w*table
    p = positive.sum(axis=1,keepdims=True)
    joint = positive @ addresses
    a = np.divide(joint,q,out=np.zeros_like(q),where=q>0)
    b = np.divide(p-joint,1-q,out=np.zeros_like(q),where=q<1)
    return entropy(p)-q*entropy(a)-(1-q)*entropy(b)


def evaluate(policy, q, true_q, bits, table, budget, rng):
    n,d=q.shape
    r = np.arange(n)
    powers = 1 << np.arange(d)
    addresses = ((np.arange(2**d)[:,None] & powers)>0).astype(float)
    h = q.copy()
    used = np.zeros_like(q,dtype=bool)
    for _ in range(0 if policy=='passive' else budget):
        if policy=='epig':
            score = gain(h,table,addresses)
        elif policy=='entropy':
            score = -abs(h-.5)
        elif policy=='oracle_rank':
            score = -abs(true_q-.5)
        elif policy=='random':
            score = rng.random(q.shape)
        else:
            raise ValueError(policy)
        j = np.where(used,-np.inf,score).argmax(axis=1)
        used[r,j] = True
        h[r,j] = bits[r,j]
    addr = (h>=.5) @ powers
    correct_addr = addr == bits @ powers
    lower = np.maximum(h,1-h).prod(axis=1)
    y = table[r,bits@powers]
    p = (mass(h)*table).sum(axis=1)
    return np.column_stack([correct_addr, lower, (p>=.5)==y,
                            np.maximum(p,1-p), (p-y)**2, table[r,addr]==y])


def split(model, seed, n, d, budget, shift=False):
    rng = np.random.default_rng(seed)
    chunks = {k:[] for k in POLICIES}
    for start in range(0,n,250):
        m = min(n-start,250)
        x,t,b = sample(rng,m,d,shift)
        q = model.predict_proba(features(x))[:,1].reshape(m,d)
        table = rng.integers(0,2,size=(m,2**d),dtype=np.int8)
        for k in POLICIES:
            chunks[k].append(evaluate(k,q,t,b,table,budget,rng))
    return {k:np.vstack(v) for k,v in chunks.items()}


def calibrate(a, family):
    valid = []
    for threshold in GRID:
        selected = a[:,1]>=threshold
        m = int(selected.sum())
        e = int((1-a[selected,0]).sum())
        upper = float(beta.ppf(1-ALPHA/family,e+1,m-e)) if e<m else 1.
        if upper <= DELTA:
            valid.append((m,float(threshold),upper,e))
    return max(valid, default=(0,None,None,0),key=lambda v:v[0])


def report(a, cut):
    m,t,u,e = cut
    keep = a[:,1]>=t if t is not None else np.zeros(len(a),bool)
    return dict(route_accuracy=a[:,0].mean(),accuracy=a[:,2].mean(),brier=a[:,4].mean(),
                route_prediction_accuracy=a[:,5].mean(),threshold=t,calibration_n=m,
                calibration_errors=e,upper=u,accepted=int(keep.sum()),n=len(a),
                route_errors=int((1-a[keep,0]).sum()),answer_errors=int((1-a[keep,5]).sum()))


def run(offset=0):
    model = fit(17+offset)
    output = dict(coef=model.coef_[0].tolist(), intercept=float(model.intercept_[0]),
                  train_depth=3, training_examples=9000, alpha=ALPHA, delta=DELTA, settings=[])
    settings = [(6,2),(9,3),(9,5)]
    family = 2*len(GRID)*len(POLICIES)*len(settings)
    for i,(d,b) in enumerate(settings):
        cal = split(model,offset+100+i,5000,d,b)
        test = split(model,offset+200+i,5000,d,b)
        shifted = split(model,offset+300+i,5000,d,b,True)
        row = dict(depth=d,budget=b,policies={})
        for k in POLICIES:
            cut = calibrate(cal[k],family)
            answer_cut = calibrate(cal[k][:,2:4],family)
            def summary(data):
                out = report(data,cut)
                n,t,u,e = answer_cut
                chosen = data[:,3]>=t if t is not None else np.zeros(len(data),bool)
                out['answer_rule'] = dict(threshold=t,calibration_n=n,calibration_errors=e,
                    upper=u,accepted=int(chosen.sum()),errors=int((1-data[chosen,2]).sum()))
                return out
            row['policies'][k] = dict(test=summary(test[k]),shift=summary(shifted[k]))
        diff = test['entropy'][:,2]-test['epig'][:,2]
        row['paired_accuracy_difference_entropy_minus_epig'] = [float(diff.mean()),float(diff.std(ddof=1)/np.sqrt(len(diff)))]
        output['settings'].append(row)
    return output


if __name__ == '__main__':
    Path(__file__).with_name('results.json').write_text(json.dumps(run(),indent=2)+'\n')
