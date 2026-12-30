"""Independent one-sided noise checks and feature-trace diagnostics."""
from pathlib import Path
import json
import numpy as np
from scipy.stats import beta
from online import pool,fit


def verify():
    root=Path(__file__).parent
    t=json.loads((root/'trace.json').read_text())
    hidden=np.stack([t['u'],t['v']])
    log=[]
    for candidate in t['candidates']:
        if candidate['training_start']<=1024 or candidate['size']<256:
            continue
        learned=np.stack([candidate['positive'],candidate['negative']])
        log.append(dict(first=candidate['first'],size=candidate['size'],
                        absolute_cosines=abs(learned@hidden.T).tolist(),selected=candidate['feature']))
    samples=[]
    for s in (40017,50017,60017,70017):
        data=pool(np.random.default_rng(917000+s),fit(s),10000)
        q=data[:,:,5]
        idx=np.argsort(abs(q-.5),axis=1)[:,5:]
        mistakes=np.take_along_axis((q>=.5)!=data[:,:,6],idx,axis=1).any(axis=1)
        e=int(mistakes.sum())
        upper=beta.ppf(1-.01/4,e+1,len(data)-e) if e<len(data) else 1.
        samples.append(dict(training_seed=s,n=len(data),errors=e,upper=float(upper)))
    return dict(orientation=log,noise=samples)


if __name__=='__main__':
    out=verify()
    print(out)
    Path(__file__).with_name('checks.json').write_text(json.dumps(out,indent=2)+'\n')
