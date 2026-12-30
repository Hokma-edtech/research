"""Export compact records for review. Full stream logs are reproducible locally."""
from pathlib import Path
import json
from itertools import combinations
import numpy as np
from evaluate import summarize,CASES,METHODS

folder=Path(__file__).parent
def save(name,body):
    (folder/name).write_text(json.dumps(body,indent=2)+'\n')

if __name__=='__main__':
    report=json.loads((folder/'summary.json').read_text())
    for i,label in enumerate(('first','replication','holdout'),1):
        runs=[json.loads(line) for line in (folder/f'runs{i}.jsonl').read_text().splitlines()]
        assert summarize(runs)==report[label]
        save(label+'.json',report[label])
        if i==3:
            axes=[list(c) for j in range(1,7) for c in combinations(range(6),j)]
            record=runs[0]['cases']['higher']
            save('example.json',dict(seed=runs[0]['seed'],truth=record['truth'],
               learned=[dict(h,variables=axes[h['axis']]) for h in record['synthesis']]))
            assert axes[45]==[0,1,3,5]
            assert any(h['axis']==45 and h['first_round']==1016 and h['audit_count']==128 and
                       h['left']==5 and h['right']==13 for h in record['synthesis'])
            summary={'method_order':METHODS,'case_order':CASES,
                     'records':'seed, audit count, then eight vectors of mean joint losses in case order'}
            with (folder/'paired.jsonl').open('w') as f:
                f.write(json.dumps(summary)+'\n')
                for run in runs:
                    data=[[run['cases'][c]['methods'][m]['loss'] for m in METHODS] for c in CASES]
                    f.write(json.dumps([run['seed'],run['audits'],*data])+'\n')
    save('pooled.json',dict(setup=report['plan'],means=report['summary']))
