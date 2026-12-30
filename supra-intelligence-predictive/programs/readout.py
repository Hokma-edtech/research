"""Recover one highest-weight program and test it on the full Boolean cube."""
from functools import lru_cache
from itertools import product
import json
import numpy as np
from audit_study import mechanisms, ROOT, T


def extract(bits, y, eta=1.5):
    """Maximum posterior tree on a specified training block, with no reset."""
    n, d = bits.shape
    @lru_cache(None)
    def solve(mask, values):
        use = (codes & mask) == values
        counts = np.bincount(y[use], minlength=16)
        free = d-mask.bit_count()
        stop = -np.log(16.) - (np.log(2.) if free else 0.)
        best = (stop-eta*(use.sum()-counts.max()), int(counts.argmax()))
        for i in range(d):
            if (1 << i) & mask:
                continue
            new = mask | (1 << i)
            left, a = solve(new, values)
            right, b = solve(new, values | (1 << i))
            weight = left + right - np.log(2*free)
            if weight > best[0]:
                best = (weight, [i, a, b])
        return best
    codes = bits @ (1 << np.arange(d))
    return solve(0, 0)[1]


def execute(rule, x):
    if isinstance(rule, int):
        return np.full(len(x), rule)
    i, low, high = rule
    return np.where(x[:, i], execute(high, x), execute(low, x))


def count(rule):
    return 1 if isinstance(rule, int) else count(rule[1])+count(rule[2])


def run():
    cube = np.array(list(product((0, 1), repeat=6)))
    grid = np.tile(2*cube-1, (T//64, 1))
    sizes = [32, 64, 128, 256, 512]
    all_cases = {}
    for case in ['selector', 'tree', 'product', 'table']:
        records = []
        for seed in range(660001, 660033):
            rng = np.random.default_rng(seed)
            target = mechanisms(grid, rng)[case][-64:]
            ix = rng.integers(64, size=max(sizes))
            observed = target[ix] ^ np.where(rng.random(len(ix)) < .05, rng.integers(1,16,len(ix)), 0)
            row = []
            for n in sizes:
                rule = extract(cube[ix[:n]], observed[:n])
                err = int((execute(rule, cube) != target).sum())
                row.append([err, count(rule)])
                if seed == 660001 and n == max(sizes):
                    example = dict(rule=rule, target=target.tolist())
            records.append(row)
        data = np.array(records)
        all_cases[case] = dict(exact=(data[:,:,0]==0).sum(axis=0).tolist(),
                               error=(data[:,:,0].mean(axis=0)/64).tolist(),
                               leaves=data[:,:,1].mean(axis=0).tolist(), example=example,
                               raw=records)
        print(case, all_cases[case]['exact'], all_cases[case]['error'])
    return dict(sizes=sizes, cases=all_cases)


if __name__ == '__main__':
    (ROOT/'readout.json').write_text(json.dumps(run(),separators=(',',':'))+'\n')
