"""Reconstruction from final output calls."""
from itertools import combinations, product
from math import comb, prod
import numpy as np


class Incompatible(ValueError):
    """A failed consistency check."""


def bound(n,q):
    base=1+n*(q-1)+comb(n,2)*(q-1)**2
    return base+2*sum((2*j-2).bit_length() for j in range(2,n))


def evaluate(t,channels,x):
    if isinstance(t,int):
        return channels[t,x[:,t]]
    l,r,h=t
    return h[evaluate(l,channels,x),evaluate(r,channels,x)]


def clades(t,out):
    if isinstance(t,int):
        return frozenset([t])
    s=clades(t[0],out)|clades(t[1],out)
    out.add(s)
    return s


def shapes(t):
    out=set()
    clades(t,out)
    return out


def associative(h):
    a,b,c=np.indices((len(h),)*3)
    return np.array_equal(h[h[a,b],c],h[a,h[b,c]])


def candidate_edges(tree):
    # The clade below an edge uniquely names it, including the stem.
    pivots=[]
    def visit(t):
        if isinstance(t,int):
            return {frozenset([t])},t
        l,i=visit(t[0])
        r,j=visit(t[1])
        pivots.append((l,r,i,j))
        return l|r|{max(l,key=len)|max(r,key=len)},min(i,j)
    edges,_=visit(tree)
    return edges,pivots

def build(k,triple):
    """Insert blocks in order. triple(i,j,x) returns the outgroup."""
    t=(0,1)
    for x in range(2,k):
        active,pivots=candidate_edges(t)
        while len(active)>1:
            for l,r,i,j in pivots:
                buckets=(active&l,active&r,active-l-r)
                if max(map(len,buckets)) <= (len(active)+1)//2:
                    break
            else:
                raise AssertionError('missing balanced edge separator')
            odd=triple(i,j,x)
            active=buckets[(j,i,x).index(odd)]
            if not active:
                raise Incompatible('contradictory rooted triples')
        edge=next(iter(active))
        def graft(u):
            if isinstance(u,int):
                return ((u,x) if frozenset([u])==edge else u),frozenset([u])
            a,p=graft(u[0])
            b,q=graft(u[1])
            return (((a,b),x) if p|q==edge else (a,b)),p|q
        t=graft(t)[0]
    return t


def root_blocks(indices,colors):
    for code in sorted({colors[indices[0],j] for j in indices[1:]}):
        unseen=set(indices)
        groups=[]
        while unseen:
            queue=[min(unseen)]
            unseen.remove(queue[0])
            component=[]
            while queue:
                i=queue.pop()
                component.append(i)
                more={j for j in unseen if colors[i,j]!=code}
                unseen-=more
                queue.extend(more)
            groups.append(sorted(component))
        if len(groups)>1:
            return groups,code
    raise Incompatible('pair data admit no root partition')

