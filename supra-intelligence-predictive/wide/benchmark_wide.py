"""Run with OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1."""
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import process_time
import numpy as np
from scipy.stats import t
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from screen import cutoff, pair_scores, predict, signs, select

ROOT = Path(__file__).resolve().parent
N, TEST = 768, 2048
CASES = ('selector','routing','lookup','rare','dense','proxies')
METHODS = ('screen','extra','cart','svm','top8','no_pairs','no_closure','oracle','constant')


def sample(seed, d, n=N, test=TEST):
    if d<64:
        raise ValueError('need at least 64 bits')
    design, hidden, noise, proxy = map(np.random.default_rng, np.random.SeedSequence(seed).spawn(4))
    x = design.integers(2, size=(n+test,d), dtype=np.int8)
    p = hidden.permutation(d)
    z = x[:,p[:63]]
    flip = noise.random(len(x)) < .05
    selector = np.where(z[:,0], z[:,1]==z[:,2], z[:,3]==z[:,4])
    routing = z[np.arange(len(z)),2+2*z[:,0]+z[:,1]]
    while True:
        table = hidden.permutation(np.repeat([0,1],32))
        if all((table!=table[np.arange(64)^(1<<i)]).any() for i in range(6)):
            break
    lookup = table[z[:,:6] @ (1 << np.arange(6))]
    rare = z[:,:5].all(axis=1)
    dense = z.sum(axis=1)>31
    for name, truth,k in zip(CASES, (selector,routing,lookup,rare,dense,selector), (5,6,6,5,63,5)):
        observed = (truth[:n].astype(bool)^flip[:n]).astype(np.int8)
        train = x[:n]
        if name == 'proxies':
            train = train.copy()
            train[:,p[6:9]] = observed[:,None]^(proxy.random((n,3)) < .1)
        yield name,(train, observed, x[n:], truth[n:].astype(np.int8), sorted(map(int,p[:k])))


def metrics(prediction, label, start, selected, active):
    pos = label == 1
    return dict(error=float(np.mean(prediction!=label)),
                recall=float(prediction[pos].mean()) if np.any(pos) else None,
                cpu=process_time()-start,
                exact=bool(set(selected)==set(active)) if selected is not None else None)


def trial(seed):
    cases = {}
    for name, (x,y,xt,yt,active) in sample(seed,1024):
        out = {}
        for m in METHODS:
            if m=='oracle' and name=='dense':
                continue
            start = process_time()
            selected = None
            if m == 'extra':
                pred = ExtraTreesClassifier(n_estimators=96,max_features='sqrt',n_jobs=1,
                                             random_state=seed).fit(x,y).predict(xt)
            elif m == 'cart':
                pred = DecisionTreeClassifier(random_state=seed).fit(x,y).predict(xt)
            elif m == 'svm':
                pred = SVC(C=3,gamma='scale').fit(x,y).predict(xt)
            else:
                if m == 'top8':
                    selected = np.argsort(-np.abs(signs(y)@signs(x)), kind='stable')[:8]
                elif m=='oracle':
                    selected = active
                elif m=='constant':
                    selected = []
                else:
                    selected, steps = select(x,y,pairs=m!='no_pairs',closure=m!='no_closure')
                pred = predict(x,y,xt,selected)
            info = metrics(pred,yt,start,selected,active)
            if m=='screen':
                info.update(steps=steps, active=active)
            out[m] = info
        cases[name] = out
    return seed,cases


def scale(args):
    seed,d = args
    _, (x,y,xt,yt,active) = next(sample(seed,d))
    start = process_time()
    selected, steps = select(x,y)
    result = metrics(predict(x,y,xt,selected),yt,start,selected,active)
    return dict(seed=seed,d=d,threshold=cutoff(N,d),**result)


def summarize(rows):
    report = {}
    for name in CASES:
        results = {}
        for m in rows[0][1][name]:
            ds = [r[1][name][m] for r in rows]
            means = {key:float(np.mean([a[key] for a in ds])) for key in ('error','recall','cpu')}
            gap = np.array([r[1][name][m]['error']-r[1][name]['screen']['error'] for r in rows])
            margin = t.ppf(.975,len(rows)-1)*gap.std(ddof=1)/np.sqrt(len(rows))
            means.update(gap=gap.mean(),ci=[gap.mean()-margin,gap.mean()+margin],
                         wins=int(np.sum(gap>0)), recovered=sum(a['exact'] for a in ds)
                         if ds[0]['exact'] is not None else None)
            results[m] = means
        report[name] = results
    return report


if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(trial, range(731001,731025)))
        diagnostic = list(pool.map(scale, [(s,d) for d in (64,256,1024,4096)
                                               for s in range(732001,732009)]))
    summary = summarize(rows)
    for case, val in summary.items():
        print(case, [(m, round(info['error']*100,3), info['recovered']) for m,info in val.items()])
        log = ''.join(json.dumps([s,row[case]], separators=(',',':'))+'\n' for s,row in rows)
        (ROOT/(case+'.jsonl')).write_text(log)
    export = dict(n=N,test=TEST,d=1024,seed_count=len(rows),cases=summary,scaling=diagnostic)
    (ROOT/'results.json').write_text(json.dumps(export,indent=2)+'\n')
