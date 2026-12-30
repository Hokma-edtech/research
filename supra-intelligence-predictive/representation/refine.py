"""Search around a pair of orthonormal directions using the proposal sample only."""
import numpy as np
from dataclasses import dataclass
from features import learn,fit_rule,expand


def orthogonalize(pairs):
    a=pairs[:,0,:]
    b=pairs[:,1,:]
    u=a/np.linalg.norm(a,axis=1,keepdims=True)
    v=b-(b*u).sum(axis=1,keepdims=True)*u
    return np.stack([u,v/np.linalg.norm(v,axis=1,keepdims=True)],axis=1)


def contrast(x,pair):
    a,b=pair
    return (x@a)**2-(x@b)**2


def improve(x,y,initial,rng):
    """Keep the best training score at every step. No evaluation labels are used."""
    k,d=x.shape
    labels=np.argsort(-np.bincount(y,minlength=16),kind='stable')[:2]
    g=(y==labels[0]).astype(float)-(y==labels[1])
    pair=initial.copy()
    if np.all(g==1):
        return pair
    count=int(np.ceil(np.log(k+1)**2))
    score=float(g@np.where(contrast(x,pair)>0,1.,-1.))
    for s in range(int(np.ceil(np.log2(k)))+1):
        scale=2.**(-s)
        for _ in range(4):
            noise=rng.normal(size=(count,2,d))
            cand=orthogonalize(pair[None]+noise*(scale/np.sqrt(d)))
            u=x@cand[:,0,:].T
            v=x@cand[:,1,:].T
            scores=g@np.where(u*u>v*v,1.,-1.)
            i=int(scores.argmax())
            if scores[i]>score:
                score=float(scores[i])
                pair=cand[i]
    return pair


@dataclass
class Refined:
    raw: object
    pair: np.ndarray
    rule: object

    def predict(self,x):
        r=self.rule
        if r.axis==0:
            s=contrast(x,self.pair)
        elif r.axis<=6:
            s=self.raw.transform(x)[:,r.axis-1]
        else:
            s=expand(x,6)[:,r.axis-7]
        return np.where(s<=r.cut,r.left,r.right)


def train(x,y,rng):
    k=len(y)//2
    initial=learn(x[:k],y[:k])
    pair=improve(x[:k],y[:k],np.stack([initial.positive,initial.negative]),rng)
    test=x[k:]
    values=np.column_stack([contrast(test,pair),initial.transform(test),expand(test,6)])
    return Refined(initial,pair,fit_rule(values,y[k:]))
