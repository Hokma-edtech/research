"""Use already inspected attempts to order future questions across models."""
from targeted import np,read,json,HERE,rank_score,RANK_SEED,lower

SIZES=(125,250,375,500)


def schedule(rank,reveal,sizes,model_order,coefficient=0.,strength=1.,feedback=True):
    """Input is the zero-based rank, with smaller values indicating lower expense."""
    m,d=rank.shape
    assert sorted(model_order)==list(range(m))
    assert 0<sizes[0] and sizes[-1]<=d and np.all(np.diff(sizes)>0)
    prior=rank.mean(axis=0)/d
    seen=np.zeros((m,d),bool)
    attempts=np.zeros(d)
    failures=np.zeros(d)
    good=np.zeros(m,dtype=int)
    bad=np.zeros(m,dtype=int)
    records=[[] for _ in range(m)]
    total=[]
    for n in sizes:
        while True:
            active=False
            for i in model_order:
                if bad[i] > n//10 or good[i] >= n-n//10:
                    continue
                active=True
                score=(strength*prior+failures)/(strength+attempts) if feedback else prior
                score=score+coefficient*rank[i]/d
                allowed=(rank[i]<n)&(~seen[i])
                j=int(np.argmax(np.where(allowed,score,-np.inf)))
                assert allowed[j]
                y=int(reveal(int(i),j))
                assert y in (0,1)
                seen[i,j]=True
                attempts[j]+=1
                failures[j]+=1-y
                good[i]+=y
                bad[i]+=1-y
            if not active:
                break
        for i in range(m):
            records[i].append(dict(n=n,passes=bool(bad[i]<=n//10),success=int(good[i]),
                                   failure=int(bad[i])))
        total.append(dict(n=n,passes=int(sum(bad<=n//10)),ids=int(np.sum(attempts>0)),
                          grades=int(seen.sum()),minimum=sum(map(lower,records))))
    return total,records


def inputs():
    repos,models=read()
    tie=np.random.default_rng(RANK_SEED).permutation(len(repos))
    order=np.array([np.lexsort((tie,-rank_score(rows[:,1:]))) for rows in models.values()])
    return list(models),np.argsort(order,axis=1),np.stack([x[:,0].astype(int) for x in models.values()])


def run():
    names,rank,labels=inputs()
    def replay(order,**kwargs):
        totals,traces=schedule(rank,lambda i,j:labels[i,j],SIZES,order,**kwargs)
        for i,trace in enumerate(traces):
            for row in trace:
                assert row['passes']==bool(10*(labels[i,rank[i]<row['n']]==0).sum()<=row['n'])
        return totals,traces
    canonical=list(range(len(names)))
    totals,traces=replay(canonical)
    out=dict(totals=totals,traces=dict(zip(names,traces)),
             static=replay(canonical,feedback=False)[0])
    out['grid']=[dict(coefficient=c,strength=k,totals=replay(canonical,coefficient=c,strength=k)[0])
                 for c in (0.,.3,.8,2.) for k in (1,3,8)]
    out['permutations']=[]
    for s in range(991001,991101):
        a=np.random.default_rng(s).permutation(len(names))
        t=replay(a)[0][-1]
        out['permutations'].append([s,t['grades'],t['ids']])
    print(totals,out['static'])
    print(np.percentile(np.array(out['permutations'])[:,1:], [0,50,100],axis=0))
    return out


if __name__=='__main__':
    (HERE/'shared.json').write_text(json.dumps(run(),indent=2)+'\n')
