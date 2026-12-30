"""Fixed synthetic design, with task-level holdout and exact population scoring."""
import json
from pathlib import Path
from time import process_time
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from infer import (Program, D, N, R, K, EDGES, TEST, CUTS, INPUTS,
                   Uncertain, infer, bridge, profiles, alignments)

ROOT = Path(__file__).resolve().parent
SEEDS = tuple(range(760001,760033))
BOUND = 6*K*N + R*R + 4*N*(R-1)
CONDITIONS = ('cycle', 'rigid', 'noise03', 'noise10', 'single03', 'persistent03')
GRID = np.arange(N*N)
CAT = np.eye(D, dtype=np.uint8)[INPUTS].reshape(N*N, -1)


def world(seed, rigid=False):
    rng = np.random.default_rng(seed)
    cut = int(rng.choice(CUTS))
    def operations():
        return {i:rng.permutation(np.arange(N) % R) for i in range(3)}
    left, right = operations(), operations()
    if rigid:
        while True:
            top = rng.integers(2, size=(R,R))
            if len(alignments(top, top)) == 1:
                break
    else:
        cycle = np.eye(R, dtype=int)
        cycle += np.roll(cycle, 1, axis=1)
        top = cycle[np.ix_(rng.permutation(R),rng.permutation(R))]
    return Program(cut, left, right, top)


def threshold(q):
    return int(np.ceil(np.log(BOUND/.05)/np.log((1.-q)/q))) if q else 1


class Queries:
    def __init__(self, truth, seed, condition, allowed=EDGES):
        self.truth = truth
        self.allowed = allowed
        self.persistent = condition == 'persistent03'
        self.q = .1 if condition == 'noise10' else (.03 if condition.endswith('03') else 0.)
        self.h = 1 if condition == 'single03' else threshold(self.q)
        self.rng = np.random.default_rng(seed)
        self.cache = {}
        self.calls = self.distinct = 0

    def ask(self, edge, ids):
        if edge not in self.allowed:
            raise ValueError('held-out edge requested')
        if edge not in self.cache:
            self.cache[edge] = np.full(N*N, -1, dtype=np.int8)
        store = self.cache[edge]
        new = np.unique(ids[store[ids] == -1])
        if new.size:
            self.distinct += len(new)
            truth = self.truth.predict(edge, new)
            score = np.zeros_like(new)
            pending = np.arange(len(new))
            sticky = self.rng.random(len(new)) < self.q if self.persistent else None
            for _ in range(31):
                self.calls += len(pending)
                bad = sticky[pending] if self.persistent else self.rng.random(len(pending)) < self.q
                score[pending] += 1-2*bad.astype(int)
                pending = pending[np.abs(score[pending]) < self.h]
                if not len(pending):
                    break
            if len(pending):
                raise Uncertain('repetition cap')
            store[new] = truth ^ (score < 0)
        return store[ids]


def error(model, truth):
    return float(np.mean([np.mean(model.predict(edge,GRID) != truth.predict(edge,GRID))
                          for edge in TEST]))


def misalign(model):
    def order(ops):
        return {i:profiles(h[:,None])[0] for i,h in ops.items()}
    return Program(model.cut,order(model.left),order(model.right),model.top)


def flat_categorical(edge, ids):
    out = np.zeros((len(ids), 6+4*D), dtype=np.uint8)
    out[:,edge[0]] = 1
    out[:,3+edge[1]] = 1
    out[:,6:] = CAT[ids]
    return out


def flat(book):
    x,y = [],[]
    for e,labels in book.cache.items():
        ids = np.flatnonzero(labels >= 0)
        x.append(flat_categorical(e,ids))
        y.append(labels[ids])
    tree = DecisionTreeClassifier(random_state=49).fit(np.vstack(x),np.concatenate(y))
    return float(np.mean([np.mean(tree.predict(flat_categorical(e,GRID)) !=
                                  book.truth.predict(e,GRID)) for e in TEST]))


def trial(seed, condition):
    truth = world(seed,condition == 'rigid')
    book = Queries(truth, seed+40000, condition)
    rec = dict(seed=seed, cut=truth.cut)
    try:
        model = infer(book, EDGES, seed+20000)
        err = error(model,truth)
        rec.update(status='answered', inferred=model.cut, error=err, exact=err == 0.)
        if condition in ('cycle','rigid'):
            rec.update(unaligned_error=error(misalign(model),truth),cart_error=flat(book))
        if condition == 'cycle' and seed == SEEDS[0]:
            example = dict(cut=model.cut,
                           left={i:v.reshape(D,D).tolist() for i,v in model.left.items()},
                           right={j:v.reshape(D,D).tolist() for j,v in model.right.items()},
                           top=model.top.tolist())
            (ROOT/'example.json').write_text(json.dumps(example)+'\n')
    except Uncertain as e:
        rec.update(status=str(e), error=None, exact=False, inferred=None)
    rec.update(labels=book.distinct, calls=book.calls)
    return rec


def disconnected(seed, rigid):
    truth = world(seed,rigid)
    a, b = EDGES[:2], EDGES[3:]
    one, two = Queries(truth, seed+50000,'cycle',a), Queries(truth,seed+60000,'cycle',b)
    repair = Queries(truth, seed+70000,'cycle',((1,1),))
    try:
        first, second = infer(one,a,seed+20000), infer(two,b,seed+30000)
        combined, size, depth, used = bridge(first,second,repair.ask)
        err = error(combined,truth)
        return dict(seed=seed, lifts=size, depth=depth, extra=used, error=err,
                    labels=one.calls+two.calls)
    except Uncertain as e:
        return dict(seed=seed,status=str(e))


def summary(rows):
    answered = [r for r in rows if r['status']=='answered']
    out = dict(answered=len(answered),exact=sum(r['exact'] for r in rows),
               cut_correct=sum(r['cut']==r['inferred'] for r in rows),
               overall_accuracy=sum(1-r['error'] for r in answered)/len(rows),
               labels=float(np.mean([r['labels'] for r in rows])),
               calls=float(np.mean([r['calls'] for r in rows])))
    if answered:
        out['selective_accuracy'] = float(np.mean([1-r['error'] for r in answered]))
    if answered and 'cart_error' in answered[0]:
        for key in ['cart_error','unaligned_error']:
            out[key] = float(np.mean([r[key] for r in answered]))
    return out


if __name__ == '__main__':
    start = process_time()
    report = dict(inner_domain=D,states=R,anchor_cap=K,query_bound=BOUND,
                  test_edges=TEST,test_inputs_per_world=len(TEST)*N*N,
                  training_tasks=EDGES,by_condition={},disconnected={})
    for condition in CONDITIONS:
        rows = [trial(seed,condition) for seed in SEEDS]
        stats = summary(rows)
        print(condition,stats,flush=True)
        report['by_condition'][condition]=dict(summary=stats,rows=rows)
    for rigid in (False,True):
        rows = [disconnected(seed,rigid) for seed in SEEDS]
        report['disconnected']['rigid' if rigid else 'cycle']=rows
        print(rigid,rows[0],flush=True)
    report['cpu_seconds']=process_time()-start
    (ROOT/'results.json').write_text(json.dumps(report,separators=(',',':'))+'\n')

