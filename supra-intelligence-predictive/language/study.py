"""Run paired verification with either local training or a structured external reader."""
import argparse
import json
from pathlib import Path
import time
import numpy as np
from facts import TRAIN, DEV, TEST, YEARS, ROOT, load
from model import ROUTES, Tiny, External, route_prompt, answer_prompt

POLICIES = ('native', 'planned', 'greedy', 'random', 'cheap')
METRICS = ('correct', 'answered', 'calls', 'cost', 'expected_coverage', 'route_agreement')
QUESTIONS = ('same', 'different')
SEEDS = (837, 838, 839)


def source_indices(route):
    if route not in ROUTES:
        raise ValueError('infeasible route')
    return [int(route[0]=='P'), 2+int(route[1]=='P')]


def coverage(p, route):
    i,j = source_indices(route)
    return int(p[i])*int(p[j])/10000


def plan(p):
    return max(ROUTES, key=lambda route: coverage(p, route))


def greedy(p):
    first = 'P' if p[1] > 2*p[0] else 'S'
    second = 'P' if first=='S' and p[3] > 2*p[2] else 'S'
    return first+second


def status(rng):
    return rng.integers([10,55,10,55], [96,100,96,100]).tolist()


def gold(values, question):
    return 'YES' if (values[0] == values[1]) == (question == 'same') else 'NO'


class Tools:
    """Only the harness owns the full tables. The model gets explicit observations."""
    def __init__(self, rows):
        self.codes = {name: c for name,c,z,x in rows}
        self.zones = {c: z for name,c,z,x in rows}
        self.minute = {(z,y,m): x[2*j+m] for name,c,z,x in rows
                       for j,y in enumerate(YEARS) for m in (0,1)}

    def start(self, name, year, question, p):
        code = self.codes[name]
        return route_prompt(name, code, self.zones[code], year, question, p)

    def fetch(self, request, route, outcomes):
        observations = []
        cost = calls = 2
        for month, i in enumerate(source_indices(route)):
            calls += 1
            cost += 1+i%2
            if not outcomes[i]:
                return None, calls, cost
            observations.append(self.minute[request['zone'], request['year'], month])
        return observations, calls, cost


def training(rows):
    rng = np.random.default_rng(697112)
    pairs = []
    for name, c, z, x in rows:
        for j, year in enumerate(TRAIN):
            values = x[2*j:2*j+2]
            for question in QUESTIONS:
                for _ in range(8):
                    p = status(rng)
                    q = route_prompt(name, c, z, year, question, p)
                    pairs.append((q, plan(p)))
                for route in ROUTES:
                    pairs.append((answer_prompt(q, route, values), gold(values, question)))
    return pairs