class Reconstruction:
    def __init__(self,reference,q,read,use_triples=True,compact=False,fixed=False):
        self.ref=tuple(map(int,reference))
        self.q=q
        self.read=read
        self.use_triples=use_triples
        n=len(self.ref)
        if q<2 or n<2 or any(z not in range(q) for z in self.ref):
            raise ValueError('invalid alphabet or reference')
        self.log={}
        self.e=self.ask({})
        self.unary=np.full((n,q),-1,dtype=int)
        self.options=[[v for v in range(q) if v!=self.ref[i]] for i in range(n)]
        for i,opts in enumerate(self.options):
            self.unary[i,self.ref[i]]=self.e
            for z in (opts[:-1] if compact else opts):
                self.unary[i,z]=self.ask({i:z})
            if compact:
                missing=set(range(q))-set(self.unary[i])
                if len(missing)!=1:
                    raise Incompatible('repeated unary value')
                self.unary[i,opts[-1]]=missing.pop()
        self.fixed=fixed
        if any(sorted(row)!=list(range(q)) for row in self.unary):
            raise Incompatible('the reference does not give bijective unary slices')
        self.inv=np.argsort(self.unary,axis=1)
        self.pair={}
        self.colors={}
        self.tables={}
        for i,j in combinations(range(n),2):
            h=np.array([[b if a==self.e else a if b==self.e else
                         self.ask({i:self.inv[i,a],j:self.inv[j,b]})
                         for b in range(q)] for a in range(q)])
            code=min(tuple(h.flat),tuple(h.T.flat))
            self.tables[code]=np.array(code).reshape(q,q)
            self.pair[i,j],self.pair[j,i]=h,h.T
            self.colors[i,j]=self.colors[j,i]=code
        self.base=len(self.log)
        self.count=1
        self.comparisons=0
        self.tree=self.reconstruct(list(range(n)))

    def ask(self,changes):
        row=list(self.ref)
        for i,v in changes.items():
            row[i]=int(v)
        key=tuple(row)
        if key not in self.log:
            y=self.read(key)
            if y not in range(self.q):
                raise Incompatible('invalid response')
            self.log[key]=int(y)
        return self.log[key]

    def predict(self,x):
        return evaluate(self.tree,self.unary,np.asarray(x))

    def reconstruct(self,indices):
        if len(indices)==1:
            return indices[0]
        groups,key=root_blocks(indices,self.colors)
        h=self.tables[key]
        symmetric=np.array_equal(h,h.T)
        if not symmetric:
            def before(i,j):
                return np.array_equal(self.pair[i,j],h)
            saved=list(groups)
            groups.sort(key=lambda g:sum(before(i[0],g[0]) for i in saved if i!=g))
            if any(not before(i,j) for a,b in combinations(groups,2) for i in a for j in b):
                raise Incompatible('inconsistent orientation')
        k=len(groups)
        children=[self.reconstruct(g) for g in groups]
        def triple(i,j,x):
            self.comparisons+=1
            ids=sorted((i,j,x))
            reps=[groups[m][0] for m in ids]
            # Candidate indexed by the position of its outgroup.
            left=[0,1,2] if symmetric else [0,2]
            while len(left)>1:
                for a,b,c in product(range(self.q),repeat=3):
                    values=(h[a,h[b,c]],h[h[a,c],b],h[h[a,b],c])
                    if self.fixed and self.q==3:
                        raw=tuple(self.inv[t,y] for t,y in zip(reps,(a,b,c)))
                        if any(all(v==self.options[t][side] for v,t in zip(raw,reps))
                               for side in (0,1)):
                            continue
                    if len({values[m] for m in left})>1:
                        break
                else:
                    raise AssertionError('nonassociative triple must be resolvable')
                value=self.ask({t:self.inv[t,y] for t,y in zip(reps,(a,b,c))})
                left=[m for m in left if values[m]==value]
                if not left:
                    raise Incompatible('no ternary explanation')
            return ids[left[0]]
        if associative(h) or not self.use_triples or k==2:
            self.count*=prod(range(1,2*k-2,2)) if symmetric else comb(2*k-2,k-1)//k
            shape=0
            for j in range(1,k):
                shape=(shape,j)
        else:
            shape=build(k,triple)
        def expand(t):
            if isinstance(t,int):
                return children[t]
            return expand(t[0]),expand(t[1]),h
        return expand(shape)

def fixed_size(n,q):
    triples={2:0,3:6}.get(q,(q-1)**3)
    return 1+n*(q-2)+comb(n,2)*(q-1)**2+comb(n,3)*triples


def fixed_design(reference,q):
    """All interventions are determined before any response is available."""
    ref=tuple(reference)
    opts=[[v for v in range(q) if v!=z] for z in ref]
    yield ref
    for k in (1,2,3):
        if k==3 and q==2:
            break
        for group in combinations(range(len(ref)),k):
            for index in product(range(q-1),repeat=k):
                if k==1 and index[0]==q-2:
                    continue
                if k==3 and q==3 and len(set(index))==1:
                    continue
                point=list(ref)
                for i,j in zip(group,index):
                    point[i]=opts[i][j]
                yield tuple(point)


def nonadaptive(reference,q,read):
    table={x:read(x) for x in fixed_design(reference,q)}
    assert len(table)==fixed_size(len(reference),q)
    return Reconstruction(reference,q,table.__getitem__,compact=True,fixed=True)
