"""Post hoc stress test. Every query succeeds but one July record in four is misrouted."""
from collections import Counter
import json
from facts import ROOT, TEST, YEARS, load
from model import Tiny, route_prompt, answer_prompt
from study import training, QUESTIONS, gold, SEEDS


def audit(rows, model, hide_key):
    methods = ('reader', 'arithmetic', 'agree', 'keyed_agree')
    counts = {m: Counter(total=0, released=0, wrong=0) for m in methods}
    for i, (name, code, zone, x) in enumerate(rows):
        for j, year in enumerate(TEST):
            offset = 2*YEARS.index(year)
            actual = x[offset:offset+2]
            routed = rows[(i+1) % len(rows)] if i % len(TEST) == j else rows[i]
            values = [actual[0], routed[3][offset+1]]
            received_key = (zone if hide_key else routed[2], year, 7)
            for word in QUESTIONS:
                q = route_prompt(name, code, zone, year, word, [100]*4)
                token = model.next_token(answer_prompt(q, 'SS', values))
                arithmetic = gold(values, word)
                agrees = token == arithmetic
                actions = [token, arithmetic, token if agrees else None,
                           token if agrees and received_key == (zone, year, 7) else None]
                for m, action in zip(methods, actions):
                    counts[m]['total'] += 1
                    if action is not None:
                        counts[m]['released'] += 1
                        counts[m]['wrong'] += int(action != gold(actual, word))
    return counts


def run():
    rows = load()
    pairs = training(rows[:96])
    result = {'honest_keys':[], 'mislabelled_keys':[]}
    for seed in SEEDS:
        model = Tiny(seed).train(pairs)
        for label in result:
            result[label].append(audit(rows[120:], model, label=='mislabelled_keys'))
    for label, records in list(result.items()):
        pooled = {}
        for m in records[0]:
            total = sum((r[m] for r in records), Counter())
            pooled[m] = dict(coverage=total['released']/total['total'],
                             selective_error=total['wrong']/total['released'])
        result[label] = dict(seeds=SEEDS, counts=records, pooled=pooled)
    return result


if __name__ == '__main__':
    report = run()
    (ROOT/'integrity.json').write_text(json.dumps(report, indent=2)+'\n')
    for name, row in report.items():
        print(name, row['pooled'])

