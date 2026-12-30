# A risk limit without new target labels

[Protocol fixed before evaluation](PROTOCOL.md) · [Proofs](THEORY.md) · [Results](results.json) · [Empirical check across repositories](../drift/README.md)

**Question.** If a new environment mixes two previously studied populations, how much coverage can an agent guarantee using unlabelled diagnostic observations? Coverage is the fraction of episodes answered. The error ceiling is 10% among those answered.

On the prespecified half-and-half target, the lower bound on coverage rises from **47.69% to 57.42%**. The diagnostic costs an average of 3.475 units per unlabelled episode, for 8,192 episodes. A single sensor costs one and raises the bound to 53.85%. The comparison buys additional information. It does not show equal-cost superiority. The gain of 9.73 percentage points compares two calculated lower bounds. It is not a lower confidence bound for their difference in true coverage.

## Design and results

Use the same 128 public circuits, observation costs and 12 frozen policies as the [previous study](../dag/VALIDATION.md). The two historical sources are the ordinary law and a change to priors and noise. Each provides 131,072 sensor tables for diagnostic training and 131,072 independent labelled calibration episodes. In each of five fresh targets only the public context and the chosen probe on potential sensor reports are needed at diagnosis. The simulator generates full potential reports so the probes can be compared on common episodes. Neither probe sees a target label or source identity. An adaptive probe may spend four units per diagnostic episode. Each deployment episode separately has a four-unit limit.

The diagnostic is trained by dynamic programming to separate the two empirical transcript laws. Source and target frequency intervals restrict the possible mixture weights. A linear program then maximizes the minimum certified coverage across those weights, subject to a simultaneous risk bound. The 95% guarantee assumes a mixture of the complete source laws, including labels, and independent representative samples. Exact checks integrate the simulator after selection.

| True fraction B | Estimated range for B from adaptive probe | No probe lower | First sensor lower | Adaptive lower | Exact adaptive coverage | Exact adaptive risk |
|---:|---:|---:|---:|---:|---:|---:|
| 0% | 0–10.93% | 47.69% | 68.05% | 71.41% | 71.82% | 9.00% |
| 25% | 13.94–39.15% | 47.69% | 63.52% | 64.85% | 65.32% | 8.80% |
| 50% | 41.11–66.38% | 47.69% | 53.85% | 57.42% | 58.12% | 8.62% |
| 75% | 63.34–88.52% | 47.69% | 47.80% | 51.08% | 51.82% | 8.76% |
| 100% | 86.80–100% | 47.69% | 47.69% | 47.69% | 48.24% | 9.53% |

Weight endpoints are rounded outwards. At 100% B no diagnostic improves the lower bound. At 50% B an allowance for arbitrary invisible label changes in 0.5% of episodes reduces the adaptive lower bound to 53.55%. At 2% this rule abstains entirely. In the deliberate violation where an independent invisible process flips 30% of target labels, the same unprotected decision has risk **33.45%** with exactly the same diagnostic distribution. The experiment therefore gives no licence to use this certificate for an arbitrary new repository.

## Known-law extension

In a separate calculation we give the learner the two true report laws and permit use of the entire transcript. The second [theorem](THEORY.md) derives the least worst-case mean squared error for unbiased estimation of the proportion, even if the choice of experiment can change between episodes. For the 128 circuits the computed value is about 4.92022 divided by the number of diagnostic episodes. That is a worst-case root mean squared error of about 2.45 percentage points with 8,192 diagnostics. This is an oracle calculation. It does not enter the calibrated table above. See [numerical checks](information.json).

## Reproduction

Use the [project dependencies](../README.md) and run from this folder.

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    python -B evaluate_transfer.py
    python -B information.py
    python -B -W error -m unittest -v

The two runners regenerate their own JSON files. Elapsed time can change. The full-precision policy weights, validation counts and diagnostic costs are in the result files.
