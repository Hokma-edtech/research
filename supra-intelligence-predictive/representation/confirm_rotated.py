"""Independent confirmation, restricted to the rotated task. Primary control is poly2."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import numpy as np
from scipy.stats import t
from online import trial, T

METHODS = ('refined', 'poly2', 'poly2_low', 'poly2_high', 'svm', 'learned', 'old', 'oracle')
SEEDS = tuple(124000 + 10*i for i in range(48))


def one(seed):
    result = trial(seed, methods=METHODS, cases=('rotated',))
    return [seed, result['audits'], *[result['cases']['rotated'][m][1] for m in METHODS]]


def summarize(rows):
    data = np.array(rows)[:, 2:]
    n = len(rows)
    results = {}
    for i, method in enumerate(METHODS):
        difference = data[:, i] - data[:, 0]
        gap = difference.mean()
        se = difference.std(ddof=1) / np.sqrt(n)
        margin = t.ppf(.975, n-1) * se
        results[method] = dict(value=data[:, i].mean(), gap_vs_refined=gap,
                               paired_se=se, ci95=[gap-margin, gap+margin],
                               refined_wins=int((difference > 0).sum()))
    return dict(case='rotated', baseline_seed=70017, primary_control='poly2',
                horizon=T, n=n, methods=METHODS, summary=results,
                columns=['seed','audits',*METHODS], rows=rows)


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=4) as workers:
        report = summarize(list(workers.map(one, SEEDS)))
    Path(__file__).with_name('replication.json').write_text(json.dumps(report, indent=2)+'\n')
    print(report['summary'])
