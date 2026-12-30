"""Exact weighted evidence certificates for nested threshold decisions."""
from pathlib import Path
from fractions import Fraction as F
from math import lcm
import json
import numpy as np
from scipy.optimize import linprog, milp, LinearConstraint, Bounds
from scipy.sparse import coo_matrix, eye, hstack, vstack
from scipy.stats import rankdata

HERE=Path(__file__).resolve().parent


def table():
    """Read the same ranked prefixes as ../audits/shared.py without native code."""
    root=HERE.parent/'multimodel'
    models=json.loads((root/'sources.json').read_text())['models']
    entries={}
    for i in (1,2,3):
        entries.update(json.loads((root/f'batch{i}.json').read_text()))
    x=np.array([entries[m['label']] for m in models])
    tie=np.random.default_rng(39413).permutation(x.shape[1])
    ranks=np.array([np.lexsort((tie,rankdata(row[:,1:],axis=0).mean(axis=1))).argsort()
                    for row in x])
    return ranks,x[:,:,0].astype(int),x[:,:,1].astype(int)


def system(rank,truth,sizes):
    """One column per grade, ordered first by model then by issue."""
    m,d=rank.shape
    rows=[]
    cols=[]
    demand=[]
    for i in range(m):
        for n in sizes:
            bad=(rank[i]<n)&(truth[i]==0)
            positive=bad.sum()<=n//10
            witness=(rank[i]<n)&(truth[i]==1) if positive else bad
            rows.extend([len(demand)]*int(witness.sum()))
            cols.extend((i*d+np.flatnonzero(witness)).tolist())
            demand.append(n-n//10 if positive else n//10+1)
    a=coo_matrix((np.ones(len(rows),int),(rows,cols)),shape=(len(demand),m*d)).tocsr()
    return a,np.array(demand)


class Problem:
    def __init__(self,a,b,grade,opening):
        self.m,self.d=grade.shape
        self.grade=grade.ravel()
        self.opening=opening
        self.a,self.b=a,b
        self.cols=np.flatnonzero(np.asarray(a.sum(axis=0)).ravel())
        p=len(self.cols)
        gate=coo_matrix((np.ones(p),(np.arange(p),self.cols%self.d)),shape=(p,self.d))
        self.mat=vstack([hstack([-a[:,self.cols],coo_matrix((len(b),self.d))]),
                         hstack([eye(p),-gate])]).tocsr()
        self.rhs=np.r_[-b,np.zeros(p)]

    def prices(self,s,fixed=None):
        objective=np.r_[self.grade[self.cols]*s.denominator,self.opening*s.numerator]
        bounds=np.tile([0,1],(len(objective),1))
        if fixed is not None:
            j,v=fixed
            bounds[len(self.cols)+j]=v
        result=linprog(objective,A_ub=self.mat,b_ub=self.rhs,bounds=bounds)
        if not result.success:
            raise ArithmeticError(result.message)
        return [str(F(float(-v)).limit_denominator(10000))
                for v in result.ineqlin.marginals[:len(self.b)]]

    def solve(self,scale):
        """LP proposes rational prices. Integers alone check the lower bound."""
        w=F(scale)
        g=self.grade*w.denominator
        c=self.opening*w.numerator
        prices=np.r_[g[self.cols],c]
        ans=linprog(prices,A_ub=self.mat,b_ub=self.rhs,bounds=(0.,1.),method='highs')
        if not ans.success:
            raise ArithmeticError(ans.message)
        dual=[F(float(-v)).limit_denominator(10000) for v in ans.ineqlin.marginals[:len(self.b)]]
        z=ans.x
        if np.abs(z-np.rint(z)).max()>1e-6:
            mip=milp(prices,integrality=1,bounds=Bounds(0,1),
                     constraints=LinearConstraint(self.mat,-np.inf,self.rhs),
                     options={'mip_rel_gap':0.})
            if not mip.success:
                raise ArithmeticError(mip.message)
            z=mip.x
        cells=self.cols[z[:len(self.cols)]>.5]
        cert=dict(scale=str(w),prices=[str(v) for v in dual],cells=cells.tolist())
        cert['proof']=self.verify(cert)
        return cert

    def verify(self,cert,fixed=None):
        """Pure integer bound on a fixed table. Never trust LP or MIP status."""
        idx=np.array(cert['cells'],int)
        assert len(set(idx))==len(idx) and min(idx)>=0 and max(idx)<len(self.grade)
        assert np.all(self.a[:,idx].sum(axis=1).A1>=self.b)
        used=np.unique(idx%self.d)
        s=F(cert['scale'])
        v=list(map(F,cert['prices']))
        assert len(v)==len(self.b) and min(v)>=0 and s>=0
        den=lcm(*(p.denominator for p in v))
        assert den<10**7 and max(v)*den*len(v)<2**50
        alpha=np.array([int(p*den) for p in v],np.int64)
        # Bound both total price rewards and all scaled cost terms in int64.
        assert int(max(alpha))*max(int(self.b.sum()),int(self.a.nnz))<2**60
        assert den*(s.denominator*int(self.grade.sum())+
                    s.numerator*int(self.opening.sum()))<2**60
        charge=(self.a.T@alpha-self.grade*s.denominator*den).reshape(self.m,-1)
        profit=np.maximum(charge,0).sum(axis=0)-self.opening*s.numerator*den
        rewards=np.maximum(profit,0)
        if fixed is not None:
            j,opened=fixed
            assert 0<=j<self.d and opened in (0,1)
            rewards[j]=profit[j]*opened
        lower=F(int(self.b@alpha-rewards.sum()),den)
        g=int(self.grade[idx].sum())
        c=int(self.opening[used].sum())
        upper=g*s.denominator+c*s.numerator
        return dict(grades=len(idx),issues=len(used),grade_cost=g,opening_cost=c,
                    lower=str(lower/s.denominator),upper=str(F(upper,s.denominator)),
                    exact=(upper-1<lower and (fixed is not None or lower<=upper)))


def historical():
    rank,y,calls=table()
    a,b=system(rank,y,(125,250,375,500))
    return Problem(a,b,1+calls//25,1+np.median(calls,axis=0).astype(int)//25)
