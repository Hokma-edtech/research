"""Online comparison by random paired audits, with no access to unaudited losses."""
import math
import numpy as np


def information(u):
    """KL of a sign with mean u against a fair sign."""
    if u == 1:
        return math.log(2.)
    return ((1+u)*math.log1p(u)+(1-u)*math.log1p(-u))/2


def radius(x):
    if x >= math.log(2.):
        return 1.
    if x <= 0:
        return 0.
    lo,hi=0.,1.
    for _ in range(70):
        mid=(lo+hi)/2
        if information(mid)<x:
            lo=mid
        else:
            hi=mid
    return hi


def gate_rates(horizon,p,alpha):
    # Allocate half of the relative test to the horizon-optimal linear bet.
    u=radius(math.log(2/alpha)/(p*horizon))
    return np.array([u,.5,.9])


def relative_stop(audited_gap,p,alpha=.05):
    """Rows are streams. Columns are rounds. Gaps on unaudited rounds are zero.
    Returns first crossing in one-based time, or T+1. Used only from next round.
    """
    horizon=audited_gap.shape[1]
    logs=np.full_like(audited_gap,-np.inf,dtype=float)
    for bet,weight in zip(gate_rates(horizon,p,alpha),(.5,.25,.25)):
        with np.errstate(divide='ignore'):
            wealth=np.cumsum(np.log1p(bet*np.clip(audited_gap,-1,1)),axis=1)
        logs=np.logaddexp(logs,wealth+math.log(weight))
    return first(logs>=math.log(1/alpha))


def first(cross):
    return np.where(cross.any(axis=1),cross.argmax(axis=1)+1,cross.shape[1]+1)


def absolute_stop(hits,p,alpha=.05):
    """Original 20-start monitor rescaled to T, computed by a linear recurrence."""
    n,T=hits.shape
    starts=np.arange(20)*T//20
    alts=np.array([.08,.15,.25,.45,.75])
    state=np.zeros((n,len(alts)))
    cross=np.zeros((n,T),bool)
    active=0
    for t in range(T):
        count=int(np.sum(starts==t))
        active+=count
        state+=count
        state*=np.where(hits[:,t,None],alts/(p*.05),(1-alts)/(1-p*.05))
        # A single component over 100/alpha already implies a crossing.
        np.minimum(state,1e50,out=state)
        cross[:,t]=state.sum(axis=1)+(20-active)*len(alts)>=100/alpha
    return first(cross)


def schedule(T,p,prior,switches=1):
    gamma=min(.5,(switches+1)/T)
    D=-math.log(min(prior))-switches*math.log(gamma*min(prior))-(T-1)*math.log1p(-gamma)
    return gamma,math.sqrt(8*D/(p*T)),D


def tracking_step(w,loss,audit,prior,gamma,eta):
    # Unobserved inputs can be NaN. An unaudited round redistributes only.
    u=w*np.exp(-eta*np.where(audit[:,None],loss,0.))
    u/=u.sum(axis=1,keepdims=True)
    return (1-gamma)*u+gamma*prior
