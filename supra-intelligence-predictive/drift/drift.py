"""Finite-table mixture rejection and sensitivity analysis on held-out repositories."""
from fractions import Fraction as F
from pathlib import Path
import json
import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent/'multimodel'
EPS = (0.,.02,.10)
SCALE = 1000000


def read():
    ids = (SOURCE/'ids.txt').read_text().splitlines()
    repos = np.array([name.rsplit('-',1)[0] for name in ids])
    raw = {}
    for i in range(1,4):
        raw.update(json.loads((SOURCE/f'batch{i}.json').read_text()))
    assert len(ids)==len(set(ids))==500 and len(set(repos))==12 and len(raw)==11
    return repos, {k:np.array(v) for k,v in sorted(raw.items())}


def bins(source, target):
    thresholds = np.quantile(source, [.25,.5,.75], axis=0)
    def code(x):
        ij = (x[:,None,:] > thresholds).sum(axis=1)
        return ij[:,0]*4+ij[:,1]
    return code(source),code(target)


def counts(z, units, cells):
    return np.stack([np.bincount(z[units==r], minlength=cells) for r in np.unique(units)])


def normalize(x):
    return x / x.sum(axis=1,keepdims=True)


def solve(c, aub, bub, aeq, beq, bounds=(0.,None)):
    result=linprog(c,A_ub=aub,b_ub=bub,A_eq=aeq,b_eq=beq,bounds=bounds,
                   method='highs', options={'primal_feasibility_tolerance':1e-9,
                                            'dual_feasibility_tolerance':1e-9})
    if not result.success:
        raise RuntimeError(result.message)
    return result


def distance(source, target):
    # min sum of positive residuals. The matching dual is a bounded test.
    q,p = normalize(source), target/target.sum()
    n,d = q.shape
    result=solve(np.r_[np.zeros(n),np.ones(d)], np.column_stack([-q.T,-np.eye(d)]),
                 -p, np.r_[np.ones(n),np.zeros(d)][None],[1.])
    f = np.clip(-result.ineqlin.marginals,0,1)
    weights=np.maximum(result.x[:n],0)
    weights/=weights.sum()
    assert np.isclose(result.fun,p@f-max(q@f),atol=1e-8)
    assert np.isclose(result.fun,.5*np.abs(p-weights@q).sum(),atol=1e-8)
    return float(result.fun), f, weights


def gap(source,target,witness):
    # Rational arithmetic on integer histogram counts, independent of LP tolerances.
    def mean(row):
        return F(sum(int(a)*int(b) for a,b in zip(row,witness)),int(row.sum())*SCALE)
    return mean(target)-max(map(mean,source))


def check_distance(source,target):
    d,f,w = distance(source,target)
    witness=np.rint(f*SCALE).astype(int)
    lower=gap(source,target,witness)
    assert float(lower) <= d+1e-9 and d-float(lower) < 1.01e-6
    return d, witness.tolist(), lower


def coarse(table):
    return table.reshape(-1,2,2,2,2).sum(axis=(2,4)).reshape(-1,4)


def interval(q, p, radius, accept):
    # q[j,z,0] is source failure mass. p[z] is the held-out visible mass.
    n,d,_=q.shape
    coverage=p@accept
    if coverage<=0:
        return None
    # Target joint mass is (e_z, p_z - e_z), with 0 <= e_z <= p_z.
    signs=np.zeros((2*d,d))
    signs[::2]=np.eye(d)
    signs[1::2]=-np.eye(d)
    rhs=np.zeros(2*d)
    rhs[1::2]=-p
    aub=np.column_stack([-q.reshape(n,-1).T, signs, -np.eye(2*d)])
    aub=np.vstack([aub,np.r_[np.zeros(n+d),np.ones(2*d)]])
    bounds=[(0.,1.)]*n + [(0.,x) for x in p] + [(0.,1.)]*(2*d)
    c=np.r_[np.zeros(n),accept,np.zeros(2*d)]
    args=(aub,np.r_[rhs,radius+1e-10],np.r_[np.ones(n),np.zeros(3*d)][None],[1.],bounds)
    lo,hi=solve(c,*args), solve(-c,*args)
    for result in (lo,hi):
        w=result.x[:n]
        e=result.x[n:n+d]
        assert .5*np.abs(np.column_stack([e,p-e])-np.einsum('j,jdc->dc',w,q)).sum()<=radius+1e-7
    return [max(0.,float(lo.fun/coverage)),min(1.,float(-hi.fun/coverage))]


