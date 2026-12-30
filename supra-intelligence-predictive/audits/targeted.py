"""Targeted zero-error decisions on the same finite population. No adaptive fitting."""
import json
from pathlib import Path
import sys
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'multimodel'))
from replay_agents import read,rank_score,RANK_SEED


def decide(rank,reveal,sizes,reverse):
    """Reveal is the only source of labels. Reuse every inspected member."""
    seen={}
    trace=[]
    for size in sizes:
        limit=size//10
        for idx in (rank[:size][::-1] if reverse else rank[:size]):
            if sum(seen.values())>=size-limit or len(seen)-sum(seen.values())>limit:
                break
            if idx not in seen:
                seen[int(idx)]=int(reveal(int(idx)))
        good=sum(seen.values())
        bad=len(seen)-good
        assert good>=size-limit or bad>limit
        trace.append(dict(n=size,passes=bool(bad<=limit),success=good,failure=bad,
                          last=len(seen)))
    return trace,list(seen)


def lower(trace):
    """Minimum number of grades in any conclusive certificate for nested sets."""
    good=max([r['n']-r['n']//10 for r in trace if r['passes']]+[0])
    bad=max([r['n']//10+1 for r in trace if not r['passes']]+[0])
    return good+bad


def run():
    repos,models=read()
    tie=np.random.default_rng(RANK_SEED).permutation(len(repos))
    sizes=(125,250,375,500)
    out={}
    for name in ('reverse','forward'):
        union=[set() for _ in sizes]
        records={}
        for label,rows in models.items():
            rank=np.lexsort((tie,-rank_score(rows[:,1:])))
            trace,order=decide(rank,lambda i:rows[i,0],sizes,name=='reverse')
            for j,r in enumerate(trace):
                union[j].update(order[:r['last']])
                # Evaluate the uninspected answers only after producing every decision.
                assert r['passes']==bool(10*(rows[rank[:r['n']],0]==0).sum()<=r['n'])
            records[label]=trace
        out[name]=dict(traces=records, totals=[
            dict(n=size,passes=sum(r[j]['passes'] for r in records.values()),
                 ids=len(union[j]),grades=sum(r[j]['last'] for r in records.values()),
                 minimum=sum(lower(r[:j+1]) for r in records.values())) for j,size in enumerate(sizes)])
    return out


if __name__=='__main__':
    out=run()
    for name,record in out.items():
        print(name,record['totals'])
    (HERE/'targeted.json').write_text(json.dumps(out,indent=2)+'\n')
