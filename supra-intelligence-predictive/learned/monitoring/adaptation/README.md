# Learning after a monitoring alarm

[Monitoring study](../README.md) · [Experiment](experiment.py) · [Tests](test_experiment.py) · [Full results](results.json)

**Follow-up.** [Comparative activation and tracking regret](../../../relative-gate/README.md) gives a counterexample for the absolute-only gate below, then proves a sublinear positive-regret guarantee for a modified trigger.

## Decision and feedback

Keep the previous acceptance rule fixed. Each stream has 200 accepted predictions. Before each prediction a policy can inspect five of nine bits. With independent probability p=1/4, all four remaining bits are revealed **after** the prediction. Each policy therefore pays six bit checks on average. The simulations share the audit draws. No unaudited target is used to update a model. A complete audit permits replay of every expert's five queries on the same example. For a randomized policy, the code integrates over the expert draw exactly, so expected counts can be fractional. It does not require querying the union of experts' chosen bits at deployment.

The joint loss is the average of an incorrect address indicator and an incorrect table-value indicator. A route error costs at least 1/2 even when the answer happens to be correct. This equal weighting is a design choice. Values are computed on fresh fair binary tables. All cases use the original model's accepted population, so the study measures adaptation conditional on that selection.

The 17 experts are the 16 possible fixed patterns of flips on the four remaining bits ordered by confidence, and a discounted ridge regression. The latter learns signed bits using the five features from the parent study, with unit ridge penalty, zero initial coefficients and discount .85 per audited example. It checks the five smallest absolute fitted margins. The mask family includes the exact corrections for the synthetic single and dense inversions by design.

Frozen always uses the unmodified base predictor. Ridge always uses the online regression. Fixed share continuously weights experts by audited losses, with learning rate 1.5 and redistribution rate .01. Initial mass is .9 on frozen and .1 divided among the others. Redistribution is uniform. Alarm share increases redistribution to .5 once after the first alarm. Gated runs fixed share in the background and releases frozen predictions through the first alarm, then uses the mixture. Balanced uses the same gate with both initial and redistribution probabilities .45 on frozen, .45 on ridge and .10 divided among the 15 other masks. Monitoring always observes the counterfactual frozen route on full audits. Alarm time is the first crossing in the parent randomized-full test. There is no reset on a second change.

## A regret bound with delayed activation

