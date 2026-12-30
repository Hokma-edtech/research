# Which evidence should a predictor buy?

[Protocol](PROTOCOL.md) · [Proofs](THEORY.md) · [Main results](ordinary.json) · [Average-risk frontier](frontier.json) · [Independent risk validation](VALIDATION.md)

On 128 previously unseen Boolean circuits, an exact planner using **learned probabilities** answers 52.73% of cases at posterior confidence 90%, with 5.81% error among those answered. A learned ranking of the next tool answers 48.21%, with 5.09% selective error. **The primary comparison is negative.** The learned ranker loses 4.53 percentage points of coverage against the exact planner, with an approximate paired 95% interval of [−5.94, −3.11] points. It also takes more time to evaluate all actions on these small graphs.

The original [protocol commit](https://github.com/Hokma-edtech/research/commit/182c87faa3d0508cddab990f58475a41c893cd37) preceded the test run. The separate average-risk analysis below was added after inspecting the results. This is a controlled simulation. A language model did not answer these questions.

## Registered comparison

A circuit combines five binary premises and an unobserved switch that swaps the branches of a multiplexer. Two branches have a shared ancestor. The public information includes the circuit template, all operators and six input scores. The actual branch orientation and premise values are hidden. Each of six tools provides one noisy measurement of a bit at price one or two. The measurements share a random disturbance. No tool directly gives the answer. Every decision path costs at most four.

The [generator](circuits.py) enforces that each bit can affect the result, and that truth tables are disjoint across 128 training, 64 calibration, 128 ordinary test and 128 deeper test circuits. The last set adds another gate to each branch. The 8,192 supervised training traces contain latent bits and sensor readings. A shared logistic regression predicts premise probabilities. First and second moments of sensor agreement estimate the common and local flip rates. If the signed agreement on bit i is Z_i, then E[Z_i] = (1−2c)(1−2r) and E[Z_i Z_j] = (1−2r)² for distinct bits. The fitted rates were c = 0.05023 and r = 0.03088.

The [planner](planning.py) enumerates 128 joint sensor and target patterns, 153 affordable partial histories and 186 feasible history-action pairs. The ranker is a gradient-boosted tree regressor trained on 19,990 action values computed from training circuits under the fitted model. Its inputs are single-query split statistics, confidence, available choices and prices. It sees no future readings. The ranker imitates a planner within a known template. It does not infer the full circuit from examples. All non-oracle controls share the fitted posterior model, including the passive baseline. Only the ranker needs extra learned parameters.

| Policy | Forced accuracy | Coverage at 0.90 | Selective error | Mean calls | Mean price |
|---|---:|---:|---:|---:|---:|
| Passive | 68.46% | 5.47% | 5.68% | 0.00 | 0.00 |
| Random affordable tool | 73.79% | 24.54% | 3.49% | 2.80 | 3.95 |
| Target information per price | 81.59% | 43.70% | 2.93% | 2.92 | 3.80 |
| Edge cut per price | 76.28% | 33.79% | 3.53% | 3.00 | 3.02 |
| Bellman for forced accuracy | 82.39% | 40.27% | 3.45% | 2.98 | 3.68 |
| Bellman for 90% certificate | 78.96% | 52.73% | 5.81% | 2.52 | 2.96 |
| Learned action ranking | 77.80% | 48.21% | 5.09% | 2.36 | 2.93 |
| True law, forced Bellman | 82.39% | 40.09% | 3.38% | 2.96 | 3.69 |
| True law, certificate Bellman | 79.00% | 52.96% | 5.87% | 2.54 | 2.99 |

The forced score uses the most probable answer even where a policy would abstain. Coverage counts accepted predictions. Selective error divides pooled accepted error mass by pooled coverage. The certificate policies and the ranker stop at 90% model confidence or when no tool fits the budget. Other active policies continue while possible. All six reporting thresholds are applied to these same terminal predictions. Equal maximum budgets do not imply equal average costs.

For a binary answer with conditional probability p and outcomes j of a tool with probabilities w_j and updated answer probabilities p_j, the two greedy criteria before dividing by price are

- H(p) − ∑ w_j H(p_j), using binary entropy and the single-target version of [expected predictive information gain](https://proceedings.mlr.press/v206/bickfordsmith23a.html).
- p(1−p) − ∑ w_j³ p_j(1−p_j), using the cross-class mass in [EC²](https://arxiv.org/abs/1010.3091). Two factors of w_j come from the surviving pairs, the third from observing j. The complete sensor vector makes measurements deterministic within a world. Different labels may still share all measurements, so no complete-identification guarantee is invoked.

The ranker gains 4.51 points of coverage over information gain, interval [3.39, 5.62], but has higher selective error. Relative to exact certificate planning its mean price difference is −0.030, interval [−0.190, 0.130]. These are paired Student intervals on eight seed batches of 16 circuits each, conditional on the same training fit. Excluding duplicate truth tables couples the batches. The intervals are approximate. Each circuit score integrates over every possible sensor table, the target and randomized choices. There is no episode-level sampling error to treat as additional replication.

## Calibration and failure under changes

For the ranker, [calibration](calibration.json) selected a 0.70 terminal cutoff. On ordinary tests this raises coverage to 59.57% at 8.24% risk, while information gain with its own calibrated cutoff reaches 71.87% at 9.69% risk. Thus the apparent ordering changes with the decision rule. The calibrated ranker reaches 13.45% risk under changed priors and noise. Empirical cutoff choice does not certify future risk.

| Test set | Ranker coverage at 0.90 | Ranker risk | Fitted certificate coverage | Fitted certificate risk |
|---|---:|---:|---:|---:|
| [Deeper circuits](deeper.json) | 51.14% | 5.81% | 55.22% | 6.16% |
| [Changed priors and sensor noise](shift.json) | 47.03% | 10.22% | 51.36% | 10.84% |
| [Hidden 30% output flip](omitted.json) | 48.21% | 32.04% | 52.73% | 32.32% |
| [Unobservable fair output flip](impossible.json) | 48.21% | 50.00% | 52.73% | 50.00% |

A hidden independent output flip with probability u preserves the entire observable measurement distribution. A policy unaware of the change has the same coverage but its selective risk r becomes u + (1−2u)r. At u = 0.30 no positive coverage can satisfy a 10% risk target. At u = 0.50 all methods have 50% forced accuracy. The true-law certificate planner abstains on both of these tests. Exact planning with wrong assumptions can still be confidently wrong.

## Exploratory calculation of the average-risk frontier

The previous 90% certificate constraint applies to each accepted history separately. The [additional calculation](frontier.py) optimizes coverage with one **pooled** 10% selective-risk limit for the uniform distribution on the 128 ordinary test circuits. It uses the public test scores and graph templates as a batch. Only the oracle version uses the true generating law to plan. This is a finite, transductive comparison, separate from the registered endpoint.

For each multiplier the dynamic program maximizes the expected payoff for answering or abstaining from [Section 3](THEORY.md). With only a hard price cap, the policy may keep querying on ties since later information can be ignored. The program brackets a multiplier by doubling, performs 36 bisection steps, then mixes the two policies to satisfy the risk constraint in the assumed model. The mixture gives a lower bound and the dual objective an upper bound under that same model. The largest numerical gap across all runs is below 2 × 10⁻¹⁴, subject to floating-point error. Neither bound transfers automatically to a different true law.

| Hard cap | True-law optimal coverage | Fitted policy coverage | Fitted policy risk |
|---:|---:|---:|---:|
| 0 | 14.82% | 14.74% | 9.98% |
| 1 | 43.83% | 43.72% | 9.96% |
| 2 | 56.12% | 55.95% | 9.93% |
| 3 | 64.72% | 64.46% | 9.92% |
| 4 | 75.50% | 75.13% | 9.90% |

At cap four, the fitted policy spends 3.78 on average. Under changed priors and noise it answers 75.50% at **15.74% risk**, violating the target. Under the correct shifted law only 66.13% coverage is optimal at 10% risk. With the unobserved 30% flip the fitted policy's risk rises to 33.96% while the true-law feasible coverage is zero. [All bounds, mixture weights and stress results](frontier.json).

## Validation on additional labelled episodes

Across [196,608 new episodes](VALIDATION.md), separate labelled validation in each environment selected policies with exact coverage of 73.32% in the ordinary law and 43.25% under changed priors and noise. Both one-sided risk limits were below 10% with simultaneous 95% confidence over the prespecified menu. No policy qualified under the hidden 30% flip. These guarantees are conditional on the 128 fixed circuits and the validation laws.

## Reproduction

Use Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and scikit-learn 1.8.0. Run from this directory.

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    python -B -W error -m unittest -v
    python -B -W error study_dag.py
    python -B -W error frontier.py

[Run metadata](run.json) lists model parameters, zero-based policy order, cutoffs and timing. Each scenario JSON includes mean Brier score, natural log loss, price, calls, coverage curves, calibrated results, planning times and intervals in the order [estimate, lower, upper]. The matching CSV files contain circuit-level values at the fixed threshold, rounded to seven decimal places. The single-thread main study took 2.17 seconds of process time including 0.34 seconds for training and data preparation, excluding imports. On the ordinary batch the ranker took 0.228 seconds to score all feasible actions versus 0.0018 seconds for exact certificate planning. The separate frontier computation took 5.89 seconds wall time. Timings depend on the machine and are not per-request latency.

This study uses small public circuit templates with one hidden routing choice. It leaves open arbitrary missing edges, larger graph search without full posterior tables, multiple independently trained models, and transfer to real evidence collection. The analytical validation bounds are not empirical guarantees for this split.
