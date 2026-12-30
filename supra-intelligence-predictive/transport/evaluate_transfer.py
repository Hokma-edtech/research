"""The evaluator owns the true laws. Only observations reach certified.py."""
from time import perf_counter
import json
import numpy as np
from certified import (TAIL, ROOT, DELTA, interval, fit_probe, first_probe, compatible,
                       policy_bounds, robust)
from validation import setup, freeze, TARGETS, exact
from circuits import Law

N_SOURCE, N_TARGET = 131072,8192
MIXTURES = (0.,.25,.5,.75,1.)


def unlabelled(probability, seed, n):
    """Draw full potential reports for offline replay. Never draw a target label."""
    rng = np.random.default_rng(seed)
    i = rng.integers(len(probability),size=n)
    cdf = probability.cumsum(axis=1)
    cdf[:,-1] = 1.
    outcome = (rng.random((n,1)) >= cdf[i]).sum(axis=1)
    return i,outcome


def estimate(prob, seed):
    i,s = unlabelled(prob,seed,N_SOURCE)
    hist = np.bincount(i*64+s, minlength=len(prob)*64)
    return hist.reshape(len(prob),64)/N_SOURCE


def labelled(joint,seed):
    rng = np.random.default_rng(seed)
    i = rng.integers(len(joint),size=N_SOURCE)
    cdf = joint.reshape(len(joint),-1).cumsum(axis=1)
    cdf[:,-1] = 1.
    row = (rng.random((N_SOURCE,1))>=cdf[i]).sum(axis=1)
    return i,row//2,row%2,rng.random(N_SOURCE)


def check(selection, true_joint, plans):
    if not selection['weights']:
        return dict(coverage=0.,risk=None,unseen_flip_risk=None)
    c,r = 0.,0.
    for w,plan in zip(selection['weights'],plans):
        if w>0:
            entry = exact(plan, true_joint)
            c += w*entry['coverage']
            r += w*entry['coverage']*(entry['risk'] or 0.)
    return dict(coverage=c,risk=r/c,unseen_flip_risk=.3+.4*r/c)


def run():
    start = perf_counter()
    data, model = setup()
    plans = [freeze(model,t) for t in TARGETS]
    sources = [Law().joint(data), Law(1.3,-.5,.15,.08).joint(data)]
    marginal = [law.sum(axis=2) for law in sources]
    fit = [estimate(p,943001+j) for j,p in enumerate(marginal)]
    probes = {'dynamic':fit_probe(*fit), 'first':first_probe(*fit)}
    validation = [labelled(law,943003+j) for j,law in enumerate(sources)]
    calibration = [policy_bounds(plans,obs) for obs in validation]
    probe_bounds = {}
    for name,(bit,cost) in probes.items():
        probe_bounds[name] = [interval(int(bit[i,s].sum()), len(i))
                              for i,s,_,_ in validation]
    report = dict(source_n=N_SOURCE,target_n=N_TARGET,one_tail=TAIL,targets=TARGETS,
                  calibration=calibration,source_probes=probe_bounds,tests=[])
    for j,w in enumerate(MIXTURES):
        visible = (1-w)*marginal[0]+w*marginal[1]
        i,s = unlabelled(visible,943100+j,N_TARGET)
        result = dict(weight=w,probes={},selected={})
        regions = {'none':(0.,1.)}
        for name,(bit,cost) in probes.items():
            count = int(bit[i,s].sum())
            obs = interval(count,len(i))
            regions[name] = compatible(*probe_bounds[name],obs)
            result['probes'][name] = dict(count=count,interval=obs,
                                           mean_cost=float(cost[i,s].mean()))
        for name, region in regions.items():
            result['selected'][name] = robust(calibration,region)
        for eps in (.001,.005,.02,.10,.30):
            result['selected']['robust_'+str(eps)] = robust(calibration,regions['dynamic'],eps)
        # External checks only. No true target joint probabilities enter fitting.
        truth = (1-w)*sources[0]+w*sources[1]
        for name,chosen in result['selected'].items():
            chosen['check'] = check(chosen,truth,plans)
        report['tests'].append(result)
    report['seconds'] = perf_counter()-start
    return report


if __name__=='__main__':
    out = run()
    for r in out['tests']:
        print(r['weight'],[(m,round(v['lower'],4),round(v['check']['risk'] or 0,4))
                           for m,v in r['selected'].items()])
    (ROOT/'results.json').write_text(json.dumps(out,indent=2)+'\n')
