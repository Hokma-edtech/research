"""Exploratory second design for faults tied permanently to distinct table cells."""
import json
from math import exp, log
import numpy as np
from scipy.spatial.distance import cdist
from experiment import world, error, Queries, ROOT, GRID
from infer import R, N, CUTS, LAYOUT, EDGES, Program, Uncertain, profiles

ANCHORS, TAU, DELTA = 128, .225, .44


def clusters(x):
    close = cdist(x,x,metric='hamming') <= TAU
    ids, reps = profiles(close)
    if len(reps) != R or not np.array_equal(close, ids[:,None] == ids[None,:]):
        return None
    return ids


def witness_margin(truth):
    # Diagnostic uses the true root only after inference, outside the query book.
    # Each wrong cut needs five separated rows or five separated columns.
    values = truth.predict(EDGES[0],GRID)
    for cut in CUTS:
        if cut == truth.cut:
            continue
        rows = values[LAYOUT[cut]]
        witness = [0]
        for j in range(1,len(rows)):
            if np.all((rows[witness] != rows[j]).mean(axis=1) >= DELTA):
                witness.append(j)
                if len(witness) == R+1:
                    break
        if len(witness) <= R:
            return False
    return True


def robust(book,seed):
    rng = np.random.default_rng(seed)
    pairing = []
    for c in CUTS:
        view = LAYOUT[c]
        left = clusters(book.ask(EDGES[0],view[:,rng.permutation(N)[:ANCHORS]]))
        right = clusters(book.ask(EDGES[0],view[rng.permutation(N)[:ANCHORS],:].T))
        if left is not None and right is not None:
            pairing.append((c,left,right))
    if len(pairing) != 1:
        raise Uncertain('not one cut')
    c,left,right = pairing[0]
    view = LAYOUT[c]
    h = np.zeros((R,R),dtype=int)
    for i,j in np.ndindex(R,R):
        keys = view[np.ix_(np.flatnonzero(left==i)[:4],np.flatnonzero(right==j)[:4])]
        h[i,j] = int(book.ask(EDGES[0],keys).mean() > .5)
    g,k = {0:left},{0:right}
    for i,j in EDGES[1:]:
        if i in g:
            x, table, target, parent, key = view.T, h.T, k, g[i],j
        else:
            x, table, target, parent, key = view, h, g, k[j],i
        group = [np.flatnonzero(parent == t)[:8] for t in range(R)]
        if min(map(len,group)) < 8:
            raise Uncertain('insufficient witnesses')
        ids = np.concatenate(group)
        output = book.ask((i,j),x[:,ids])
        code = table[:,parent[ids]]
        target[key] = cdist(output,code,metric='hamming').argmin(axis=1)
    return Program(c,g,k,h)


def bound():
    def kl(u,v):
        return u*log(u/v)+(1-u)*log((1-u)/(1-v))
    q=.03
    def observed(delta):
        return 2*q*(1-q)+(1-2*q)**2*delta
    rate = min(kl(TAU,observed(0)),kl(TAU,observed(.5)))
    return N*(N-1)*exp(-ANCHORS*rate)+20*exp(-ANCHORS*kl(TAU,observed(DELTA))) + (
        R*R + 4*N*(R-1))*exp(-16*kl(.5,q))


def run():
    rows = []
    for seed in range(770001,770033):
        truth = world(seed)
        book = Queries(truth,seed+40000,'persistent03')
        book.h = 1  # never repeat the same physical cell
        try:
            model = robust(book,seed+20000)
            err = error(model,truth)
        except Uncertain:
            err = None
        rows.append(dict(seed=seed, error=err, labels=book.distinct,
                         margin=witness_margin(truth)))
        assert book.calls == book.distinct <= 98304
    return dict(exact=sum(r['error']==0 for r in rows),
                margin_count=sum(r['margin'] for r in rows),
                avg_calls=float(np.mean([r['labels'] for r in rows])),
                failure_bound=bound(), rows=rows)


if __name__ == '__main__':
    data=run()
    (ROOT/'persistent.json').write_text(json.dumps(data,indent=2)+'\n')
    print({k:v for k,v in data.items() if k != 'rows'})

