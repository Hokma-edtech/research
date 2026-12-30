"""Exploratory inspection rules. The only verdict access is via reveal."""
from cost import HERE,np,table,historical,F,json


def schedule(rank,grade,opening,reveal,scale,discount):
    m,d=rank.shape
    prior=rank.mean(axis=0)/d
    seen=np.zeros((m,d),bool)
    attempts=np.zeros(d)
    failures=np.zeros(d)
    bad=np.zeros(m,int)
    good=np.zeros(m,int)
    decisions=[]
    for n in (125,250,375,500):
        while True:
            active=False
            for i in range(m):
                if bad[i]>n//10 or good[i]>=n-n//10:
                    continue
                active=True
                score=(prior+failures)/(1+attempts)
                if discount:
                    score/=grade[i]+float(scale)*opening*(attempts==0)
                allowed=(rank[i]<n)&(~seen[i])
                j=int(np.argmax(np.where(allowed,score,-np.inf)))
                assert allowed[j]
                y=int(reveal(i,j))
                seen[i,j]=True
                attempts[j]+=1
                failures[j]+=1-y
                good[i]+=y
                bad[i]+=1-y
            if not active:
                break
        decisions.append((bad<=n//10).tolist())
    g=int(grade[seen].sum())
    c=int(opening[attempts>0].sum())
    return dict(grades=int(seen.sum()),issues=int((attempts>0).sum()),
                grade_cost=g,opening_cost=c,total=str(g+scale*c)),decisions


def run():
    rank,y,_=table()
    p=historical()
    curve=json.loads((HERE/'curve.json').read_text())
    out=[]
    for scale in map(F,('0','1/4','1/2','1','2','4','8','16')):
        value=min(s['grades']+scale*s['opening'] for s in curve['segments'])
        entry=dict(scale=str(scale),minimum=str(value))
        for name in ('shared','priced'):
            result,decisions=schedule(rank,p.grade.reshape(rank.shape),p.opening,
                                      lambda i,j:y[i,j],scale,name=='priced')
            assert decisions==[(((rank<n)&(y==0)).sum(axis=1)<=n//10).tolist()
                               for n in (125,250,375,500)]
            entry[name]=result
        out.append(entry)
    return out


if __name__=='__main__':
    rows=run()
    print([(r['scale'],r['minimum'],r['shared']['total'],r['priced']['total'],
            r['priced']['grades'],r['priced']['issues']) for r in rows])
    (HERE/'replay.json').write_text(json.dumps(rows,indent=2)+'\n')
