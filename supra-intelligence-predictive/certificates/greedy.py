"""Offline rank cover by opening packages. This algorithm knows the labels."""
from cost import np,F,historical,HERE,json


def greedy(a,b,g,c):
    m,d=g.shape
    mask=a.toarray().reshape(m,-1,m,d)
    assert sum(mask[i,:,i,:].sum() for i in range(m))==mask.sum()
    witness=np.stack([mask[i,:,i,:] for i in range(m)]).astype(bool)
    quotas=b.reshape(m,-1)
    # Group identical signs into chains. Distinct signs have disjoint witnesses.
    chains=[]
    for i in range(m):
        groups=[]
        for r in range(witness.shape[1]):
            for group in groups:
                if (witness[i,r]&witness[i,group[-1]]).any():
                    assert np.all(witness[i,group[-1]]<=witness[i,r])
                    group.append(r)
                    break
            else:
                groups.append([r])
        for group in groups:
            chains.append((i,witness[i,group,:],quotas[i,group]))
    demand=sum(q.max() for _,_,q in chains)
    chosen=np.zeros((m,d),bool)
    while int(chosen.sum())<demand:
        gain=np.zeros_like(chosen)
        for i,w,q in chains:
            remaining=q-w@chosen[i].astype(int)
            delta=remaining.max()
            if delta>0:
                gain[i]|=w[remaining==delta].all(axis=0)
        gain&=~chosen
        order=np.argsort(np.where(gain,g,np.inf),axis=0,kind='stable')
        price=np.where(gain,g,0)
        cumulative=(np.take_along_axis(price,order,axis=0).cumsum(axis=0)
                    +c*(~chosen.any(axis=0)))
        # Exact ratio comparison, reduce all candidate packages of a size to
        # the cheapest of that size. Historical scaled prices fit int64.
        candidates=[]
        for r in range(m):
            active=np.flatnonzero(gain.sum(axis=0)>r)
            if not len(active):
                break
            j=active[cumulative[r,active].argmin()]
            candidates.append((F(int(cumulative[r,j]),r+1),r+1,int(j)))
        _,k,j=min(candidates)
        chosen[order[:k,j],j]=True
    assert np.all(a@chosen.astype(int).ravel()>=b)
    return chosen


def run():
    p=historical()
    frontier=json.loads((HERE/'curve.json').read_text())
    out=[]
    for s in map(F,('0','1/4','1/2','1','2','4','8','16')):
        g=p.grade.reshape(p.m,p.d)
        z=greedy(p.a,p.b,g*s.denominator,p.opening*s.numerator)
        cost=int(g[z].sum())+s*int(p.opening[z.any(axis=0)].sum())
        optimum=min(v['grades']+s*v['opening'] for v in frontier['segments'])
        out.append(dict(scale=str(s),cost=str(cost),optimum=str(optimum),
                        grades=int(z.sum()),ids=int(z.any(axis=0).sum())))
    return out


if __name__=='__main__':
    out=run()
    print(out)
    (HERE/'greedy.json').write_text(json.dumps(out,indent=2)+'\n')
