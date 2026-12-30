"""Representation recovery at increasing sample sizes, independent of the online study."""
import json
from pathlib import Path
import numpy as np
from features import fit

def truth(x,u,v):
    return np.where((x@u)**2>(x@v)**2,5,13)


def run(reps=48):
    report=[]
    for m in (64,128,256,512,1024,2048,4096):
        rows=[]
        for k in range(reps):
            rng=np.random.default_rng(910000+100*m+k)
            u,v=np.linalg.qr(rng.normal(size=(6,2)))[0].T
            x=rng.normal(size=(m,6))
            y=truth(x,u,v)^np.where(rng.random(m)<.05,rng.integers(1,16,m),0)
            model=fit(x,y)
            t=model.transform
            test=rng.normal(size=(4096,6))
            label=truth(test,u,v)
            raw=truth(test,t.positive,t.negative)
            wrong=(raw!=label).mean()
            align=max(abs(u@t.positive)+abs(v@t.negative),
                      abs(u@t.negative)+abs(v@t.positive))/2
            rows.append([align,min(wrong,1-wrong),float(model.selected=='spectral_contrast'),
                         (model.predict(test)!=label).mean()])
        metrics=np.array(rows)
        row=dict(block=m,reps=reps,alignment=float(metrics[:,0].mean()),
                 sign_disagreement_up_to_swap=float(metrics[:,1].mean()),
                 contrast_selected=int(metrics[:,2].sum()),disagreement=float(metrics[:,3].mean()),
                 se=float(metrics[:,3].std(ddof=1)/np.sqrt(reps)))
        report.append(row)
    return report


if __name__=='__main__':
    r=run()
    print(r)
    Path(__file__).with_name('recovery.json').write_text(json.dumps(r,indent=2)+'\n')
