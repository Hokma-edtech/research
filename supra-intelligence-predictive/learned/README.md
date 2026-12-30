# When does a correct answer come with a correct route?

[Return to the project](../README.md) · [Code](study.py) · [Tests](test_study.py) · [Data](results.json)

[Sequential monitoring under hidden shifts](monitoring/README.md) compares verification policies at equal expected cost.

## Question

An agent must determine which record supports a binary answer. Many records have the same value. We measure two tasks separately. The first requires the correct record and its value. The second requires only the value. A model can succeed on the second while citing the wrong record.

This is a synthetic experiment. We learn how to infer a hidden address from noisy cues. The address format, the feature map and the independent-coordinate model are supplied. Learning the topology of an unknown graph remains open. This experiment uses a different observation protocol from the original tree study. Its accuracies cannot be compared directly with that study.

## Experiment

For each of d address positions draw four independent standard Gaussian features. Given the features, the bit is Bernoulli with log odds

$$3x_1-2x_2+2x_3x_4.$$

A logistic regression learns coefficients from 3,000 depth-three addresses with all 9,000 training bits labelled. At test time the agent sees only features and a fresh public table of independent fair binary values indexed by all possible addresses. One query reveals one chosen bit without error. Table values are free to read. Each episode has a new table. No answer label enters acquisition. A position's features already identify its role. The nonlinear interaction is supplied, so the model is correctly specified in the main test.

The learned route policy checks the B least certain bits. EPIG maximizes the fitted one-step mutual information between a bit and the target answer, with the posterior updated after every query. Random checks B distinct bits. Passive checks none. Oracle rank uses the true conditional probabilities to order checks and the fitted model to decode. All methods predict the most probable address and independently compute the most probable answer by summing over all compatible addresses. The latter computation is exponential in d. The study matches query caps for active methods, without matching CPU time.

## A frontier theorem for recovering the complete address

Condition on the public context X including the table. Suppose the bits are conditionally independent with known probabilities p_i. Let m_i=max(p_i,1-p_i) and write m_(1) <= ... <= m_(d). For integer B between zero and d put

$$S_B(X)=\prod_{j=B+1}^{d} m_{(j)}.$$

**Proposition.** Every adaptive policy checking at most B bits has conditional probability of correctly recovering the address at most S_B(X) at every terminal transcript of positive conditional probability. Checking the B least certain coordinates and filling the rest by their conditional modes attains that bound on every resulting transcript. The optimal selective coverage at mean accepted error at most delta is exactly

$$\sup_{0\le a(X)\le 1}\{\mathbb E a(X)\mid
\mathbb E[a(X)(1-S_B(X)-\delta)]\le0\}.$$

Here a is a measurable acceptance probability. An optimum accepts the largest scores first, with possible randomization at the boundary.

**Proof.** For a fixed transcript, each action-selection and stopping factor depends only on the observed history. The unqueried bits therefore retain their product law. The largest mass of a completion is the product of their m_i. This is bounded by the product of the d-B largest factors, even if checks repeat. The proposed policy attains equality. For any selective policy, put a(X) equal to its conditional probability of answering. Its joint error and acceptance probability is at least the expectation of a(X)(1-S_B(X)). Conversely, optimal checking followed by acceptance with probability a(X) attains that expectation. For fixed coverage c, take a threshold rule g of mass c on the largest S_B, splitting a tie if needed. For threshold t, (g-a)(S_B-t) is nonnegative pointwise. Integration and equal mass show g has no greater error. The minimal joint error as a function of c is continuous since adding mass h costs at most h. Thus a maximal feasible c exists. This proves the formula.

**Stability under estimation.** Suppose the fitted probabilities differ from the truth by at most epsilon in every coordinate for this context. For any given checked set, replacing the remaining Bernoulli parameters one at a time changes the probability of any fixed completion by at most (d-B) epsilon in total. Apply this once to the true optimal set and completion and once to the fitted optimizer. The fitted rule's conditional success is at least

$$S_B(X)-2(d-B)\varepsilon.$$

Here a completion specifies guesses only for unchecked bits. The argument applies to the route policy, whose checked set depends on X alone. No empirical uniform epsilon bound is assumed.

