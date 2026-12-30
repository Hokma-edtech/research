"""Exploratory rare-conjunction recovery. Set OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1."""
from concurrent.futures import ProcessPoolExecutor
from time import process_time
from math import comb, log
from pathlib import Path
import json
import numpy as np
from screen import select, predict

N, D, TEST = 768, 1024, 2048
ALPHA, FLIP = .05, .05
DRAWS = {8:32768, 9:8192, 10:4096, 11:2048, 12:1024, 13:1024}
CAP = 8
ROOT = Path(__file__).resolve().parent


def penalty(d, k, null=FLIP):
    return log(comb(d,k)*2**k*k*(k+1)/ALPHA) / log((1-null)/null)


def apply(bits, rule):
    if not rule:
        return np.zeros(len(bits),dtype=bool)
    idx = np.asarray(rule)
    return (bits[:,idx//2] == idx%2).all(axis=1)


def best_prefix(x, y, proposals):
    """Score each nonempty prefix, using bitsets of covered rows."""
    labels = np.packbits(y)
    literals = np.packbits(np.stack((1-x.T,x.T),axis=1).reshape(-1,len(x)),axis=1)
    pad = len(literals)
    literals = np.vstack((literals,np.zeros_like(literals[0])))
    covered = np.full((len(proposals),len(labels)),255,dtype=np.uint8)
    best, choice = 0., []
    for col in range(proposals.shape[1]):
        rule = proposals[:,col]
        covered &= literals[rule]
        hits = np.bitwise_count(covered & labels).sum(axis=1,dtype=np.int32)
        delta = 2*hits-np.bitwise_count(covered).sum(axis=1,dtype=np.int32)
        i = int(delta.argmax())
        score = delta[i]-penalty(x.shape[1],col+1)
        if score > best and rule[i]!=pad:
            best,choice = float(score), proposals[i,:col+1].tolist()
    return choice,best


def draws(rng, count, m, k):
    """Independent uniform subsets, sampling without replacement within a row."""
    if m < 2*k:
        return np.argpartition(rng.random((count,m)),k-1,axis=1)[:,:k]
    candidates = rng.integers(m,size=(count,k))
    while True:
        repeat = (np.diff(np.sort(candidates,axis=1),axis=1)==0).any(axis=1)
        if not repeat.any():
            return candidates
        candidates[repeat] = rng.integers(m,size=(int(repeat.sum()),k))


def intersection(x,y,rng):
    z = x[y==1]
    d = x.shape[1]
    if len(z)<min(DRAWS):
        return [],0.
    # Literal 2j tests zero and 2j+1 tests one. Favor those frequent among positives.
    signs = np.stack((1-z,z),axis=2).reshape(len(z),2*d)
    order = np.argsort(-signs.sum(axis=0),kind='stable')
    pack = np.packbits(signs[:,order],axis=1)
    order = np.append(order,2*d)
    out = []
    for k, count in DRAWS.items():
        if len(z)<k:
            continue
        for _ in range(count//1024):
            ids = draws(rng,1024,len(z),k)
            common = np.bitwise_and.reduce(pack[ids],axis=1)
            i,j = np.nonzero(np.unpackbits(common,axis=1,count=2*d))
            start = np.cumsum(np.bincount(i,minlength=1024))
            offsets = np.arange(len(i)) - np.r_[0,start[:-1]][i]
            keep = offsets < CAP
            prop = np.full((1024,CAP),2*d,dtype=np.int32)
            prop[i[keep],offsets[keep]] = order[j[keep]]
            out.append(prop)
    return best_prefix(x,y,np.vstack(out))


def beam(x,y,width=16):
    """Independent search using positive overrepresentation, then the identical penalty."""
    cols = np.stack((1-x,x),axis=2).reshape(len(x),-1).astype(np.float32)
    active = np.ones((1,len(x)),np.float32)
    rules = np.empty((1,0),int)
    mu = y.mean()
    if not 0 < mu < 1:
        return [],0.
    for _ in range(CAP):
        size = active @ cols
        pos = (active*y) @ cols
        rate = np.clip(pos/np.maximum(size,1.),mu,.9999999)
        value = pos*np.log(rate/mu)+(size-pos)*np.log((1-rate)/(1-mu))
        for i,row in enumerate(rules):
            value[i,2*(row//2)] = -np.inf
            value[i,2*(row//2)+1] = -np.inf
        chosen = []
        seen = set()
        for ix in np.argsort(-value.ravel(),kind='stable'):
            i,j = divmod(ix,cols.shape[1])
            key = tuple(sorted([*rules[i],j]))
            if key not in seen:
                seen.add(key)
                chosen.append((i,j))
                if len(chosen)==width:
                    break
        parent, literal = np.array(chosen).T
        active = active[parent]*cols[:,literal].T
        rules = np.column_stack([rules[parent],literal])
        # Save the prefixes at each depth even when they leave the beam later.
        if rules.shape[1]==1:
            best = ([],0.)
        candidate = best_prefix(x,y,rules)
        if candidate[1] > best[1]:
            best = candidate
    return best


def lower_bound(m,g,k,d=D,plan=None,weakest=None):
    """Paley-Zygmund lower bound for proposing a clean exact intersection."""
    if plan is None:
        plan = DRAWS
    first, second = 0.,0.
    eligible = [(h,n,comb(g,h)/comb(m,h)) for h,n in plan.items() if h<=g]
    def bad(h):
        first = 0 if weakest is None else max(0,weakest-h)
        return 2.**(1-h)*sum(comb(m-h,j) for j in range(first,m-h+1))/2**(m-h)
    for h,n,ph in eligible:
        a = bad(h)
        first += n*ph*(1-a)**(d-k)
        for l,nl,pl in eligible:
            b = bad(l)
            joint = 0.
            for overlap in range(max(0,h+l-g),min(h,l)+1):
                chance = comb(h,overlap)*comb(g-h,l-overlap)/comb(g,l)
                both = min(a,b,2.**(2-h-l+max(0,overlap-1)))
                joint += chance*(1-a-b+both)**(d-k)
            second += n*(nl-int(h==l))*ph*pl*joint
    return first**2/(first+second) if first else 0.


def trial(seed):
    rng, corr, missing, search = map(np.random.default_rng,np.random.SeedSequence(seed).spawn(4))
    x = rng.integers(2,size=(N+TEST,D),dtype=np.int8)
    idx = 2*corr.choice(D,size=6,replace=False)+corr.integers(2,size=6)
    flip = corr.random(N)<FLIP
    rows = {}
    for case,k in [('signed5',5),('signed6',6),('placebo',5)]:
        truth = (missing.random(len(x))<2.**(-k) if case=='placebo'
                 else apply(x,idx[:k].tolist()))
        y = (truth[:N]^flip).astype(np.int8)
        clean = int(np.sum(truth[:N] & (y==1)))
        outcomes = {}
        for m in ('intersection','beam','hybrid','screen','constant'):
            start = process_time()
            if m=='screen':
                picked,_ = select(x[:N],y)
                pr = predict(x[:N],y,x[N:],picked).astype(bool)
                rule = None
            else:
                if m=='intersection':
                    proposal = intersection(x[:N],y,search)
                    rule = proposal[0]
                elif m=='beam':
                    other = beam(x[:N],y)
                    rule = other[0]
                elif m=='hybrid':
                    rule = max((proposal,other),key=lambda item:item[1])[0]
                else:
                    rule = []
                pr = apply(x[N:],rule)
            elapsed = process_time()-start
            if m=='hybrid':
                elapsed += outcomes['intersection'][4]+outcomes['beam'][4]
            yt = truth[N:]
            same = None if case=='placebo' or rule is None else bool(set(rule)==set(idx[:k]))
            outcomes[m] = [int((pr & yt).sum()),int((pr & ~yt).sum()),int((~pr & yt).sum()),
                           same,round(elapsed,6)]
        bounds = None
        if case!='placebo':
            weak = int((x[:N][y==1][:,idx[:k]//2] == idx[:k]%2).sum(axis=0).min())
            bounds = [weak, lower_bound(int(y.sum()),clean,k),
                      lower_bound(int(y.sum()),clean,k,weakest=weak)]
        rows[case] = [int(y.sum()),clean,outcomes,bounds]
    return [seed,rows]


def summarize(rows):
    report = {}
    for case in ('signed5','signed6','placebo'):
        case_rows = [r[1][case] for r in rows]
        scores = {}
        for m in case_rows[0][2]:
            ms = [s[2][m] for s in case_rows]
            tp,fp,fn = np.sum([e[:3] for e in ms],axis=0).tolist()
            scores[m] = dict(tp=tp,fp=fp,fn=fn,precision=tp/(tp+fp) if tp+fp else None,
                             recall=tp/(tp+fn),error=(fp+fn)/(TEST*len(rows)),
                             exact=sum(e[3] for e in ms) if ms[0][3] is not None else None,
                             mean_cpu=np.mean([e[4] for e in ms]))
        report[case] = scores
    return report


if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=2) as pool:
        rows = list(pool.map(trial,range(736001,736025)))
    report = summarize(rows)
    print(report,flush=True)
    (ROOT/'rare.json').write_text(json.dumps(dict(summary=report,draws=DRAWS,raw=rows),
                                 separators=(',',':'))+'\n')
