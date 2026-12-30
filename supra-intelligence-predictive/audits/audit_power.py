"""Exact fixed-size audit power for the archived menu. Standard library only."""
from functools import lru_cache
from math import comb
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
TOTAL = 500
DEN = 20 * 44  # alpha = 1 / DEN
BUDGETS = (0, 125, 250, 375, 425, 450, 475, 480, 490, 495, 499, 500)


@lru_cache(None)
def binoms(n):
    return tuple(comb(n, i) for i in range(n + 1))


def lower_count(N, K, n, k):
    """Number of n-subsets with at most k failures out of K."""
    a, b = binoms(K), binoms(N - K)
    return sum(a[i] * b[n-i] for i in range(max(0, n-N+K), min(k, n, K)+1))


@lru_cache(None)
def critical(N, boundary, den=DEN):
    """Largest observed k rejecting the first infeasible count, -1 if none."""
    result = []
    for n, total in enumerate(binoms(N)):
        count = 0
        for k in range(max(0, n-N+boundary), min(n, boundary)+1):
            count += binoms(boundary)[k] * binoms(N-boundary)[n-k]
            if den * count >= total:  # equality retains the boundary
                result.append(k-1)
                break
    return tuple(result)


@lru_cache(None)
def numerators(N, K, M=TOTAL, den=DEN):
    """Count all certifying draws of each possible size b in [0, M]."""
    if not 0 <= K <= N <= M or N == 0 or den < 1:
        raise ValueError("invalid population or significance level")
    cut = critical(N, N//10+1, den)
    ways = [0] * (M+1)
    outside = binoms(M-N)
    for n, k in enumerate(cut):
        accepted = lower_count(N, K, n, k)
        if accepted:
            for j, multiplicity in enumerate(outside):
                ways[n+j] += accepted * multiplicity
    return tuple(ways)


def first_hit(ways, percent):
    """Scan all budgets. Never assume monotonicity of a discrete test."""
    for b, total in enumerate(binoms(len(ways)-1)):
        if 100 * ways[b] >= percent * total:
            return b
    return None


def historical():
    data = json.loads((HERE.parent/'multimodel'/'audit.json').read_text())
    if len(data) != 11:
        raise ValueError("expected 11 models")
    for model, source in data.items():
        if [s['kept'] for s in source['candidates']] != [125,250,375,500]:
            raise ValueError("unexpected menu")
        for item in source['candidates']:
            N = item['kept']
            K = round(N*item['actual'])
            if K/N != item['actual']:
                raise ValueError("cannot reconstruct full count")
            yield model, N, K


def report():
    rows = []
    denom = binoms(TOTAL)
    expected = [0] * (TOTAL+1)
    eligible = [0] * (TOTAL+1)
    feasible = {}
    for model, N, K in historical():
        nums = numerators(N, K)
        expected = [x+y for x,y in zip(expected, nums)]
        if 10*K <= N:
            eligible = [x+y for x,y in zip(eligible,nums)]
            feasible[f'{N}/{K}'] = [x/y for x,y in zip(nums, denom)]
        info = {}
        for pct in (80, 95):
            b = first_hit(nums, pct)
            if b is not None:
                info[str(pct)] = dict(ids=b, grades=11*b, power=nums[b]/denom[b],
                                      previous=nums[b-1]/denom[b-1])
        rows.append(dict(model=model, N=N, K=K, first=info,
                         power=[nums[b]/denom[b] for b in BUDGETS]))
    return dict(population=TOTAL, alpha_denominator=DEN, budgets=BUDGETS,
                expected_certificates=[expected[b]/denom[b] for b in BUDGETS],
                expected_true=[eligible[b]/denom[b] for b in BUDGETS],
                expected_false=[(expected[b]-eligible[b])/denom[b] for b in BUDGETS],
                sets=rows, feasible_curves_N_K=feasible)


if __name__ == '__main__':
    result = report()
    (HERE/'power.json').write_text(json.dumps(result, separators=(',', ':'))+'\n')
    for entry in result['sets']:
        if entry['first']:
            print(entry)
    print('Expected certificate count at 125 draws',result['expected_certificates'][1])
