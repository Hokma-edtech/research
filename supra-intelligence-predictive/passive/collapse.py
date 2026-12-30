"""Passive reduction by equality of conditional cell means."""
import heapq
import numpy as np


def node(gate,left,right):
    """A signed, 1-based int is a leaf. Sort children for exact comparisons."""
    if str(right)<str(left):
        left,right=right,left
    return gate,left,right


def apply(tree,x):
    if isinstance(tree,int):
        return x[:,abs(tree)-1]^(tree<0)
    gate,left,right=tree
    a,b=apply(left,x),apply(right,x)
    return a&b if gate=='and' else a|b


def size(bits):
    return int(np.bitwise_count(bits).sum())


class Stats:
    def __init__(self,x,y):
        x,y=np.asarray(x),np.asarray(y)
        if x.ndim!=2 or min(x.shape)<1 or y.shape!=(len(x),):
            raise ValueError('binary design and labels required')
        if not np.isin(x,(0,1)).all() or not np.isin(y,(0,1)).all():
            raise ValueError('binary data required')
        self.y=np.packbits(y.astype(bool))
        self.one=np.packbits(np.ones(len(y),bool))
        self.totals=(len(y),int(y.sum()))
        self.bits={}
        self.counts={}
        self.trees={}
        for j,b in enumerate(np.packbits(x.astype(bool).T,axis=1)):
            m=size(b)
            k=size(b&self.y)
            positive=k*len(y)>=m*self.totals[1]
            self.add(b if positive else b^self.one,j+1 if positive else -(j+1))

    def add(self,b,tree):
        j=len(self.trees)
        self.bits[j]=b
        self.trees[j]=tree
        self.counts[j]=(size(b),size(b&self.y))
        return j

    def cells(self,i,j):
        joint=self.bits[i]&self.bits[j]
        ij=size(joint),size(joint&self.y)
        n,a=self.counts[i]
        m,b=self.counts[j]
        t,s=self.totals
        h,c=ij
        return tuple(k/u if u else .5 for u,k in (
            (t-n-m+h,s-a-b+c),(n-h,a-c),(m-h,b-c),(h,c)))

    def costs(self,i,j):
        z,u,v,w=self.cells(i,j)
        return max(abs(u-z),abs(v-z)),max(abs(w-u),abs(w-v))


def recover(x,y):
    s=Stats(x,y)
    live=set(s.bits)
    pending=[]
    def offer(i,j):
        a,b=s.costs(i,j)
        heapq.heappush(pending,(min(a,b),i,j,'and' if a<=b else 'or'))
    for i in range(len(live)):
        for j in range(i):
            offer(j,i)
    while len(live)>1:
        _,i,j,gate=heapq.heappop(pending)
        if i not in live or j not in live:
            continue
        live.remove(i)
        live.remove(j)
        bits=s.bits[i]&s.bits[j] if gate=='and' else s.bits[i]|s.bits[j]
        k=s.add(bits,node(gate,s.trees[i],s.trees[j]))
        for u in live:
            offer(u,k)
        live.add(k)
    return s.trees[live.pop()]


def static(x,y):
    """Ablation. Average the initial mixed differences across blocks."""
    s=Stats(x,y)
    d=len(s.trees)
    values=np.zeros((d,d))
    for i in range(d):
        for j in range(i):
            z,u,v,w=s.cells(i,j)
            values[i,j]=values[j,i]=w-u-v+z
    trees=list(s.trees.values())
    blocks=[[i] for i in range(d)]
    while len(blocks)>1:
        pairs=((i,j,values[np.ix_(a,b)].mean()) for i,a in enumerate(blocks)
               for j,b in enumerate(blocks[:i]))
        i,j,e=max(pairs,key=lambda v:abs(v[2]))
        blocks[j].extend(blocks.pop(i))
        trees[j]=node('and' if e>=0 else 'or',trees[j],trees.pop(i))
    return trees[0]
