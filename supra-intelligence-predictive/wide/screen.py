"""Screen marginal and pair interactions, then extend one coordinate at a time."""
import numpy as np


def signs(x):
    return np.asarray(x, dtype=np.float32) * 2.0 - 1.0


def cutoff(n, d, cap=8, alpha=.05):
    if not (n>0 and d>0 and 1<=cap<=16 and 0<alpha<1):
        raise ValueError('invalid dimensions, cap or significance level')
    m = (d*(d-1))//2 + d*(1 << cap)
    return np.sqrt(2*np.log(2*m/alpha)/n)


def pair_scores(x, y, block=256):
    """Max off-diagonal absolute signed pair means. No d by d output."""
    n, d = x.shape
    weighted = x * y[:, None]
    result = np.empty(d)
    for lo in range(0, d, block):
        hi = min(lo + block, d)
        work = x[:, lo:hi].T @ weighted
        work[np.arange(hi-lo), np.arange(lo,hi)] = 0.
        np.abs(work, out=work)
        result[lo:hi] = work.max(axis=1) / float(n)
    return result


def extensions(x, y, selected):
    """Columns of products over subsets of the chosen signs, including the empty set."""
    v = y[:,None]
    for i in selected:
        v = np.concatenate((v, v * x[:,i,None]), axis=1)
    return np.abs(v.T @ x).max(axis=0) / len(x)


def select(bits, labels, cap=8, alpha=.05, pairs=True, closure=True, cached=None):
    """Cached pair scores may only be reused on the identical training data."""
    x, y = signs(bits), signs(labels)
    n, d = x.shape
    if y.shape!=(n,) or not np.all(np.abs(x)==1) or not np.all(np.abs(y)==1):
        raise ValueError('expected binary data')
    t = cutoff(n, d, cap, alpha)
    score = np.abs(y @ x) / n
    if pairs:
        score = np.maximum(score, pair_scores(x,y) if cached is None else cached)
    picked, history = [], []
    while len(picked) < cap:
        score[picked] = 0
        new = np.flatnonzero(score >= t)
        if not len(new):
            break
        add = new[np.argsort(-score[new], kind='stable')[:cap-len(picked)]]
        picked.extend(map(int,add))
        history.append(list(map(int,add)))
        if not closure or len(picked) >= cap:
            break
        score = extensions(x, y, picked)
    return sorted(picked), history


def code(x, selected):
    return x[:, selected].astype(np.int64) @ (1 << np.arange(len(selected)))


def predict(x, y, test, selected):
    """Prefer zero on a nonempty tied cell and the global majority on an empty one."""
    if len(selected)>16:
        raise ValueError('cell decoder limited to 16 bits')
    idx = code(x, selected)
    size = 1 << len(selected)
    counts = np.bincount(idx, minlength=size)
    ones = np.bincount(idx, weights=y, minlength=size)
    result = np.where(counts==0, np.mean(y)>.5, 2*ones>counts)
    return result[code(test, selected)].astype(np.int8)
