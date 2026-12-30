"""Run in this directory with OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1."""
from dataclasses import asdict
from pathlib import Path
import json
from time import perf_counter, process_time

import numpy as np
from scipy.stats import t

from circuits import Law, sample, fit_premises
from planning import Belief, fit_rank, terminal_weights, SPENT, CALLS, MATCH

ROOT = Path(__file__).resolve().parent
CUTS = np.array([.5, .7, .8, .9, .95, .99])
INDEX = list(CUTS).index(.9)
METHODS = ('passive', 'random', 'epig', 'ec2', 'forced', 'certificate', 'rank',
           'oracle_forced', 'oracle_certificate')


def metrics(model, truth, pi):
    w = terminal_weights(pi)
    # Every assignment of all six potential sensor outputs reaches a terminal.
    np.testing.assert_allclose(w @ MATCH, 1., atol=1e-12)
    w *= truth.mass
    p, q = model.p, truth.p
    error = np.where(p >= .5, 1-q, q)
    records = np.stack([(w * (1-error)).sum(1), w @ SPENT, w @ CALLS,
                        (w * (q*(1-p)**2 + (1-q)*p**2)).sum(1),
                        -(w * (q*np.log(p) + (1-q)*np.log1p(-p))).sum(1)], axis=1)
    accepted = w[:, :, None] * (model.conf[:, :, None] >= CUTS)
    cov = accepted.sum(axis=1)
    wrong = (accepted * error[:, :, None]).sum(axis=1)
    return records, cov, wrong


def risk(c, e):
    return dict(coverage=float(c), risk=float(e/c) if c else None)


def actual(batch, true_law, fitted, rank, cutoffs=None):
    start = perf_counter()
    model = Belief(fitted.joint(batch))
    fit_seconds = perf_counter() - start
    start = perf_counter()
    truth = Belief(true_law.joint(batch))
    truth_seconds = perf_counter() - start
    raw, report, calibrated = {}, {}, {}
    for method in METHODS:
        belief = truth if method.startswith('oracle_') else model
        start = perf_counter()
        policy = belief.select(method.removeprefix('oracle_'), rank)
        seconds = perf_counter() - start
        records, cov, wrong = metrics(belief, truth, policy)
        raw[method] = np.column_stack((records[:, :2], cov[:, INDEX], wrong[:, INDEX]))
        c = cov.mean(axis=0)
        e = wrong.mean(axis=0)
        if cutoffs is None:
            valid = np.flatnonzero((c > 0) & (e <= .1*c))
            j = int(valid[0]) if len(valid) else None
        else:
            j = cutoffs[method]
        calibrated[method] = j
        row = dict(zip(('accuracy', 'cost', 'calls', 'brier', 'log_loss'), records.mean(0)))
        row.update(plan_seconds=seconds, curve=[risk(u, v) for u, v in zip(c, e)],
                   calibrated=(dict(cut=None, **risk(0., 0.)) if j is None else
                               dict(cut=float(CUTS[j]), **risk(c[j], e[j]))))
        report[method] = row
    for m in METHODS:
        assert np.all(raw[m][:, 0] <= raw['oracle_forced'][:, 0] + 1e-10)
    assert np.all(raw['oracle_certificate'][:, 3] <= .1*raw['oracle_certificate'][:, 2] + 1e-10)
    return dict(fitted_belief_seconds=fit_seconds, true_belief_seconds=truth_seconds,
                results=report), raw, calibrated


def intervals(records, seeds):
    result = {}
    groups = np.unique(seeds)
    for key, other in records.items():
        if key == 'rank':
            continue
        d = records['rank'][:, :3] - other[:, :3]
        block = np.array([d[seeds == s].mean(axis=0) for s in groups])
        diff = block.mean(axis=0)
        margin = t.ppf(.975, len(groups)-1) * block.std(axis=0, ddof=1)/np.sqrt(len(groups))
        result[key] = {name: [m, m-h, m+h] for name, m, h in
                       zip(('accuracy', 'cost', 'coverage'), diff, margin)}
    return result


def write_json(name, data):
    (ROOT / name).write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')


def save_paired(name, batch, records):
    with (ROOT / (name + '.csv')).open('w') as f:
        f.write('circuit,seed,policy,accuracy,cost,coverage,accepted_error_mass\n')
        for i, seed in enumerate(batch.seeds):
            for j, method in enumerate(METHODS):
                data = ','.join(format(x, '.7f') for x in records[method][i])
                f.write(f'{i},{seed},{j},{data}\n')


def run():
    started = perf_counter()
    cpu = process_time()
    seen = set()
    train = sample([38001], 128, seen)
    fitted = fit_premises(train)
    rank, examples = fit_rank(Belief(fitted.joint(train)))
    logged = dict(method_order=METHODS, thresholds=CUTS.tolist(), learned=asdict(fitted),
                  training_seconds=perf_counter()-started, action_labels=examples)
    calibration = sample([38002], 64, seen)
    result, _, cuts = actual(calibration, Law(), fitted, rank)
    write_json('calibration.json', result)
    logged['cutoffs'] = {m: None if j is None else CUTS[j] for m, j in cuts.items()}
    ordinary = sample(range(38100, 38108), 16, seen)
    deep = sample(range(38200, 38208), 16, seen, deep=True)
    logged['distinct_truth_tables'] = len(seen)
    for name, batch, law in [('ordinary', ordinary, Law()), ('deeper', deep, Law()),
                             ('shift', ordinary, Law(1.3, -.5, .15, .08)),
                             ('omitted', ordinary, Law(omitted=.30)),
                             ('impossible', ordinary, Law(omitted=.50))]:
        result, raw, _ = actual(batch, law, fitted, rank, cuts)
        result['rank_minus_control'] = intervals(raw, batch.seeds)
        write_json(name + '.json', result)
        save_paired(name, batch, raw)
        print(name, 'accuracy cost coverage risk')
        for key, v in result['results'].items():
            curve = v['curve'][INDEX]
            print(key, *(None if x is None else round(x, 5)
                         for x in (v['accuracy'], v['cost'], curve['coverage'], curve['risk'])))
    logged.update(wall_seconds=perf_counter()-started, cpu_seconds=process_time()-cpu)
    write_json('run.json', logged)


if __name__ == '__main__':
    run()