The argument combines [tracking the best expert](https://www.sciencedirect.com/science/article/pii/B9781558603776500438) with randomized audits and the previous sequential test. It is a derivation for this protocol. No priority claim is made.

Let A_t be the independent Bernoulli(p) audit coin, and let the loss vector l_t in [0,1]^K be determined before that coin. Experts may learn from past audits. Let w_t be the background mixture, initially pi, updated by multiplying each weight by exp(-eta A_t l_t(i)), normalizing and redistributing a fraction gamma to a fixed prior v. Let tau be the first alarm, infinity if absent. The gated policy uses frozen through tau. Write G for its cumulative expected loss over expert draws and L_j for cumulative loss along an expert-index path j. The comparator uses the same realized expert states, with no counterfactual retraining.

For paths with at most S switches set

    M = sum_{s=0}^S K (K-1)^s binom(T-1,s)
    D = log(1/min pi) + S log(1/(gamma min v))
        + (T-1) log(1/(1-gamma)).

For positive priors, 0 < gamma < 1 and eta > 0, we obtain

    E[G - min_j L_j] <= D/(p eta) + eta T/8
                         + sqrt(T log(M)/2)/p + E[F].

Here F counts wrong frozen addresses through min(tau,T). The bound applies to gated and balanced with their respective fixed priors. The separately tested alarm-share variant has a time-dependent transition and is outside this statement.

**Proof.** The path prior starts at pi and has transition (1-gamma)I + gamma 1 v^T. Its negative log mass on any eligible path is at most D. Summing exponential path weights over final indices gives precisely the background update by induction. A single path lower bounds the partition sum. Hoeffding's lemma bounds each log normalizer above by minus eta times the mixture's audited loss plus eta squared times A_t/8. Consequently, simultaneously for all paths,

    sum A_t (<w_t,l_t> - l_t(j_t)) <= D/eta + (eta/8) sum A_t.

The expected audited mixture loss equals p times its expected total loss by independence at the current round. For each fixed path, sum (A_t-p) l_t(j_t) has log moment generating function at most T lambda^2/8 by conditional Hoeffding. Bounding the exponential of the maximum by the sum and optimizing over positive lambda bounds its expected maximum by sqrt(T log(M)/2). This step allows hindsight selection even though ridge depends on earlier audits. Dividing by p proves the tracking part. Before activation the excess loss over the background is at most the frozen route error, since correct addresses imply correct answers. Summation proves the gate term.

**Bounding the gate cost.** Let H_t be A_t times the frozen address error. For a mixture of J likelihood ratios including one starting at time zero, take that component's alternative a above the null hit rate u=p times the route-risk tolerance. Put

    b = log((1-u)/(1-a)), c = log(a/u)+b.

Before an alarm, this component has log wealth c sum H_t - b t below log(J/alpha). At the crossing add at most one hit. Since inclusion of the current round through the stopping time is determined before its coin, E[sum H_t through stopping] = p E[F]. Therefore

    E[F] <= min(T, (1 + (log(J/alpha) + b T)/c)/p).

The simulation uses J=100, alpha=.05 and u=.0125. This bound needs no post-change stationarity. It can be loose and the gate term can grow linearly. No sublinear gated regret at fixed tolerance follows. For the ungated fixed-share policy the F term is absent. With fixed K and p, gamma=1/T, fixed positive priors and eta=sqrt(8D/(pT)), the ungated bound is sublinear for (S+1)log T=o(T). These asymptotic hyperparameters differ from the experiment.

## Results

Three runs use independent training and simulation seeds, each with 250 paired streams per case. Stable has no change. Single and dense invert one or four hidden bits after round 50. Global changes the first feature coefficient from 3 to -1 after round 50. Return uses that change only on rounds 51 through 125. Balanced was designed after seeing the first two runs. The third run used fresh seeds with the design fixed.

Mean cumulative joint loss on the third run, lower is better. The last column is the best path in hindsight with at most one switch, computed by minimizing prefix and suffix losses over experts for each split. Return has two actual regime changes.

| Case | Frozen | Ridge | Fixed share | Alarm share | Gated | Balanced | Hindsight |
|---|---:|---:|---:|---:|---:|---:|---:|
| Stable | 6.44 | 12.38 | 14.73 | 14.73 | 6.46 | 6.45 | 5.94 |
| Single | 114.42 | 111.67 | 29.69 | 30.39 | 27.96 | 33.40 | 6.44 |
| Dense | 113.84 | 88.87 | 29.78 | 30.46 | 28.00 | 33.64 | 6.40 |
| Global | 90.97 | 38.11 | 52.20 | 52.34 | 49.90 | 41.50 | 32.96 |
| Return | 48.54 | 37.82 | 49.81 | 50.28 | 47.51 | 37.03 | 28.12 |

On global shift the balanced policy's answer errors averaged 27.38 versus 60.78 frozen, counting all 200 rounds. Ridge alone achieved lower joint loss in that setting. Gated performed better than balanced on the inversion cases. The stable case shows the cost of continuous redistribution. Scores compare equal expected bit budgets, excluding computation. The bound is a worst-case guarantee and can exceed T here. These are synthetic results with immediate trustworthy audits and a hand-specified expert family. They do not establish a guarantee on individual answers, real citations or LLMs.

## Reproduce

Use the [parent dependencies](../../README.md) and run from this directory

    OPENBLAS_NUM_THREADS=1 python experiment.py
    OPENBLAS_NUM_THREADS=1 python -W error -m unittest -v

The tests check invariance to unqueried bits, audit masking, the hindsight comparator against exhaustive enumeration and equality before changes. The JSON reports answer and route errors, joint loss, regret, paired Monte Carlo standard errors for loss differences from frozen, phase averages and audit counts.