def evaluate(model, rows, years, seed, audit=False):
    tools = Tools(rows)
    rng = np.random.default_rng(seed)
    by_region = np.zeros((len(rows), len(POLICIES), len(METRICS)))
    diag = np.zeros(8)
    omitted = 0
    latency = np.zeros(len(POLICIES))
    for k,(name,c,z,x) in enumerate(rows):
        for year in years:
            j = 2*YEARS.index(year)
            p = status(rng)
            outcomes = rng.random(4) < np.asarray(p)/100
            reference = x[j:j+2]
            choose = ROUTES[int(rng.integers(3))]
            for question in QUESTIONS:
                q = tools.start(name, year, question, p)
                target = gold(reference, question)
                for i, method in enumerate(POLICIES):
                    start = time.perf_counter()
                    if method == 'native':
                        token = model.next_token(q)
                    elif method == 'planned':
                        token = plan(p)
                    elif method == 'greedy':
                        token = greedy(p)
                    elif method == 'random':
                        token = choose
                    else:
                        token = 'SS'
                    obs, calls, cost = tools.fetch(q, token, outcomes)
                    pred = model.next_token(answer_prompt(q, token, obs)) if obs else None
                    latency[i] += time.perf_counter()-start
                    by_region[k,i] += [pred==target, pred is not None, calls, cost,
                                       coverage(p, token), token==plan(p)]
            if audit:
                # These forced probes are outside the main budgeted comparison.
                route = plan(p)
                changed = [reference[0], rows[(k+1)%len(rows)][3][j+1]]
                guesses = []
                for word in QUESTIONS:
                    q = tools.start(name, year, word, p)
                    predict = lambda pair: model.next_token(answer_prompt(q, route, pair))
                    original = predict(reference)
                    guesses.append(original)
                    original_y, new_y = gold(reference, word), gold(changed, word)
                    diag[0] += original == original_y
                    diag[1] += predict([0,0]) == original_y
                    diag[2] += predict(changed) == new_y
                    diag[3] += 1
                    if original_y != new_y:
                        diag[4] += predict(changed) != original
                        diag[5] += 1
                diag[6] += guesses[0] != guesses[1]
                diag[7] += 1
        if audit:
            p = status(rng)
            p[2:] = [0,0]
            for word in QUESTIONS:
                q = tools.start(name, years[0], word, p)
                for route in [model.next_token(q), plan(p)]:
                    obs, _, _ = tools.fetch(q, route, [True,True,False,False])
                    omitted += int(obs is not None)
    return by_region/(len(years)*2), diag, omitted, latency


def summarize(data):
    scores = {}
    for method, record in zip(POLICIES, data.mean(axis=0)):
        scores[method] = dict(zip(METRICS, record))
        scores[method]['selective_error'] = 1-record[0]/record[1] if record[1] else None
    return scores


def study(path=None):
    rows = load()
    pairs = training(rows[:96]) if not path else []
    report = {'engine':'external' if path else 'tiny', 'training_examples':len(pairs),
              'seeds':[], 'test_regions':len(rows[120:]), 'test_prompts':len(rows[120:])*8}
    datasets = []
    totals = np.zeros(8)
    for seed in ((None,) if path else SEEDS):
        start = time.perf_counter()
        model = External(path) if path else Tiny(seed).train(pairs)
        setup = time.perf_counter()-start
        try:
            dev, *_ = evaluate(model, rows[96:120], DEV, 3507)
            data, diag, omitted, latency = evaluate(model, rows[120:], TEST, 3508, True)
            record = dict(seed=seed, train_seconds=setup, test_seconds=dict(zip(POLICIES,latency)),
                          dev=summarize(dev), test=summarize(data), released_on_omission=omitted)
            if path:
                record['total_usage_including_diagnostics'] = dict(model.usage)
            report['seeds'].append(record)
            datasets.append(data)
            totals += diag
        finally:
            model.close()
    pooled = np.mean(datasets, axis=0)
    report['test'] = summarize(pooled)
    delta = pooled[:,1,0]-pooled[:,0,0]
    bootstrap = np.random.default_rng(8997).choice(delta, size=(10000,len(delta))).mean(axis=1)
    report['primary'] = dict(planned_minus_native=delta.mean(), ci95=np.quantile(bootstrap,[.025,.975]).tolist(),
                             deltas_by_code={r[1]:d for r,d in zip(rows[120:],delta)})
    report['controls'] = dict(full_evidence_accuracy=totals[0]/totals[3],
                              zero_readings_accuracy=totals[1]/totals[3],
                              reassigned_july_accuracy=totals[2]/totals[3],
                              changed_answer_on_flipped_truth=totals[4]/totals[5],
                              complement_consistency=totals[6]/totals[7])
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--engine', help='path to a stateless local JSON-lines adapter')
    args = parser.parse_args()
    result = study(args.engine)
    destination = ROOT/('external_results.json' if args.engine else 'results.json')
    destination.write_text(json.dumps(result, indent=2)+'\n')
    print(result['test'], result['controls'], result['primary']['ci95'])

