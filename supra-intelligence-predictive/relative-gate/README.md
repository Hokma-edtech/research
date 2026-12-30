# When should a predictor give way to a better one?

[Tracking proof](THEORY.md) · [Minimax proof](MINIMAX.md) · [Online rule](gate.py) · [Simulation](study_gate.py) · [Results](horizons.json)

A predictor can meet a 5% error requirement while a competing predictor consistently does better. The [previous study](../learned/monitoring/adaptation/README.md) waits for a violation of an absolute error threshold. We show why that delay can produce linear regret, add a test comparing both losses on the same audits, and derive the cost of waiting for evidence.

## Main results

1. In an explicit 17-expert example, a level-.05 absolute gate incurs expected regret at least $0.0285T$ against a perfect expert. The frozen predictor has 4% address error, below the threshold.
2. With a comparative trigger, the expected positive part of tracking regret divided by the horizon tends to zero if path complexity and the log confidence penalty together are little-o of the expected number of audits. The result allows an earlier absolute alarm. Both tests have distinct null hypotheses.
3. In the constrained two-predictor problem where only audit results carry information, we derive matching first-order minimax bounds. With false activation level $\alpha\to0$, $x=\log(1/\alpha)$ and $x=o(pT)$, the worst-case expected cost of waiting under an optimal rule is asymptotic to $\sqrt{2Tx/p}$. The [full curve](MINIMAX.md) covers sparse audits and stricter confidence levels.

These are results for the stated release and feedback protocol. No unconditional safety, general intelligence or literature priority claim is implied.

## Experiment

We reuse the earlier learned logistic model, 16 mask experts and one discounted ridge expert. Each prediction uses five bit queries and is followed by a full replay audit with independent probability .25. Auditing adds four checks when it occurs. All policies in a given row share the examples and audit coins. Each policy pays six queries on average. The simulation uses only the entries needed from an independent fair table. The 16 mask predictions are distinct and coincident ridge predictions share the corresponding entry. A wrong address disagrees with the true value with probability one half. A correct address always returns the true value.

The joint loss averages the address and value error indicators. The metric is the signed difference between cumulative mixture loss and the best expert path with at most one switch in hindsight, divided by T. All reported cases use the parent model's fixed .90 acceptance rule. Horizons count accepted predictions. This is an empirical mean of signed regret. The theorem bounds the stronger expected positive part.

* **Frozen** always emits the original model's prediction.
* **Background** uses the fixed-share tracker immediately. Its initial and redistribution prior gives .45 each to the frozen and ridge experts and divides .10 among the other 15. We use the horizon schedule of Theorem 1 with S=1, including for the absolute gate. This isolates the gate effect from learning-rate changes relative to the previous experiment.
* **Absolute** uses the earlier monitor with a 5% route threshold and level .05. Twenty candidate starts are spaced over the horizon, exactly matching the previous grid at T=200.
* **Relative** uses the paired loss-gap mixture with level .05.
* **Dual** activates at the earlier of the two crossings with level .025 each. Its .05 false-activation guarantee requires both nulls. It does not enforce the constraint of staying frozen whenever route risk alone is below 5%.

Every gate releases the frozen prediction through the crossing and switches permanently on the following round. The tracker uses earlier audits while it runs in the background. In each of 20 settings we generate 64 independent streams with one common training seed 17. This gives 5,440,000 accepted examples and 1,359,146 realized audits. Horizons use separate draws and separately tuned trackers. Standard errors in the JSON are across streams conditional on the trained model.

### Address error below the threshold

This is the explicit 4% construction in Section 2 of the proof. The challenger is perfect. Entries below are mean joint regret per accepted case in units of loss. Trigger counts are out of 64.

| Horizon | Background | Absolute | Relative | Dual | Absolute alarms | Dual alarms |
|---:|---:|---:|---:|---:|---:|---:|
| 200 | 0.01708 | 0.02824 | 0.02883 | 0.02851 | 2 | 1 |
| 800 | 0.00983 | 0.02939 | 0.02882 | 0.02934 | 2 | 8 |
| 3200 | 0.00548 | 0.02998 | 0.01377 | 0.01495 | 0 | 64 |
| 12800 | 0.00267 | 0.03000 | 0.00474 | 0.00504 | 1 | 64 |

At 12,800 cases the dual rule reduces average regret by about 83% relative to the absolute rule. Using the background tracker immediately does better still in this setting. At 200 cases the dual rule is marginally worse than the absolute rule. A gate has a real waiting cost.

### Other environments at 12,800 predictions

| Environment | Frozen | Background | Absolute | Relative | Dual |
|---|---:|---:|---:|---:|---:|
| stable | 0.00006 | 0.00235 | 0.00006 | 0.00006 | 0.00006 |
| global | 0.32457 | 0.00459 | 0.00360 | 0.00736 | 0.00362 |
| single | 0.54041 | 0.01696 | 0.01591 | 0.01939 | 0.01591 |
| return | 0.16072 | 0.00458 | 0.00365 | 0.00727 | 0.00366 |

Stable keeps the original Gaussian law. Global changes the first logit coefficient from 3 to -1 after one quarter of the horizon. Single flips the most confident unchecked bit at the same time. Return restores the original coefficient after five eighths of the horizon. Absolute monitoring is effective on the large shifts. The dual rule preserves much of that behavior while allowing detection of improvements below the risk threshold. These simulations do not establish universal dominance or verify the sharp asymptotic constant at fixed confidence. The query budget excludes computation. Reliable, immediately replayable audit labels and the fixed set of candidate experts are substantial assumptions.

## Reproduction

Use the parent project's Python 3.12 environment with NumPy 2.3.5, SciPy 1.17.0 and scikit-learn 1.8.0. Run in this directory with the parent files present.

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python study_gate.py
    OPENBLAS_NUM_THREADS=1 python -W error -m unittest -v

[Gate checks](test_gate.py) and [likelihood checks](test_minimax.py) include enumeration of all 19,683 audit-sign strings at horizon nine, testing the earlier alarm implementation at horizon 200, checking the perfect ridge construction and auditing the fixed-share inequality. They supplement the mathematical proof.

## Context

[Choe and Ramdas](https://arxiv.org/abs/2110.00115) study sequential forecaster comparisons. [Wu et al.](https://proceedings.mlr.press/v139/wu21d.html) study online champion and challenger selection. [Audibert and Bubeck](https://www.jmlr.org/papers/v11/audibert10a.html) treat partial monitoring and several notions of regret. [Podkopaev and Ramdas](https://arxiv.org/abs/2110.06177) and [Zhang et al.](https://proceedings.mlr.press/v306/zhang26g.html) study risk monitoring, including settings with scarce labels. The specific question to compare with further prior work is the sharp waiting cost for a mandatory frozen start under audit-only feedback and its extension to tracking.
