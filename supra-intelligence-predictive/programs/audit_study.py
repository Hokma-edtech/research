"""Paired prequential evaluation with one BLAS thread per process."""
from concurrent.futures import ProcessPoolExecutor
from time import process_time
import sys, json
import numpy as np
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from scipy.stats import t as student
from marginal import replay, ROOT
sys.path.insert(0, str(ROOT.parent / 'representation'))
from online import generate, release, fit, pool, scores, absolute_stop, relative_stop
from discover import fit_rule, expand

T, P, BASE = 2048, .25, 81017
CASES = ('switch', 'selector', 'tree', 'table', 'product', 'placebo')
METHODS = ('mixture', 'flat', 'stationary', 'products', 'svm', 'svm128',
           'cart', 'cart128', 'refined', 'oracle')
SEEDS = list(range(510001, 510025))


def mechanisms(z, rng):
    b = (z > 0).astype(int)
    code = b @ (1 << np.arange(6))
    def fresh():
        return b[:, rng.permutation(6)].T, rng.permutation(np.arange(1, 16))
    x, labels = fresh()
    selector = labels[np.where(x[0], x[1] ^ x[2], x[3] ^ x[4])]
    x, labels = fresh()
    def rec(depth, remaining, path):
        if depth == 0:
            return labels[path]
        i = int(rng.choice(remaining))
        rest = [j for j in remaining if j != i]
        return np.where(x[i], rec(depth-1, rest, path*2+1), rec(depth-1, rest, path*2))
    tree = rec(3, list(range(6)), 0)
    x, labels = fresh()
    product = labels[x[0] ^ x[1] ^ x[2]]
    table = rng.choice(rng.permutation(np.arange(1, 16))[:8], size=64)[code]
    switch = selector.copy()
    switch[T//2:3*T//4] = tree[T//2:3*T//4]
    cases = [switch, selector, tree, table, product, switch.copy()]
    for row in cases:
        row[:T//4] = 0
    return dict(zip(CASES, cases))


def refit(bits, audit, y, method):
    t = np.flatnonzero(audit)
    result = np.zeros(len(bits), dtype=int)
    x = 2 * bits.astype(int) - 1
    if method == 'products':
        x = expand(x, 6)
    for end in range(16, len(t)+1, 16):
        s = t[end-1]+1
        stop = t[end+15]+1 if end+15 < len(t) else len(bits)
        if s == stop:
            break
        start = max(0, end-128) if method.endswith('128') else 0
        train, labels = x[t[start:end]], y[start:end]
        if labels.min() == labels.max():
            result[s:stop] = labels[0]
            continue
        if method.startswith('cart'):
            model = DecisionTreeClassifier(random_state=11).fit(train, labels)
        elif method.startswith('svm'):
            model = SVC(C=3, gamma='scale').fit(train, labels)
        else:
            model = fit_rule(train, labels)
        result[s:stop] = model.predict(x[s:stop])
    return result


def gate(background, frozen, audit, stop):
    gap = np.where(audit, frozen[:, 2]-background[:, 2], 0.)
    alarm = min(stop, relative_stop(gap[None], P, .025)[0])
    released = background.copy()
    released[:alarm] = frozen[:alarm]
    return released


def trial(seed, followup=False):
    sources = np.random.SeedSequence(seed).spawn(5)
    raw, public, hidden, world, search = map(np.random.default_rng, sources)
    data = pool(raw, fit(BASE), T)
    q = data[:, :, 5]
    order = np.argsort(abs(q-.5), axis=1)[:, 5:]
    ri = np.arange(T)
    z = public.normal(size=(T, 6))
    placebo = public.normal(size=z.shape)
    audit = world.random(T) < P
    table = world.integers(2, size=(T, 512), dtype=np.int8)
    masks = (np.arange(16)[:, None] >> np.arange(4)) & 1
    powers = 1 << np.arange(9)
    raw_target = data[:, :, 6].astype(int)
    base = raw_target.copy()
    base[ri[:, None], order] = q[ri[:, None], order] >= .5
    addr = (base @ powers)[:, None] ^ (powers[order] @ masks.T)
    result = []
    for case, oracle in mechanisms(z, hidden).items():
        if followup and case not in ('switch', 'table'):
            continue
        x = placebo if case == 'placebo' else z
        bits = x > 0
        target = raw_target.copy()
        target[ri[:, None], order] ^= (oracle[:, None] >> np.arange(4)) & 1
        label = np.take_along_axis(base != target, order, axis=1) @ (1 << np.arange(4))
        assert np.array_equal(addr[ri, label], target @ powers)
        masked = np.where(audit, label, -1)
        y = label[audit]
        sc = scores(addr, target @ powers, table)
        frozen = sc[:, 0]
        stop = absolute_stop((audit & (frozen[:, 0] > 0))[None], P, .025)[0]
        row = []
        if followup:
            # At matched audit times, compare both mixtures and their modal decisions.
            for mode in (0, 2, 1):
                w, _ = replay(bits, masked, table=mode)
                for bg in (np.einsum('ij,ijk->ik', w, sc), sc[ri, w.argmax(1)]):
                    row.append(gate(bg, frozen, audit, stop)[:,1].mean())
            result.append(row)
            continue
        for method in METHODS:
            start = process_time()
            if method == 'oracle':
                hist = sc[ri, oracle]
            elif method == 'refined':
                recent, slots, _ = generate(x, audit, y, 'refined', search)
                hist = release(sc, audit, recent, slots, stop)
            else:
                if method in METHODS[:3]:
                    w, _ = replay(bits, masked, batch=0 if method == 'stationary' else 16,
                                  table=method == 'flat')
                    background = np.einsum('ij,ijk->ik', w, sc)
                else:
                    background = sc[ri, refit(bits, audit, y, method)]
                hist = gate(background, frozen, audit, stop)
            row.append([*hist.mean(axis=0), process_time()-start])
        result.append(row)
    return seed, int(audit.sum()), result


def summarize(rows):
    data = np.array([r[2] for r in rows])
    out = dict(horizon=T, streams=len(rows), methods=METHODS, cases=CASES,
               metrics=['address','answer','joint','cpu_s'], audits=sum(r[1] for r in rows),
               results={})
    for i, case in enumerate(CASES):
        out['results'][case] = {}
        for j, method in enumerate(METHODS):
            diff = data[:, i, j, 1] - data[:, i, 0, 1]
            gap = diff.mean()
            m = student.ppf(.975, len(diff)-1)*diff.std(ddof=1)/np.sqrt(len(diff))
            rec = dict(zip(out['metrics'], data[:, i, j].mean(axis=0)))
            rec.update(gap=gap, ci95=[gap-m,gap+m], wins=int((diff > 0).sum()))
            out['results'][case][method] = rec
    return out


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=4) as workers:
        rows = list(workers.map(trial, SEEDS))
    report = summarize(rows)
    (ROOT/'summary.json').write_text(json.dumps(report, indent=2)+'\n')
    for i, case in enumerate(CASES):
        raw = [[r[0], r[1], np.round(r[2][i], 10).tolist()] for r in rows]
        (ROOT/(case+'.jsonl')).write_text(''.join(json.dumps(line)+'\n' for line in raw))
        print(case, [round(v['answer']*100, 2) for v in report['results'][case].values()])
