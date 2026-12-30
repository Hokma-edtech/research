"""Independent bound for the residual noise probability under the simulated law."""
import json
from pathlib import Path
import numpy as np
from scipy.stats import beta
from evaluate import fit,pool


def calibrate(training_seed,seed,m=10000):
    data=pool(np.random.default_rng(seed),fit(training_seed),m)
    q=data[:,:,5]
    y=data[:,:,6]
    hidden=np.argsort(abs(q-.5),axis=1)[:,5:]
    wrong=np.take_along_axis((q>=.5)!=y,hidden,axis=1).any(axis=1)
    e=int(wrong.sum())
    upper=float(beta.ppf(1-.01/3,e+1,m-e)) if e<m else 1.
    return dict(training_seed=training_seed,validation_seed=seed,n=m,failures=e,
                upper=upper,within_margin=bool(upper<=.1))


if __name__=='__main__':
    rows=[calibrate(seed,999700+i) for i,seed in enumerate([17,10017,20017])]
    print(rows)
    Path(__file__).with_name('noise.json').write_text(json.dumps(rows,indent=2)+'\n')
