"""Score recorded decisions by integer enumeration over source conditions."""
from itertools import combinations
from math import prod
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
OPTIONS = [''.join(x) for x in combinations('1234', 2)]


def gold(row):
    a, b = [abs(x[3] - x[4]) for x in row[2:]]
    return 'F' if a > b else 'S' if a < b else 'E'


def numerator(row, choice, independent=False):
    if choice not in OPTIONS:
        return 0
    pair = [(s[int(str(i) in choice)], s[2+int(str(i) in choice)])
            for i, s in enumerate(row[1:], 1)]
    if independent:
        return prod(a+b for a,b in pair)
    return sum(prod(conditions) for conditions in zip(*pair))


def read(name):
    return [json.loads(line) for line in (ROOT/(name+'.jsonl')).read_text().splitlines()]


def score():
    rates, evidence = read('rates'), read('evidence')
    assert len(rates) == len(evidence) == 48
    answer = [gold(row) for row in evidence]
    replies = json.loads((ROOT/'choices.json').read_text())
    def padded(name):
        return (replies[name].split()+['?']*48)[:48]
    reader = padded('reader')
    right = [a == b for a,b in zip(reader, answer)]
    routes = {key:padded(key) for key in ('unaided','tools')}
    for key in ('exact','independent'):
        routes[key] = [max(OPTIONS, key=lambda c:numerator(row,c,key=='independent'))
                       for row in rates]
    best = [numerator(row,c) for row,c in zip(rates, routes['exact'])]
    out = dict(gold=answer, correct_reads=sum(right), n=len(rates), methods={})
    for key, decisions in routes.items():
        values = [numerator(row,c) for row,c in zip(rates, decisions)]
        correct = sum(v for v,r in zip(values,right) if r)
        scale = len(values)*2*100**4
        out['methods'][key] = dict(choices=decisions, numerators=values,
            optimal=sum(a==b for a,b in zip(values,best)), valid=sum(c in OPTIONS for c in decisions),
            coverage=sum(values)/scale, supported=correct/scale,
            selective_error=1-correct/sum(values) if sum(values) else None)
    main = out['methods']
    out['planned_minus_unaided'] = main['exact']['supported']-main['unaided']['supported']
    return out


if __name__ == '__main__':
    result = score()
    (ROOT/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Correct reads',result['correct_reads'])
    for name, info in result['methods'].items():
        print(name,info['valid'],info['optimal'],info['coverage'],info['supported'])
