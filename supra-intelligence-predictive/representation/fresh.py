"""New streams for the revised search. The same audit budget is shared within streams."""
import numpy as np
import json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from online import trial,T

GROUP=('old','learned','refined','svm','poly2','oracle')
CASES=('raw_product','linear','squares','rotated','return','placebo')

def one(i):
    return trial(i,methods=GROUP,cases=CASES)

if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=4) as workers:
        rows=list(workers.map(one,range(123000,123016)))
    results=dict(n=len(rows),horizon=T,training_seed=60017,audits=sum(r['audits'] for r in rows),
                 methods=list(GROUP),cases={},values_by_seed={})
    for c in CASES:
        scores=np.array([[r['cases'][c][m] for m in GROUP] for r in rows])
        out={}
        for j,m in enumerate(GROUP):
            data=scores[:,j]
            diff=data[:,1]-scores[:,2,1]
            out[m]=dict(zip(('route','value','loss','late_value'),data.mean(axis=0)))
            out[m].update(gap_vs_refined=diff.mean(),paired_se=diff.std(ddof=1)/np.sqrt(len(rows)))
        results['cases'][c]=out
        results['values_by_seed'][c]=scores[:,:,1].tolist()
        print(c,*[round(float(out[m]['value']),5) for m in GROUP],flush=True)
    Path(__file__).with_name('fresh.json').write_text(json.dumps(results,indent=2)+'\n')
