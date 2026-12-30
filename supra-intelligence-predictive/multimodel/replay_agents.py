"""Replay selection on fixed public agent outcomes. Never execute submitted code."""
from pathlib import Path
import json
import sys
import numpy as np
from sklearn.linear_model import LogisticRegression
from scipy.stats import hypergeom, rankdata

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent/'programs'))
from marginal import replay

FRACTIONS = (.25, .5, .75, 1.)
RANK_SEED = 39413
AUDIT_SEED = 39414
CANDIDATES = ('program', 'uniform', 'calls', 'cost', 'ranks', 'logistic', 'oracle')


def read():
    ids = (ROOT/'ids.txt').read_text().splitlines()
    assert len(ids) == len(set(ids)) == 500 and ids == sorted(ids)
    repos = np.array([item.rsplit('-', 1)[0] for item in ids])
    assert len(np.unique(repos)) == 12
    src = json.loads((ROOT/'sources.json').read_text())['models']
    raw = {}
    for k in (1,2,3):
        raw.update(json.loads((ROOT/f'batch{k}.json').read_text()))
    assert len(raw) == len(src) == 11
    for entry in src:
        x = np.array(raw[entry['label']])
        assert x.shape == (500, 3) and np.isfinite(x).all() and (x >= 0).all()
        assert np.isin(x[:,0], [0,1]).all()
        assert (x[:,1] == np.floor(x[:,1])).all()
        assert abs(x[:,0].mean()*100 - entry['resolved_pct']) < 1e-9
        assert abs(x[:,1].mean()-entry['calls']) < 1e-9
        assert abs(x[:,2].sum()-entry['cost']) < 1e-9
    return repos, {m['label']: np.array(raw[m['label']]) for m in src}


def rank_score(features):
    return -rankdata(features, axis=0, method='average').mean(axis=1)


def fit_scores(train, y_train, test):
    thresholds = np.quantile(train, [.25, .5, .75], axis=0)
    full = np.vstack([train, test])
    bits = (full[:, None, :] > thresholds).reshape(len(full),6)
    labels = np.r_[y_train, np.full(len(test),-1)]
    pred, _ = replay(bits, labels, batch=0)
    prob = pred[len(train):, :2]
    tree = prob[:,1]/prob.sum(axis=1)
    logit = LogisticRegression(C=1, max_iter=1000).fit(np.log1p(train), y_train)
    return dict(program=tree, calls=-test[:,0], cost=-test[:,1],
                ranks=rank_score(test), logistic=logit.predict_proba(np.log1p(test))[:,1])


def orders(scores, tie):
    return {m: np.lexsort((tie, -s)) for m,s in scores.items()}


def evaluate(repos, rows, tie):
    failures = {m:np.zeros(len(FRACTIONS)) for m in CANDIDATES}
    releases = np.zeros(len(FRACTIONS), int)
    by_repo = {}
    y, x = rows[:,0].astype(int), rows[:,1:]
    for r in np.unique(repos):
        ix = repos == r
        scores = fit_scores(x[~ix], y[~ix], x[ix])
        scores['oracle'] = y[ix]
        rankings = orders(scores,tie[ix])
        local = {}
        n = int(ix.sum())
        for j, f in enumerate(FRACTIONS):
            k = int(np.ceil(n*f))
            releases[j] += k
            fail = {m:int((1-y[ix][order[:k]]).sum()) for m,order in rankings.items()}
            fail['uniform'] = float(k*(1-y[ix]).mean())
            for m,z in fail.items():
                failures[m][j] += z
            if f == .50:
                local = dict(size=n, kept=k, failures=fail)
        by_repo[r] = local
    return dict(kept=releases.tolist(), risk={m:(z/releases).tolist() for m,z in failures.items()},
                by_repo=by_repo)


def upper_count(total, sampled, failed, tail):
    """Largest finite-population failure count compatible with a lower-tail test."""
    if sampled == 0:
        return total
    lo, hi = failed, total-sampled+failed
    while lo < hi:
        mid = (lo+hi+1)//2
        if hypergeom.cdf(failed, total, mid, sampled) >= tail:
            lo = mid
        else:
            hi = mid-1
    return lo


def validate(rows, tie, audit, tail):
    rank = np.lexsort((tie, -rank_score(rows[:,1:])))
    out = []
    for f in FRACTIONS:
        kept = rank[:int(len(rows)*f)]
        seen = kept[audit[kept]]
        failed = int((1-rows[seen,0]).sum())
        bound = upper_count(len(kept),len(seen),failed,tail)
        out.append(dict(kept=len(kept), sampled=len(seen), failed=failed,
                        upper=bound/len(kept)))
    chosen = {str(delta):max((r['kept'] for r in out if r['upper']<=delta),default=0)
              for delta in (.10,.20)}
    # Full-data checks are added after selection.
    for r in out:
        r['actual'] = float((1-rows[rank[:r['kept']],0]).mean())
    return dict(candidates=out, chosen=chosen)


def main():
    repos, rows = read()
    tie = np.random.default_rng(RANK_SEED).permutation(len(repos))
    audited = np.random.default_rng(AUDIT_SEED).permutation(len(repos)) < 125
    results = {name:evaluate(repos,data,tie) for name,data in rows.items()}
    checks = {name:validate(data,tie,audited,.05/(len(rows)*len(FRACTIONS)))
              for name,data in rows.items()}
    risk = {m:np.mean([r['risk'][m] for r in results.values()],axis=0).tolist()
            for m in CANDIDATES}
    model = {k:r['risk'] for k,r in results.items()}
    summary = dict(kept=next(iter(results.values()))['kept'], mean_risk=risk, models=model)
    grouped = {k:r['by_repo'] for k,r in results.items()}
    for name, item in [('metrics',summary), ('audit',checks), ('folds',grouped)]:
        (ROOT/f'{name}.json').write_text(json.dumps(item,separators=(',',':'))+'\n')
    print(summary['kept'])
    for k,v in risk.items():
        print(k, *(f'{z*100:.3f}' for z in v))
    for k,v in model.items():
        print(k, *(f'{v[m][1]*100:.2f}' for m in CANDIDATES),checks[k]['chosen'])


if __name__ == '__main__':
    main()
