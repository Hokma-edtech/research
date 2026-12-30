"""Learn scalar representations from one block and select a split on another."""
import sys
from pathlib import Path
from dataclasses import dataclass
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'discovery'))
from discover import fit_rule,expand

NAMES=('mean','positive_square','negative_square','spectral_contrast','quadratic','coordinate_contrast')


@dataclass
class Map:
    mean: np.ndarray
    positive: np.ndarray
    negative: np.ndarray
    matrix: np.ndarray

    def transform(self,x):
        a=(x@self.positive)**2
        b=(x@self.negative)**2
        diag=np.diag(self.matrix)
        return np.column_stack((x@self.mean,a,b,a-b,
            np.einsum('ij,ij->i',x@self.matrix,x),
            x[:,diag.argmax()]**2-x[:,diag.argmin()]**2))


def learn(x,y):
    """Only two most frequent labels are used in the contrast. Ties by index."""
    ids=np.argsort(-np.bincount(y,minlength=16),kind='stable')[:2]
    g=(y==ids[0]).astype(float)-(y==ids[1])
    mu=(g@x)/len(x)
    cov=((x.T*g)@x-g.sum()*np.eye(x.shape[1]))/len(x)
    cov=(cov+cov.T)/2
    _,vectors=np.linalg.eigh(cov)
    return Map(mu,vectors[:,-1],vectors[:,0],cov)


def dictionary(x,old):
    return expand(x,6) if old else x


@dataclass
class Classifier:
    transform: Map
    rule: object
    old: bool

    def predict(self,x):
        if self.rule.axis<len(NAMES):
            return self.rule.predict(self.transform.transform(x))
        features=dictionary(x,self.old)
        return np.where(features[:,self.rule.axis-len(NAMES)]<=self.rule.cut,
                        self.rule.left,self.rule.right)

    @property
    def selected(self):
        return NAMES[self.rule.axis] if self.rule.axis<len(NAMES) else 'original'


def fit(x,y,old=True,permute=None):
    """A is the first half in audit order. B is used only for cut and rule selection."""
    k=len(x)//2
    if k<2:
        raise ValueError('at least four cases')
    contrast=y[:k] if permute is None else permute.permutation(y[:k])
    transform=learn(x[:k],contrast)
    candidates=np.column_stack([transform.transform(x[k:]),dictionary(x[k:],old)])
    rule=fit_rule(candidates,y[k:])
    return Classifier(transform,rule,old)