**Why the two tasks separate.** Consider two independent bits of probabilities 0.5 and 0.9. The table returns the second bit and the budget is one. Inspecting the first recovers the address with probability 0.9 and the answer with probability 0.9. Inspecting the second recovers the address with probability 0.5 and the answer with probability one. More generally, if the answer is the last bit of probability 0.5+u with all others fair and B=1, the optimal route policy has answer accuracy 0.5+u, arbitrarily close to chance as u decreases to zero. This shows why improving the address criterion alone cannot establish answer superiority.

## Results

There are 5,000 fresh test episodes per setting shared across policies. Each cell gives route accuracy / marginal answer accuracy in percent.

| d, B | Passive | Random | Learned route | EPIG | Oracle rank |
|---|---|---|---|---|---|
| 6, 2 | 43.26 / 73.24 | 57.06 / 78.78 | 80.52 / 90.00 | 66.78 / 92.80 | 80.50 / 89.94 |
| 9, 3 | 30.08 / 66.34 | 45.20 / 72.60 | 75.18 / 87.10 | 58.78 / 90.14 | 75.20 / 87.02 |
| 9, 5 | 29.58 / 67.02 | 57.10 / 79.68 | 92.46 / 96.26 | 67.58 / 97.42 | 92.56 / 96.28 |

At d=9, B=5, the learned route improves address recovery by 24.88 percentage points over EPIG. EPIG improves marginal answer accuracy by 1.16 points (paired Monte Carlo standard error 0.274 points). This uncertainty conditions on one fitted model. The observed near tie with oracle ranking is consistent with correct model specification.

## Selective guarantee and failure under shift

We use independent calibration data of 5,000 episodes per setting, including address labels. Route acceptance thresholds the fitted product of modal probabilities and outputs the proposed record and its value. Answer acceptance thresholds the fitted marginal confidence and outputs only the marginal majority value. The route error dominates the error of the value returned with that record.

For each fixed rule, conditional on m accepted calibration episodes, the number of errors is binomial with parameter the population selective risk, by independent sampling. Invert its lower tail at alpha/420 to obtain a one-sided Clopper-Pearson upper limit. Use upper limit one for no acceptances or all errors. The family comprises 14 thresholds, five policies, three settings and two targets. A union bound gives simultaneous confidence at least 95 percent for this fixed family, conditional on training. Choose the highest empirical coverage passing the 5 percent upper limit, otherwise abstain. This controls average risk among accepted examples under independent, identically distributed sampling, without assuming calibrated fitted probabilities. This is an application of existing risk control methods, see [Learn then Test](https://arxiv.org/abs/2110.01052). The experiment is exploratory. The answer analysis was added after inspecting route results. An independent replication with a frozen protocol is needed for confirmatory claims.

At depth nine with five checks, the learned route accepts 3,387 of 5,000 examples. Of these, 109 have incorrect addresses (3.22%) and 56 return an incorrect value (1.65%). The calibration upper limit for address error is 4.883%. No EPIG threshold passes the route criterion in this grid. For answers alone EPIG accepts all 5,000 with 129 errors (2.58%). The learned route policy using marginal answer acceptance accepts 4,940 with 162 errors (3.28%). A failed threshold search does not imply impossibility.

For a stress test we change only the coefficient of x1 from 3 to -1. All visible features and public tables retain their distribution. With unchanged calibration the learned route rule at (9,5) accepts 3,405 episodes and returns 1,384 wrong values (40.65%). This breaks the identical-distribution assumption. A detector observing only the initial feature distribution cannot distinguish the two regimes. Verified bits offer a possible signal for future monitoring.

## Reproduce

From this directory use Python 3.12 with numpy 2.3.5, scipy 1.17.0 and scikit-learn 1.8.0.

    python -m unittest -v
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python study.py

The output includes fitted coefficients, all counts, calibration bounds, Brier losses and paired accuracy differences. Seeds are fixed in the script. No external model, real retrieval corpus or natural-language evaluation was used. These results do not establish priority or a general reduction in hallucinations.

## Independent synthetic replication

After fixing both targets, the grid and all policies, we reran training, calibration, evaluation and the shift test with every seed increased by 10,000. Run the same command with [replicate.py](replicate.py) for [replication.json](replication.json). At (9,5) the learned route recovers 92.30% of addresses versus 67.90% for EPIG. The marginal answer results are 96.00% and 97.34%, respectively. The ordering persists in all three settings. The learned route rule accepts 2,597 records, with 65 wrong addresses and 27 wrong values. After the shift, 1,023 of 2,652 accepted values are wrong (38.57%). Coverage varies materially across calibration samples. The confidence statement above applies separately to each run. Both runs use the same synthetic model family.
