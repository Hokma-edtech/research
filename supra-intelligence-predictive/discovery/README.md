# Learning new correction rules from sparse audits

[Mathematical note](THEORY.md) · [Rule learner](discover.py) · [Primary experiment](evaluate.py) · [Fresh comparison](combined.py) · [Original project](../README.md)

## What gets learned

The previous model could switch among 16 fixed address corrections and a ridge regression. Here the learner creates a conditional rule from mistakes observed on completed audits. Six fresh measurements accompany each accepted case. A rule chooses a product of some of these measurements, learns a numerical split and selects one of 16 corrections on each side. These corrections toggle subsets of the four unchecked bits in order of increasing confidence. Their binary encoding is little-endian. The search space is designed by hand. Rules and thresholds are inferred from data. The model does not invent its own feature language.

**An observed example.** In stream 100100, the simulator changed at round 601. The hidden rule used the sign of the product of inputs 1, 2, 4 and 6. With one-based input numbering, one newly available rule at round 1016, fitted on 128 completed audits, was

$$
\widehat h(z)=
\begin{cases}
5 & z_1 z_2 z_4 z_6 \le -0.00005617191548464575,\\
13 & \text{otherwise}.
\end{cases}
$$

The true cut was zero, with masks 5 and 13. This example shows one candidate entering the pool. It does not imply immediate selection or exact identification of the threshold. The [full trace](example.json) uses zero-based feature indices and retains less accurate proposals, including a 256-audit candidate at the same round that predicted mask 0 on one side.

## Main result

For an oracle that knows the correct segment rule from the start of each segment, the [proof](THEORY.md) bounds **expected cumulative positive regret** by

$$O\left(\frac{J\log^2(eT)}{p}\right).$$

Here T is the number of accepted predictions, J counts stationary segments and p is the independent probability of a full audit. This includes the delay before useful rules exist, their future errors, expert weighting and time waiting for the comparative alarm. The same order holds against an eligible hindsight path with the switch budget specified in the proof. It implies sublinear regret when $J\log^2(eT)=o(pT)$ with the other parameters fixed.

This fast result requires a representable rule in each segment, independent data within segments, a sufficient probability that the oracle address is correct given context, common checked positions, and immediate reliable replay on audited cases. It applies to the design of the shared-query variants, including the combined policy, under these assumptions. The separate ridge expert may check other positions. Only the general tracking result is claimed for that pool. The finite-time inequality can be vacuous at the tested horizon. No claim of optimality or priority is made.

## Fresh evaluation

The table reports **answer error percentages** over 24 new streams of 2,400 accepted predictions in each of eight settings, training seed 30017. Comparisons use the same examples, lookup tables and audits within each stream. The combined rule was designed after the preceding study. It was fixed before running this batch. The 17-expert control was replayed on the same draws afterward, and its frozen and oracle errors were checked against the original stream records.

| Setting | Original 17 | Latest 32 audits | Growing pool | Combined | Oracle |
|---|---:|---:|---:|---:|---:|
| Stable | 1.90% | 3.36% | 1.90% | 1.90% | 1.90% |
| One threshold | 21.64% | 5.92% | 6.76% | 6.17% | 1.94% |
| Pair product | 15.31% | 5.98% | 6.26% | 5.68% | 1.87% |
| Returning regimes | 18.67% | 10.79% | 9.21% | 8.43% | 1.95% |
| Uninformative context | 15.31% | 16.91% | 15.68% | 15.53% | 1.87% |
| Three inputs | 22.30% | 6.01% | 6.79% | 6.24% | 1.83% |
| Four to six inputs | 22.56% | 6.07% | 6.96% | 6.36% | 1.96% |
| Oblique boundary | 22.34% | 14.39% | 14.63% | 14.08% | 1.84% |

Under returning regimes the combined policy improved on the latest rule by 2.36 percentage points of answer error, with paired Monte Carlo standard error 0.22 points. On four to six inputs the latest rule was better by 0.29 points, standard error 0.11 points. When visible inputs were independent of the true context the combined policy performed slightly worse than the original pool. The oracle uses information inaccessible to the learner. It is an upper reference for correction knowledge, not a perfect predictor.

[Combined metrics and paired errors](combined.json) · [Original pool on fresh streams](fresh_control.json) · [Per-stream answer rates](fresh.jsonl). Each line of the latter is an array containing the seed, number of audits and eight vectors in table order. Vector order is frozen alone, latest, growing, combined, oracle. The first value differs from the original 17-expert aggregate.

## Protocol

1. The [earlier logistic model](../learned/README.md) first selects cases whose fitted joint modal probability for the four unchecked bits is at least .90. All policies are evaluated on that same accepted population. They observe six independent uniform coordinates on [-1,1]. The contexts are independent of the base address features.
2. The simulator modifies only the four normally unchecked bits by a context-dependent mask. All policies pay for five bit checks before prediction. A fair independent random table assigns each address a binary answer. Every policy predicting the same address uses the same table entry. After prediction, an independent audit with probability .25 reveals the other four bits. Mean cost is six checks. The simulator integrates over randomized expert draws rather than sampling each draw.
3. An audit reveals the bitwise difference between base and true unchecked bits. The generator fits a single-threshold classifier by minimizing the number of residual-mask errors on completed blocks of 32, 64, 128 and further doubled sizes. Blocks are aligned on the audit clock separately at each size. Every completed block produces one new slot available from the following prediction, even when the fitted rule is a duplicate. Old slots remain available. No future labels score a slot at its birth.
4. The tracker redistributes a fraction of the weights each round, with half of the redistributed mass going uniformly to new-pool slots once any have appeared. The remaining mass follows the original prior. The dual gate keeps the frozen prediction through its first alarm and then uses the tracker. It combines absolute address risk and relative joint loss at .025 per test as described in the [previous study](../relative-gate/README.md). Its joint null differs from the absolute risk null alone.
5. Joint loss is the average of incorrect-address and incorrect-value indicators. The gate and expert weights use joint loss. The summary table reports the directly interpretable value errors. JSON files retain both components and joint loss. Computation and latency are not matched.

