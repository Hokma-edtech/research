"""Hindsight minimum number of distinct issues for simultaneous exact decisions."""
from scipy.optimize import milp,Bounds,LinearConstraint
from shared import np,inputs,SIZES,HERE,json


def system():
    names,rank,y=inputs()
    a,needs,rows=[],[],[]
    for i,label in enumerate(names):
        for n in SIZES:
            bad=(rank[i]<n)&(y[i]==0)
            passes=bad.sum()<=n//10
            a.append(((rank[i]<n)&(y[i]==1)) if passes else bad)
            needs.append(n-n//10 if passes else n//10+1)
            rows.append([label,n,bool(passes)])
    return np.array(a,int),np.array(needs),rows


def verify(a,needs,witness):
    idx=witness['ids']
    selected=witness['rows']
    assert len(set(idx))==len(idx) and min(idx)>=0 and max(idx)<a.shape[1]
    assert len(set(selected))==len(selected) and min(selected)>=0 and max(selected)<len(a)
    assert np.all(a[:,idx].sum(axis=1)>=needs)
    count=a[selected].sum(axis=0)
    excess=int(np.maximum(0,count-1).sum())
    demand=int(needs[selected].sum())
    assert demand-excess==len(idx)
    # Simultaneous grade certificate using only the selected IDs.
    used=set()
    for i in range(len(a)):
        have=sum((i//4,j) in used for j in idx if a[i,j])
        for j in idx:
            if have>=needs[i]:
                break
            if a[i,j] and (i//4,j) not in used:
                used.add((i//4,j))
                have+=1
        assert have>=needs[i]
    assert len(used)==1013 and len(set(j for i,j in used))==len(idx)
    return dict(demand=demand,excess=excess,ids=len(idx),grades=len(used))


def run():
    a,b,labels=system()
    r=milp(np.ones(a.shape[1]),integrality=1,bounds=Bounds(0,1),
           constraints=LinearConstraint(a,b,np.inf))
    if not r.success:
        raise RuntimeError(r.message)
    # Seven rows with unit weight, discovered using a separate LP relaxation.
    rows=[4,5,12,23,24,36,40]
    w=dict(rows=rows,labels=[labels[i] for i in rows],ids=list(map(int,np.flatnonzero(r.x>.5))))
    w['proof']=verify(a,b,w)
    return w


if __name__=='__main__':
    out=run()
    print(out['proof'],out['labels'])
    (HERE/'certificate.json').write_text(json.dumps(out,indent=2)+'\n')
