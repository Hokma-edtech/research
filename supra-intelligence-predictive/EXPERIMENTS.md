# Initial experiments (2026-12-30)

## Protocol

Executed locally with NumPy, random seed 20261230, 500 independently sampled
latent worlds per depth (shared across policies at that depth), and 500 shared
noisy-test worlds. Policies receive only public topology and the unit-cost
observations they request. Random draws use deterministic seeded generators.
All 3 unit tests passed, including exhaustive 128-world depth-2 validation of
exact marginal calculations, one-step information gain and certificate
soundness; and noiseless adaptive correctness for every depth-2 world.

The noiseless policy is a witness planner, while EPIG is exact one-step expected
label entropy reduction; both know the topology and uniform bit prior.
Nonadaptive controls are uniformly sampled nodes, leaves-only, and breadth-first.
The EPIG policy breaks tied scores randomly. All share the same oracle-call cap.
This is a benchmark of structural evidence search, **not** a comparison of
learning algorithms or a test using an LLM.

## Noiseless: forced prediction accuracy (%)

| Depth | Calls | Adaptive witness | Exact EPIG | Random | Leaves only | Breadth first |
|---:|---:|---:|---:|---:|---:|---:|
| 3 | 4 | 100.0 | 68.4 | 61.0 | 59.0 | 52.4 |
| 5 | 6 | 100.0 | 59.8 | 54.6 | 49.4 | 51.4 |
| 7 | 8 | 100.0 | 54.4 | 50.2 | 52.8 | 50.4 |
| 9 | 10 | 100.0 | 55.2 | 50.2 | 48.2 | 52.8 |

At depth 9 the topology has 1023 nodes and 512 leaves. The adaptive method
visits the 10-node witness, independent of the breadth of the tree. Theorem 1
bounds the population forced accuracy of **any** nonadaptive policy with
10 observations by 50.9765625%. The empirical values may exceed that population
bound by Monte Carlo variation. The empirical standard error of each forced
accuracy is recorded in results.json; e.g. EPIG at depth 9 has approximately
2.22 percentage points MC standard error. This is a designed hard case for
myopic information gain, not proof of superiority on arbitrary tasks.
The witness policy's noiseless result is also guaranteed by the theorem.

## Noisy evidence

True flip probability 10%; separate calibration sample of 2,000 labelled
reports gave 192 flips, p_hat=0.096. The one-sided Hoeffding upper bound at
alpha=0.01 is U=0.1299307021. The robust policy certifies only a path whose
product of bit confidence lower bounds exceeds 0.95. Depth 5.
We report **both** witness coverage and thresholding the full predictive
marginal for each policy, to avoid handicapping the EPIG baseline. The latter
uses the policy's own noise parameter; its use with the conservative or plug-in
parameter does not enjoy Theorem 2's witness guarantee. EPIG and one-pass
baseline know the true noise rate (oracle advantage).

| Cap | Policy | Forced acc. | Witness cov. | Errors/cert. | Marginal cov. | Errors/marginal accepted | Mean calls |
|---:|---|---:|---:|---:|---:|---:|---:|
| 12 | Robust witness | 80.4% | 0.0% | — | 0.0% | — | 12.00 |
| 12 | EPIG | 66.4% | 0.0% | — | 0.2% | 0/1 | 12.00 |
| 30 | Robust witness | 98.0% | 87.8% | 2/439 | 91.8% | 2/459 | 22.72 |
| 30 | Plug-in witness | 97.6% | 96.0% | 11/480 | 97.0% | 11/485 | 19.37 |
| 30 | Known-noise witness | 96.0% | 91.2% | 8/456 | 95.2% | 8/476 | 20.70 |
| 30 | EPIG | 93.2% | 30.2% | 1/151 | 72.8% | 4/364 | 30.00 |
| 30 | One pass | 71.4% | 0.0% | — | 0.0% | — | 6.00 |
| 60 | Robust witness | 98.8% | 100.0% | 6/500 | 100.0% | 6/500 | 23.82 |
| 60 | EPIG | 100.0% | 50.6% | 0/253 | 100.0% | 0/500 | 60.00 |

The 30-call robust policy produces 439 certified answers, with empirical
selective error 2/439 = 0.456%. This does not establish a real-world error
rate. At budget 12 no robust certificate is obtained: abstention is a real
cost. At budget 60 EPIG gets 100% forced accuracy in this run; witness planning
uses fewer calls on average, but does not dominate all risk-cost points.
No claim about the small empirical differences between plug-in and known-noise
policies is warranted from one seed. Robustness means the stated probability
bound under the model, not uniformly higher empirical accuracy.

All settings, including omitted rows and Brier scores, are in results.json.
A forced answer is recorded only for evaluation; the selective deployment
would return abstain if a witness fails.

## Limitations and next experiments

- Tree topology is known and designed to favor follow-the-pointer reasoning.
  The main advance needed is certificate discovery in learned, possibly wrong
  structures. No neural/LLM training has yet been performed.
- Evidence oracle is artificial and independently noisy; real evidence can
  be biased, correlated, adversarial or incomplete.
- Equal oracle-call caps do not imply equal computational cost; EPIG scans the
  tree, witness search follows one route. No measured latency or FLOP comparison.
- Independent policy noise streams use shared worlds, but the run does not
  report paired intervals or multiple seeds. Stronger adaptive baselines
  (full lookahead, decision-region determination, etc.) are still required.
- The noisy guarantee relies on correct generative structure, known uniform
  bit prior, independent bit flips and independent calibration. It cannot be
  transferred directly to hallucination rates of a language model.
