"""Two historical sources, an unlabelled diagnostic and a robust release rule."""
import sys
from pathlib import Path
import numpy as np
from scipy.stats import beta
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent/'dag'))
from planning import CHILD, SPENT, VALID, MATCH, STOP, terminal_weights

ALPHA = .05
DELTA = .10
# Two source laws x two probes x two tails, two source laws x 12 policies
# x (two coverage tails and one risk tail), 5 targets x two probes x two tails.
TAIL = ALPHA/(2*2*2 + 2*12*3 + 5*2*2)


def interval(count, n):
    if not 0<=count<=n:
        raise ValueError('impossible count')
    lower = beta.ppf(TAIL, count, n-count+1) if count else 0.
    upper = beta.isf(TAIL, count+1, n-count) if count<n else 1.
    return float(lower), float(upper)


def fit_probe(a, b):
    """Input rows are estimated probability masses on (circuit, sensor vector)."""
    if a.shape != b.shape or a.ndim!=2 or a.shape[1]!=64:
        raise ValueError('expected two sensor tables with 64 outcomes per circuit')
    diff = (b-a) @ MATCH.T
    value = np.maximum(diff,0.)
    plan = np.full(value.shape,STOP,dtype=int)
    rows = np.arange(len(a))
    for h in reversed(np.flatnonzero(VALID.any(axis=1))):
        actions = np.flatnonzero(VALID[h])
        future = value[:,CHILD[h,actions]].sum(axis=2)
        best = future.argmax(axis=1)
        improve = future[rows,best]>value[:,h]+1e-14
        value[improve,h] = future[improve,best[improve]]
        plan[improve,h] = actions[best[improve]]
    route = terminal_weights(plan)
    np.testing.assert_allclose(route @ MATCH,1.)
    bit = (route * (diff>0)) @ MATCH
    cost = (route*SPENT) @ MATCH
    assert np.max(cost)<=4 and np.all(np.isin(bit,[0.,1.]))
    np.testing.assert_allclose(np.sum((b-a)*bit),value[:,0].sum(),atol=1e-11)
    return bit.astype(int),cost


def first_probe(a,b):
    # Query sensor zero. The orientation and any dependence on the public
    # circuit are fitted from historical reports.
    children = CHILD[0,0]
    event = (((b-a) @ MATCH[children].T)>0) @ MATCH[children]
    return event.astype(int),np.ones_like(a)


def compatible(a,b,target):
    """Exact projection of two rectangular source bounds and a target interval."""
    lo, hi = 0.,1.
    for slope, rhs in [(b[0]-a[0], target[1]-a[0]),
                       (a[1]-b[1], a[1]-target[0])]:
        if slope>0:
            hi=min(hi, rhs/slope)
        elif slope<0:
            lo=max(lo, rhs/slope)
        elif rhs<0:
            return None
    return (float(lo),float(hi)) if lo<=hi else None


def policy_bounds(plans, observations):
    i, sensor, y, coin = observations
    rows = []
    for weight,l,r in plans:
        pred = np.where(coin<weight, l[i,sensor], r[i,sensor])
        keep = pred>=0
        n, e = int(keep.sum()), int(((pred!=y)&keep).sum())
        c0,c1 = interval(n,len(i))
        risk = interval(e,n)[1]
        rows.append(dict(n=n,wrong=e,cmin=c0,cmax=c1,rmax=risk,
                         gmax=max(c0*(risk-DELTA),c1*(risk-DELTA))))
    return rows


def robust(source_bounds, region, hidden=0.):
    """Optimize the conservative bounds, with mixture weights chosen before use."""
    empty = dict(weights=[], lower=0., slack=None, region=region, hidden=hidden)
    if region is None:
        return empty
    c = np.array([[r['cmin'] for r in row] for row in source_bounds])
    g = np.array([[r['gmax'] for r in row] for row in source_bounds])
    mix = np.array([[1-v,v] for v in region])
    m = c.shape[1]
    # A positive answer policy can be normalized to have total weight one.
    A = np.vstack([np.column_stack((mix @ g,[0.,0.])),
                   np.column_stack((-mix @ c,[1.,1.]))])
    # Tiny extra slack handles the numerical tolerance of the LP solver.
    lp = linprog(np.r_[np.zeros(m),-1.], A_ub=A,
                 b_ub=[-hidden-1e-8,-hidden-1e-8,0.,0.],
                 A_eq=np.r_[np.ones(m),0.][None], b_eq=[1.],
                 bounds=(0.,1.), method='highs')
    if lp.status==2:
        return empty
    if not lp.success:
        raise ArithmeticError(lp.message)
    w = np.maximum(0.,lp.x[:-1])
    w /= w.sum()
    slack = float(np.max(mix @ g @ w)+hidden)
    lower = float(np.min(mix @ c @ w))
    if slack>0. or lower<=0.:
        return empty
    return dict(weights=w.tolist(), lower=lower, slack=slack, region=region, hidden=hidden)
