"""Reproducible multi-hop predictive identifiability benchmark.

Synthetic latent binary tree; the topology is public but each node's bit is
hidden and revealed only via a (possibly noisy) unit-cost oracle call.
No model receives the hidden bits or an answer before making its prediction.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np


def truth(bits, depth):
    i = 0
    for _ in range(depth):
        i = 2 * i + 1 + int(bits[i])
    return int(bits[i])


def posterior(signed, noise):
    if noise == 0:
        return np.where(signed > 0, 1., np.where(signed < 0, 0., .5))
    z = np.clip(signed * math.log((1 - noise) / noise), -700, 700)
    return 1 / (1 + np.exp(-z))


def values_and_reach(q, depth):
    """Marginal target probability and probability of reaching each node."""
    v = q.copy()
    w = np.ones_like(q)
    for level in range(depth - 1, -1, -1):
        a, b = 2**level - 1, 2**(level + 1) - 1
        v[a:b] = (1-q[a:b])*v[2*a+1:2*b+1:2] + q[a:b]*v[2*a+2:2*b+2:2]
    for level in range(depth):
        a, b = 2**level - 1, 2**(level + 1) - 1
        w[2*a+1:2*b+1:2] = w[a:b]*(1-q[a:b])
        w[2*a+2:2*b+2:2] = w[a:b]*q[a:b]
    return v, w


def certificate(q, depth):
    path = []
    i = 0
    product = 1.
    for level in range(depth + 1):
        path.append(i)
        bit = int(q[i] >= .5)
        product *= max(q[i], 1-q[i])
        if level == depth:
            return path, bit, product
        i = 2*i + 1 + bit


def entropy(p):
    p = np.clip(p, 1e-15, 1-1e-15)
    return -p*np.log(p) - (1-p)*np.log1p(-p)


def epig(q, depth, noise):
    """Exact one-step predictive information gain, not parameter entropy."""
    v, w = values_and_reach(q, depth)
    a = 2**depth - 1
    derivative = w.copy()
    derivative[:a] *= v[2:2*a+2:2] - v[1:2*a+1:2]
    s = noise + (1-2*noise)*q
    q1 = np.divide(q*(1-noise), s, out=q.copy(), where=s>0)
    q0 = np.divide(q*noise, 1-s, out=q.copy(), where=s<1)
    return entropy(v[0]) - s*entropy(v[0]+derivative*(q1-q)) - (1-s)*entropy(v[0]+derivative*(q0-q))


def select_max(scores, rng, mask=None):
    if mask is not None:
        scores = np.where(mask, scores, -np.inf)
    candidates = np.flatnonzero(scores >= np.max(scores)-1e-13)
    return int(rng.choice(candidates))


def run_episode(bits, depth, budget, policy, rng, noise=0., model_noise=0., delta=.05):
    n = len(bits)
    signed = np.zeros(n, dtype=int)
    calls = np.zeros(n, dtype=int)
    # Static policies are chosen without observing any labels.
    if policy == "random":
        static = rng.permutation(n)
    elif policy == "leaves":
        static = rng.permutation(np.arange(2**depth-1, n))
    elif policy == "breadth_first":
        static = np.arange(n)
    if policy in ("random", "leaves", "breadth_first"):
        budget = min(budget, len(static))
    stopped = False
    for step in range(budget):
        q = posterior(signed, model_noise)
        if policy == "certificate":
            path, _, lower = certificate(q, depth)
            if lower >= 1-delta:
                stopped = True
                break
            # Most uncertain bit on current MAP witness. Ties: shallower first.
            i = min(path, key=lambda j: abs(q[j]-.5))
        elif policy == "epig":
            scores = epig(q, depth, model_noise)
            i = select_max(scores, rng, calls==0 if noise==0 else None)
        elif policy == "one_pass":
            # No repeats. Stop when a full MAP route has been observed.
            path, _, _ = certificate(q, depth)
            pending = [j for j in path if calls[j]==0]
            if not pending:
                break
            i = pending[0]
        else:
            i = int(static[step])
        observation = int(bits[i]) ^ int(rng.random() < noise)
        signed[i] += 1 if observation else -1
        calls[i] += 1
    q = posterior(signed, model_noise)
    p = float(values_and_reach(q, depth)[0][0])
    path, witnessed_answer, lower = certificate(q, depth)
    # Abstention semantics: output only if a witness is guaranteed by lower bound.
    certified = lower >= 1-delta
    proposed = int(p > .5) if p != .5 else int(rng.integers(2))
    answer = witnessed_answer if certified else proposed
    y = truth(bits, depth)
    marginal_cert = max(p, 1-p) >= 1-delta
    return (answer == y, (p-y)**2, certified, certified and answer != y,
            int(calls.sum()), max(p, 1-p), lower, marginal_cert,
            marginal_cert and proposed != y)


def summarize(rows):
    x = np.asarray(rows, dtype=float)
    count = len(x)
    cert = int(x[:,2].sum())
    wrong = int(x[:,3].sum())
    m_cert = int(x[:,7].sum())
    m_wrong = int(x[:,8].sum())
    acc = float(x[:,0].mean())
    return {"episodes":count, "accuracy":acc,
            "accuracy_mc_se":math.sqrt(acc*(1-acc)/count),
            "brier":float(x[:,1].mean()), "certificate_coverage":cert/count,
            "certified_errors":wrong, "certified_count":cert,
            "selective_error":wrong/cert if cert else None,
            "mean_calls":float(x[:,4].mean()),
            "mean_posterior_confidence":float(x[:,5].mean()),
            "mean_witness_lower_bound":float(x[:,6].mean()),
            "marginal_threshold_coverage":m_cert/count,
            "marginal_threshold_count":m_cert, "marginal_threshold_errors":m_wrong,
            "marginal_threshold_selective_error":m_wrong/m_cert if m_cert else None}


def experiment(trials, seed):
    rng = np.random.default_rng(seed)
    result = {"seed":seed, "numpy":np.__version__, "trials_per_setting":trials,
              "noiseless":[], "noisy":[]}
    for d in (3, 5, 7, 9):
        b = d+1
        worlds = rng.integers(0, 2, size=(trials, 2**(d+1)-1), dtype=np.int8)
        for policy in ("certificate", "epig", "random", "leaves", "breadth_first"):
            local = np.random.default_rng(rng.integers(2**63))
            rows = [run_episode(w,d,b,policy,local) for w in worlds]
            result["noiseless"].append({"depth":d, "budget":b, "policy":policy,
                                        "nonadaptive_accuracy_upper_bound":.5+.5*min(1,b/2**d),
                                        **summarize(rows)})
    # Learn the unknown symmetric flip rate from an independent labelled calibration sample.
    calibration_n, true_noise, alpha, delta = 2000, .10, .01, .05
    flips = int((rng.random(calibration_n)<true_noise).sum())
    estimate = flips/calibration_n
    upper = min(.5, estimate+math.sqrt(math.log(1/alpha)/(2*calibration_n)))
    result["calibration"] = {"n":calibration_n,"flips":flips,"estimate":estimate,
                             "upper":upper,"alpha":alpha,"true_noise":true_noise,
                             "delta":delta}
    assert upper < .5, "No nontrivial noise certificate from calibration"
    d = 5
    worlds = rng.integers(0, 2, size=(trials, 2**(d+1)-1), dtype=np.int8)
    for b in (12, 30, 60):
        for label, policy, assumed_noise in [
            ("robust_certificate", "certificate", upper),
            ("plug_in_certificate", "certificate", estimate),
            ("known_noise_certificate", "certificate", true_noise),
            ("epig_known_noise", "epig", true_noise),
            ("one_pass_known_noise", "one_pass", true_noise)]:
            local = np.random.default_rng(rng.integers(2**63))
            rows = [run_episode(w,d,b,policy,local,true_noise,assumed_noise,delta) for w in worlds]
            result["noisy"].append({"depth":d,"budget":b,"policy":label,
                                     "model_noise":assumed_noise, **summarize(rows)})
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=20261230)
    parser.add_argument("--out", type=Path, default=Path(__file__).with_name("results.json"))
    args = parser.parse_args()
    args.out.write_text(json.dumps(experiment(args.trials,args.seed),indent=2)+"\n")
    print(args.out)
