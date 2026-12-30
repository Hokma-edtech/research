"""Added feasible no-replacement baseline, using results in other repositories."""
from itertools import permutations
import json
import numpy as np
from replay_agents import read, ROOT


def run():
    repo, rows = read()
    values = []
    for a,b in permutations(rows.values(),2):
        total = np.zeros(3)
        for r in np.unique(repo):
            test = repo == r
            def score(x):
                return x[~test,0].sum(), -x[~test,2].sum()
            total += max((a,b),key=score)[test].sum(axis=0)
        values.append(total/len(repo))
    data = np.asarray(values)
    return dict(metrics=['resolution','calls','cost'],mean=data.mean(axis=0).tolist(),
                pairs=data.tolist())


if __name__ == '__main__':
    out = run()
    print(out['mean'])
    (ROOT/'single.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