def diagnose(train_x,train_y,units,test_x):
    z,u = bins(train_x,test_x)
    a=counts(z,units,16)
    b=np.bincount(u,minlength=16)
    d,w,low=check_distance(a,b)
    dc,wc,lc=check_distance(coarse(a),coarse(b)[0])
    assert dc <= d+1e-8
    labelled=counts(z*2+train_y,units,32)
    q=normalize(labelled).reshape(len(a),16,2)
    p=b/b.sum()
    accept=(np.arange(16)%4 < 2)
    ranges=[interval(q,p,d+eps,accept) for eps in EPS]
    return dict(n=len(test_x),d=d,w=w,gap=str(low),coarse=dc,cw=wc,cgap=str(lc),
                accepted=int(b[accept].sum()),risk=ranges), labelled,u


def fold(rows,repos,heldout):
    train=repos!=heldout
    rec,q,z=diagnose(rows[train,1:], rows[train,0].astype(int), repos[train], rows[~train,1:])
    # No target grades above this line.
    y=rows[~train,0].astype(int)
    labelled=np.bincount(z*2+y,minlength=32)
    rec['joint']=distance(q,labelled)[0]
    rec['errors']=int((1-y[z%4 < 2]).sum())
    assert rec['joint'] >= rec['d']-1e-8
    return rec



def coarse_check(rows,repos,r):
    train = repos!=r
    z,u = bins(rows[train,1:],rows[~train,1:])
    z,u = (z//8)*2 + (z%4)//2, (u//8)*2 + (u%4)//2
    units = repos[train]
    a,b = counts(z,units,4), np.bincount(u,minlength=4)
    d,_,w = distance(a,b)
    if d>1e-8:
        return None
    # Recover rational weights and verify the entire certificate exactly.
    weights=[F(float(m)).limit_denominator(10**9) for m in w]
    assert sum(weights)==1 and min(weights)>=0
    for j in range(4):
        assert sum(f*F(int(row[j]),int(row.sum())) for f,row in zip(weights,a)) == F(int(b[j]),int(b.sum()))
    q=counts(z*2+rows[train,0].astype(int),units,8)
    bounds=interval(normalize(q).reshape(-1,4,2), b/b.sum(), 0.,np.array([1,0,1,0]))
    # Reveal the target labels only now.
    t=np.bincount(u*2+rows[~train,0].astype(int),minlength=8)
    joint,f,lower=check_distance(q,t)
    return dict(weights={i:str(v) for i,v in enumerate(weights) if v},
                risk=bounds,joint=joint,w=f,gap=str(lower))


def summarize(rs):
    a=[r for r in rs if r['accepted']]
    out=dict(folds=len(rs), exact_rejections=sum(F(r['gap'])>0 for r in rs),
             coarse_rejections=sum(F(r['cgap'])>0 for r in rs),
             median_tv=float(np.median([r['d'] for r in rs])),
             min_tv=min(r['d'] for r in rs), max_tv=max(r['d'] for r in rs),
             median_joint=float(np.median([r['joint'] for r in rs])),
             median_excess=float(np.median([r['joint']-r['d'] for r in rs])),
             retained_folds=len(a), accepted=sum(r['accepted'] for r in a),
             errors=sum(r['errors'] for r in a), scenarios=[])
    for j,eps in enumerate(EPS):
        stats = dict(extra=eps,
                     joint_compatible=sum(r['joint']<=r['d']+eps+1e-7 for r in rs))
        for flip in (0.,.1,.3):
            observed=[flip+(1-2*flip)*r['errors']/r['accepted'] for r in a]
            lo,hi=np.array([r['risk'][j] for r in a]).T
            stats['flip_'+str(flip)]=dict(
                outside=int(((observed>hi+1e-7)|(observed<lo-1e-7)).sum()),
                too_high=int((observed>hi+1e-7).sum()),
                over_10pct=int((np.array(observed)>.10+1e-7).sum()))
        stats.update(median_width=float(np.median(hi-lo)),upper_le_10=int((hi<=.1+1e-7).sum()),
                     upper_le_20=int((hi<=.2+1e-7).sum()))
        out['scenarios'].append(stats)
    return out


def run():
    repos,data=read()
    names=sorted(set(repos))
    records=[fold(rows,repos,r) for rows in data.values() for r in names]
    cases={}
    for i,rec in enumerate(records):
        if rec['coarse']<1e-8:
            cases[i]=coarse_check(list(data.values())[i//len(names)],repos,names[i%len(names)])
    stats=summarize(records)
    large=summarize([r for r in records if r['n']>=20])
    # Full integer witnesses. Numerical LP scores are rounded only after analysis.
    def rounded(z):
        if isinstance(z, float):
            return round(z,8)
        if isinstance(z,list):
            return list(map(rounded,z))
        if isinstance(z,dict):
            return {k:rounded(v) for k,v in z.items()}
        return z
    report=rounded(dict(models=list(data),repositories=names,scale=SCALE,extra=EPS,
                        overall=stats,at_least_20=large,records=records,coarse_passes=cases))
    (ROOT/'results.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
    print(json.dumps([stats,large],indent=1))


if __name__=='__main__':
    run()

