"""Known source laws only. Full transcript triangular discrimination."""
import json
import numpy as np
from certified import ROOT, MATCH, CHILD, VALID, SPENT, STOP, terminal_weights
from validation import setup
from circuits import Law


def solve(a,b,w):
    """Two normalized source laws over the public index and sensor vector."""
    if a.shape!=b.shape or a.ndim!=2 or a.shape[1]!=64:
        raise ValueError('invalid shape')
    for p in (a,b):
        if np.any(p<0) or not np.isclose(p.sum(),1):
            raise ValueError('supply a probability distribution')
    x,y=a@MATCH.T,b@MATCH.T
    mass=(1-w)*x+w*y
    if np.any((mass==0)&(x!=y)):
        raise ValueError("undefined endpoint, use common support")
    ratio=np.divide(y-x,mass,out=np.zeros_like(x),where=mass>0)
    stop=(y-x)*ratio
    value=stop.copy()
    plan=np.full(stop.shape,STOP,dtype=int)
    row=np.arange(len(x))
    for h in np.flatnonzero(VALID.any(axis=1))[::-1]:
        actions=np.flatnonzero(VALID[h])
        next_value=value[:,CHILD[h,actions]].sum(axis=2)
        best=next_value.argmax(axis=1)
        gain=next_value[row,best]>value[:,h]
        value[gain,h]=next_value[row[gain],best[gain]]
        plan[gain,h]=actions[best[gain]]
    route=terminal_weights(plan)
    np.testing.assert_allclose(route@MATCH,1)
    score=(route*ratio)@MATCH
    cost=(route*SPENT)@MATCH
    assert cost.max()<=4
    info=float(value[:,0].sum())
    deriv=-float(((b-a)*score**2).sum())
    np.testing.assert_allclose([(a*score).sum(),(b*score).sum()],
                               [-w*info,(1-w)*info],atol=1e-12)
    return info,deriv,score,cost


def optimal(a,b):
    info,deriv,score,cost=solve(a,b,.5)
    return info/4,score/2,cost


def saddle(a,b):
    """Optimize the worst-case variance. Here both sources have common support."""
    lo,hi=0.,1.
    left,right=solve(a,b,lo),solve(a,b,hi)
    if left[0]==0:
        raise ValueError("no informative probe")
    if left[1]>=0:
        hi,right=lo,left
    elif right[1]<=0:
        lo,left=hi,right
    else:
        for _ in range(46):
            w=(lo+hi)/2
            mid=solve(a,b,w)
            if mid[1]<0:
                left,lo=mid,w
            else:
                right,hi=mid,w
    # Use each probe's own centring and denominator even across a kink.
    dl,dr=left[1]/left[0]**2,right[1]/right[0]**2
    weight=dr/(dr-dl) if dl<0<dr else 1.
    w=(lo+hi)/2
    lower=1/solve(a,b,w)[0]  # lower bound on reciprocal of minimum information
    va=vb=0.
    for mass,center,(info,_,score,cost) in [(weight,lo,left),(1-weight,hi,right)]:
        va+=mass*float((a*(score/info)**2).sum())
        vb+=mass*float((b*(score/info)**2).sum())
    return dict(center=w,left_fraction=weight,bracket=[lo,hi],
                lower_asymptotic=lower,upper_all_n=max(va,vb),
                info_left=left[0],info_right=right[0])


def run():
    data,_=setup()
    a,b=[law.joint(data).sum(axis=2)/len(data.tables)
         for law in (Law(),Law(1.3,-.5,.15,.08))]
    lam,z,cost=optimal(a,b)
    out=dict(global_design=saddle(a,b),information=lam,fisher_at_half=4*lam,tests=[])
    for w in (0.,.25,.5,.75,1.):
        mass=a*(1-w)+b*w
        mean=(mass*z).sum()
        var=(mass*(z-mean)**2).sum()
        out['tests'].append(dict(w=w,expectation=.5+mean/(2*lam),
                    mse_unclipped=var/(4*8192*lam**2),mean_cost=(mass*cost).sum()))
    return out


if __name__=='__main__':
    out=run()
    print(out)
    (ROOT/'information.json').write_text(json.dumps(out,indent=2)+'\n')
