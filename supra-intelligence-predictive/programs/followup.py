"""Post hoc control, with new evaluation streams."""
from concurrent.futures import ProcessPoolExecutor
from functools import partial
import json
import numpy as np
from scipy.stats import t
from audit_study import trial, ROOT

if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=4) as workers:
        rows = list(workers.map(partial(trial, followup=True), range(520001,520025)))
    result = dict(methods=['mixture','mode','simple','simple_mode','flat','flat_mode'],
                  cases=['switch','table'], rows=rows)
    for i, case in enumerate(result['cases']):
        x = np.array([r[2][i] for r in rows])
        d = x[:,2:4]-x[:,:2]
        g = d.mean(axis=0)
        margin = t.ppf(.975,len(x)-1)*d.std(axis=0, ddof=1)/np.sqrt(len(x))
        result[case] = dict(answer=x.mean(axis=0).tolist(), simple_gap=g.tolist(),
                            ci95=np.column_stack((g-margin,g+margin)).tolist())
        print(case,result[case])
    (ROOT/'followup.json').write_text(json.dumps(result,indent=2)+'\n')
