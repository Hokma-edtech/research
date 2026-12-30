# When can verification detect a failing predictor?

[Parent study](../README.md) · [Simulation](monitor.py) · [Tests](test_monitor.py) · [Both runs](results.json)

[Adaptation after an alarm](adaptation/README.md) studies cumulative loss and regret with randomized audits.

A route is an address of nine bits. The fitted model checks the five least certain bits before predicting, then accepts if the product of the four remaining modal probabilities is at least 0.90. We fix this threshold in both runs. Time counts accepted episodes. An audit reveals extra ground truth **after** the prediction. An alarm can stop subsequent releases. It cannot retract the current one.

## What a monitor can identify

If two environments have identical laws for the observed history up to time t, every alarm based on that history has the same probability of firing by t. This follows by applying the same measurable stopping event to both laws, including the monitor's independent randomness. In the simulation, changing only unchecked bits leaves all ordinary observations unchanged. No detector using only those observations can distinguish this change.

Let K be the number of wrong guesses among m unchecked bits, R the probability K is positive, and H the event an audit finds an error. All probabilities below can be conditional on past episodes. Audits use fresh randomization independent of the current errors.

**Proposition 1.** A uniformly random single check has hit probability h=E[K]/m. Thus

$$h \le R \le \min(1,mh).$$

Both limits are sharp. The lower limit uses a mixture of zero and m errors. The upper limit uses zero and one if mh is at most one, or a mixture of adjacent positive integers averaging mh otherwise. Uniformly randomize error locations given K. Even observing the checked index cannot distinguish these constructions from single-check outcomes alone under this symmetry. For m=4 a 4% hit rate is consistent with either 4% or 16% route error. A test of h above 5% can therefore miss substantial harm.

**Proposition 2.** Suppose an audit draws a subset of positions independently of the unknown error pattern, with expected size at most one. Require its binary hit probability to be the same c for every nonempty error pattern so hits alone identify R via h=cR. The maximal c is 1/m. For m greater than one the unique maximizing distribution checks all m positions with probability 1/m and none otherwise.

*Proof.* For singleton errors, each position has inclusion probability c. The expected size is mc, giving the bound. For the all-error pattern the audit is nonempty with probability c. Since inclusion of each position implies a nonempty audit and has the same probability, all inclusions coincide almost surely. The stated distribution attains the bound. This concerns a binary hit statistic under a pattern-invariance requirement. Other designs can retain richer observations.

**Proposition 3.** Mix a uniform single check with probability rho and a full audit sampled at rate 1/m with probability 1-rho. The expected additional cost is one. Conditional on K=k positive the hit probability is

$$[1-\rho+\rho k]/m.$$

Consequently R/m is at most h and h is at most [rho+(1-rho)/m]R. The extremes occur at single and all-position errors. The pooled mixed detector below uses the upper bound. Keeping the audit arm would enable further tests.

## Sequential decision rule

The null assumes route error conditional on previous accepted episodes is at most 5% each round. The respective upper bounds p on hit probability are .05 for a single check, .0125 for randomized full audits, .03125 for the half mixture and .05 for exhaustive auditing. These bounds require reliable audit labels. The proxy separately tracks mistakes on the fifth checked bit **before** correction. Its null is a bound on that bit's error rate, learned with an independent 20,000-episode one-sided 99.9% binomial limit in the stable iid regime. It does not test route risk directly.

For each start s in 0,10,...,190 and alternative a in {.08,.15,.25,.45,.75} above p, begin at wealth 1 and after s multiply by a/p on a hit and (1-a)/(1-p) otherwise. If conditional hit probability is u at most p, the conditional mean factor is

$$1+(u-p)(a-p)/(p(1-p)) \le 1.$$

The uniform mean of these nonnegative supermartingales starts at one. Stop when it reaches 20. Stopping the mean at first crossing or time t gives expected wealth at most one, hence crossing probability at most 1/20 for each monitor. The proxy adds up to .001 calibration failure probability under its own null. No simultaneous 5% guarantee for selecting among monitors is claimed. The implementation caps individual log wealth at 500 only for numerical evaluation, far above the amount needed for a single component to trigger the mixture. This preserves the crossing event. See [Podkopaev and Ramdas on sequential risk monitoring](https://arxiv.org/abs/2110.06177) for context. We make no priority claim.

## Simulation and findings

Each run uses 500 streams of 200 accepted predictions, with an unannounced change after episode 50. The detector has a grid of possible starts, including the true change. The global shift changes the first feature coefficient from 3 to -1. The single hidden change inverts the most confident unchecked bit. The dense change inverts all four unchecked bits. These are severe synthetic stress tests. Cases share underlying draws. Given a wrong address, the returned value differs with probability one half because table entries are independent fair bits. A fresh coin simulates this exactly for the route-based answer. Monitors never observe this coin.

| Monitor | Mean extra checks per acceptance | Stable alarms / 500 | Global delay | Single hidden delay | Dense hidden delay |
|---|---:|---:|---:|---:|---:|
| Checked-bit proxy | 0 | 8 | 11 | indistinguishable | indistinguishable |
| Uniform single | 1 | 0 | 17 | 24 | 3 |
| Randomized full | 1 | 9 | 15 | 10 | 10 |
| Half mixture | 1 | 0 | 17 | 17 | 4 |
| Exhaustive | 4 | 5 | 4 | 3 | 3 |

Delays are medians among detections after the change, excluding streams already stopped. Every extra-audit method detected all eligible shifted streams before the horizon. In the single hidden case the proxy raised just six alarms among 498 eligible streams, exactly matching stable outcomes. Randomized full auditing produced 6.28 wrong values on average from change through alarm versus 13.37 for single checking and 75.17 for the proxy through alarm or censoring. For dense changes these figures were 6.27, 1.46 and 75.26. Costs are expectations per accepted prediction. Randomized full auditing sometimes requires four extra checks at once.

With independent training and simulation seeds, median delays for single checking were 17, 24 and 3, for randomized full auditing 15, 11 and 11, and for the mixture 17, 18 and 4. Stable alarms were respectively 0, 3 and 0 out of 500. No observed alarms does not imply zero false-alarm probability. The mixed arm was added after inspecting the initial simulation. Both runs are exploratory.

## Reproduction and scope

From this directory with the [parent dependencies](../README.md) run

    OPENBLAS_NUM_THREADS=1 python monitor.py
    OPENBLAS_NUM_THREADS=1 python -W error -m unittest -v

The JSON includes early stops, restricted mean delays censored at 150, audit costs and wrong values including the alarm round. The study assumes ground truth for any audited bit is available immediately. It gives no bound on delay for small shifts, no individual guarantee before release and no empirical result for language models. Thresholds, detector starts and alternatives are fixed in the script.
