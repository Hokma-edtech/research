"""Do completed runs tell us where an extra attempt will help? Historical replay."""
import json
from itertools import permutations
import numpy as np
from sklearn.linear_model import LogisticRegression
from replay_agents import read, replay, ROOT, RANK_SEED, orders, rank_score

METHODS = ('program', 'uniform', 'calls', 'cost', 'ranks', 'logistic', 'oracle')


def predictors(train, ya, yb, query):
    bins = np.quantile(train, [.25,.50,.75], axis=0)
    features = np.vstack((train,query))
    bits = (features[:,None,:] > bins).reshape(-1,6)
    target = np.r_[2*ya+yb, np.full(len(query),-1)]
    prob = replay(bits, target, batch=0)[0][len(train):, :4]
    gain = (prob[:,1]-prob[:,2])/prob.sum(axis=1)
    # A contrast like P(01) - P(10) can cancel to zero. Break numerical
    # ties with a common pseudo-random order instead of floating-point noise.
    def forecast(y):
        fit = LogisticRegression(C=1, max_iter=1000).fit(np.log1p(train), y)
        return fit.predict_proba(np.log1p(query))[:,1]
    return dict(program=gain.round(12), calls=query[:,0], cost=query[:,1],
                ranks=-rank_score(query), logistic=forecast(yb)-forecast(ya))


def pair_utility(repos, a, b, tie):
    out = np.zeros((len(METHODS),3))
    for r in np.unique(repos):
        test = repos == r
        k = int(np.ceil(test.sum()/2))
        values = predictors(a[~test,1:], a[~test,0], b[~test,0], a[test,1:])
        diff = b[test,0]-a[test,0]
        values['oracle'] = diff
        ranking = orders(values,tie[test])
        marginal = np.column_stack((diff, b[test,1:]))
        for i,method in enumerate(METHODS):
            if method == 'uniform':
                out[i] += k*marginal.mean(axis=0)
            else:
                out[i] += marginal[ranking[method][:k]].sum(axis=0)
    return (a.sum(axis=0)+out)/len(a)


def run(repos, data):
    tie = np.random.default_rng(RANK_SEED).permutation(len(repos))
    names = list(data)
    pairs = list(permutations(range(len(names)), 2))
    per = np.array([pair_utility(repos,data[names[i]],data[names[j]],tie) for i,j in pairs])
    raw = np.array([data[k].mean(axis=0) for k in names])
    best = np.array([raw[i] if raw[i,0] >= raw[j,0] else raw[j] for i,j in pairs])
    # Resolve aggregate-score ties with the cheaper run.
    for m,(i,j) in enumerate(pairs):
        if raw[i,0] == raw[j,0]:
            best[m] = raw[i] if raw[i,2] < raw[j,2] else raw[j]
    stats = {}
    for i,method in enumerate(METHODS):
        val = per[:,i]
        stats[method] = dict(zip(['resolution','calls','cost'], val.mean(axis=0)))
        stats[method].update(
            beats_uniform=int((val[:,0] > per[:,1,0]+1e-10).sum()),
            beats_best_fixed=int((val[:,0] > best[:,0]+1e-10).sum()))
    return dict(methods=METHODS, names=names, metrics=['resolution','calls','cost'],
                pairs=pairs, pair_values=np.round(per,10).tolist(),
                summary=stats, best_fixed=best.mean(axis=0).tolist(),
                average_single=raw.mean(axis=0).tolist())


if __name__ == '__main__':
    result=run(*read())
    for k,v in result['summary'].items():
        print(k,v)
    print('single',result['average_single'],'best fixed',result['best_fixed'])
    (ROOT/'pairs.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