**Variants.** The original 17 include the ridge expert. The growing pool in the fresh table uses 16 fixed corrections and generated rules. The combined version adds a seventeenth slot that always executes the rule from the most recent completed block of 32 audits. This replaces the ridge model. Before a first completed block that slot executes the base policy. Both shared-query variants use learning rate 1.5. The original 17 use the general tracking schedule from the initial experiment, with learning rate about 2.058. These two configurations differ in more than the number of slots. The comparison of growing against combined also changes the initial and redistribution priors. The prior assigns .1 across the 15 nonzero masks and .9 to the zero mask, or splits .9 equally between the zero mask and the additional initial expert if present. The share is 29/2400. The standalone latest rule uses no gate or expert mixing.

**Scenarios.** Stable uses no modification. The usual change occurs after 600 cases. Threshold uses a random input and cut. Pair product uses a random pair and cut. Returning regimes follow zero, pair, threshold, the same pair in successive quarters. The uninformative control keeps the pair-product outcomes but provides independent replacement context. The other product cases use the sign of a product of three or four to six coordinates. The oblique rule uses a random linear combination. Product signs are exactly expressible up to probability-zero ties. The oblique law is generally outside the search class. The uninformative control violates observability. Outputs of nonconstant hidden rules are two distinct random nonzero masks.

## Development history and controls

The first two batches exposed a failure of rules built only from singles and pairs on three-input interactions. We expanded the dictionary to all 63 nonempty products of distinct coordinates. The first two batches were rerun with unchanged earlier scores. A third batch with new seeds evaluated the expanded dictionary. A separate short-window control on this third batch motivated the combination. The fresh table above uses a fourth training seed and independent test streams.

In the third batch on four-to-six-input interactions, the matched shared-query pairs model had 22.20% answer error, versus 6.98% with the full dictionary. An unrestricted-feature depth-three CART control obtained 9.48% and a rolling one-split rule 9.31%, both trained on up to 128 audits every 32 completed audits. A shorter window of 32 improved that result to 6.17%. These tests support the value of the feature family and show that the choice of window matters. They do not prove that the growing ensemble always wins.

[First](first.json) · [Second](replication.json) · [Third](holdout.json) · [Pooled development data](pooled.json) · [Paired third-batch joint losses](paired.jsonl) · [Short-window control](short.json)

The development code names the raw and pair dictionary variants with ridge growing_raw and growing. The shared-query variants are shared_pairs and synth. The field last_quarter is mean joint loss during the final 600 rounds. The first three batches used 72 streams per setting, with 43,237 full audits across the 72 audit schedules. The fresh evaluation used another 14,406 audits on 24 schedules. Schedules and base examples are reused across scenarios, so scenario counts must not be treated as independent replicates.

**Margin checks.** Independent samples of 10,000 accepted cases per trained model check the error rate before the context modification. [Three-model validation](noise.json) uses a 1% error allowance split three ways. The [fourth check](fresh_control.json) uses .01/3 separately. Its upper limit is 4.51%. Together the four one-sided intervals have simultaneous confidence at least 1 minus 4 times .01/3 by a union bound. The theorem uses the looser conditional error bound .10. Context independence is what allows this unconditional check to inform that assumption in the simulated law.

## Reproduction

Use Python 3.12, NumPy 2.3.5, SciPy 1.17.0 and scikit-learn 1.8.0. Keep the parent project available. From this directory run the commands in order.

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    python evaluate.py
    python certify.py
    python short_window.py
    python pack.py
    python combined.py
    python fresh_control.py
    python -W error -m unittest -v

The main run generates three detailed local JSONL logs and a summary. The repository stores compact review exports produced by [pack.py](pack.py), including the per-stream values and one detailed example. [Rule tests](test_discovery.py) and [timing tests](test_latest.py) check exhaustive fitting with ties, admission and audit timing, consistency of duplicate predictions, future-data invariance, scale coverage and numerical margin conditions.

## Scientific context

[Kolter and Maloof (2007)](https://www.jmlr.org/papers/v8/kolter07a.html) create and remove experts under concept drift. [Gofer et al. (2013)](https://proceedings.mlr.press/v30/Gofer13.html) study regret with branching experts. [Mourtada and Maillard (2017)](https://proceedings.mlr.press/v76/mourtada17a.html) study efficient tracking of growing pools. The specific result to compare with further prior work is the combined cost of learning a previously unavailable correction, delaying its eligibility and gating its release under sparse audits. The benchmark is synthetic. It has not been run on real retrieval tasks or language models.
