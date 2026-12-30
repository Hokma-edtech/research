"""Rule synthesis on completed audit blocks. Times are zero based."""
from dataclasses import dataclass
from itertools import combinations
import numpy as np

M0=32
LABELS=16


def expand(z,degree=2):
    """Square-free monomials in degree order."""
    return np.column_stack([z]+[z[:,cols].prod(axis=1) for k in range(2,degree+1)
                                for cols in combinations(range(z.shape[1]),k)])


@dataclass(frozen=True)
class Rule:
    axis: int
    cut: float
    left: int
    right: int

    def predict(self,x):
        return np.where(x[:,self.axis]<=self.cut,self.left,self.right)


def fit_rule(x,y):
    """Exact multiclass ERM over constants and thresholds at observations."""
    m,d=x.shape
    if m==0 or len(y)!=m:
        raise ValueError('A nonempty labelled sample is needed')
    counts=np.bincount(y,minlength=LABELS)
    c=int(counts.argmax())
    constant=Rule(0,0.,c,c)
    if counts[c]==m:
        return constant
    idx=np.argsort(x.T,axis=1,kind='stable')
    values=np.take_along_axis(x.T,idx,axis=1)
    left=np.eye(LABELS,dtype=np.int32)[y[idx]].cumsum(axis=1,dtype=np.int32)
    right=counts-left
    gain=left.max(axis=2)+right.max(axis=2)
    gain[:,:-1][values[:,:-1]==values[:,1:]]=0
    j,i=np.unravel_index(gain.argmax(),gain.shape)
    if gain[j,i]<=counts[c]:
        return constant
    return Rule(int(j),float(values[j,i]),int(left[j,i].argmax()),int(right[j,i].argmax()))


def births(x,audit,observed,m0=M0):
    """observed contains audit labels only, in order. Never uses a future label."""
    times=np.flatnonzero(audit)
    if len(times)!=len(observed):
        raise ValueError('Supply exactly one label per audit')
    for end in range(m0,len(times)+1,m0):
        available=int(times[end-1])+1
        if available>=len(x):
            break
        size=m0
        while end%size==0:
            yield available,size,fit_rule(x[times[end-size:end]],observed[end-size:end])
            size*=2


def plan(T,p,segments=4,m0=M0):
    scales=max(0,(T//m0).bit_length())
    cap=17+sum(T//(m0*2**k) for k in range(scales))
    switches=min(T-1,segments*scales)
    gamma=min(.5,(switches+1)/T)
    vmin=min(.1/30, .5/max(1,cap-17))
    D=np.log(150)+switches*np.log(1/(gamma*vmin))-(T-1)*np.log1p(-gamma)
    eta=np.sqrt(8*D/(p*T))
    return dict(cap=cap,switches=switches,gamma=gamma,eta=float(eta),D=float(D))


def tracker(loss,available,audit,setup):
    """Return weights at prediction time. Loss is masked before any update."""
    T,k=loss.shape
    initial=int(np.sum(available==0))
    if initial not in (16,17) or k>setup['cap'] or np.any(np.diff(available)<0) or np.any(available[:initial]!=0):
        raise ValueError('Invalid slot schedule')
    prior=np.r_[.45,np.full(15,.1/15),.45]
    rates=setup['gamma']
    if initial==16:
        prior=np.r_[.90,np.full(15,.10/15)]
    w=np.zeros((T,k))
    w[0,:initial]=prior
    if T<2:
        return w
    sizes=np.searchsorted(available,np.arange(T),side='right')
    update=np.exp(-setup['eta']*np.where(audit[:,None] & (available[None,:]<=np.arange(T)[:,None]),loss,0.))
    for t in range(1,T):
        post=w[t-1]*update[t-1]
        w[t]=post*((1-rates)/post.sum())
        n=sizes[t]-initial
        w[t,:initial]+=rates*(.5 if n else 1.)*prior
        if n:
            w[t,initial:initial+n]+=rates*.5/n
    return w
