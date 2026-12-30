"""Build two disjoint information views for the pilot, without answer labels."""
from pathlib import Path
import json
import numpy as np

BASE = Path(__file__).resolve().parent


def prepare():
    snapshot = json.loads((BASE.parent/'language'/'facts.json').read_text())
    rows = snapshot['rows'][-96:]
    draws = np.random.default_rng(93811)
    weather = np.random.default_rng(93812)
    facts, rates = [], []
    for num, (i, j) in enumerate(draws.permutation(len(rows)).reshape(-1, 2), 1):
        year = int(draws.choice([2000, 2010, 2015, 2024]))
        k = 2*snapshot['years'].index(year)
        pair = []
        for index in (i, j):
            name, code, zone, offsets = rows[index]
            pair.append([name, code, zone, offsets[k], offsets[k+1]])
        facts.append([num, year, *pair])
        row = []
        for _ in range(4):
            sa, sb = weather.integers(15, 91, size=2)
            pa, pb = weather.integers([sa+1, sb+1], 100)
            row.append([int(sa), int(pa), int(sb), int(pb)])
        rates.append([num, *row])
    for name, values in [('rates', rates), ('evidence', facts)]:
        (BASE/(name+'.jsonl')).write_text(''.join(json.dumps(v, ensure_ascii=False)+'\n'
                                                   for v in values))


if __name__ == '__main__':
    prepare()
