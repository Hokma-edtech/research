# Rare signed rules in 1,024 dimensions

[Implementation](rare.py) · [Recorded outcomes](rare.json) · [Earlier screen](screen.py)

This exploratory study follows the zero recall in the original rare task. It uses new seeds 736001–736024. Each stream contains 768 training observations and 2,048 independent test observations of 1,024 iid fair bits. The target is a conjunction of five hidden **signed** literals. Both the support and each required binary value are random. A six-literal conjunction is harder. The placebo has independent ideal positives with probability 1/32. Training labels are independently flipped with probability 5%. Evaluation uses the noiseless target. The tasks share the underlying design, signs and noise within each seed.

## How it works

[Shah and Meinshausen, Random Intersection Trees, JMLR 2014](https://www.jmlr.org/papers/v15/shah14a.html) use intersections within a class to find interactions. Our experiment uses independent subsets of positive rows and omits their branching procedure. It adds both polarities per coordinate, ranks surviving literals by their observed frequency among positives, and scores every prefix of length at most eight. Frequency ties favor the smaller literal index. Packed bits represent both the intersection of the sampled rows' literals and the covered training rows for scoring.

For each subset size $h=8,\ldots,13$ draw respectively 32,768, 8,192, 4,096, 2,048, 1,024 and 1,024 subsets, uniformly without replacement inside each draw and independently between draws. Skip impossible sizes. Use the following score for a candidate $C$ of size $k$, where $Y$ is the noisy training label.

$$
G(C)=\sum_{i:C(X_i)=1}(2Y_i-1)
-\frac{\log\!\left[2^k{d\choose k}k(k+1)/0.05\right]}{\log 19}.
$$

The first term is the number of extra training hits relative to always answering zero. The penalty allocates mass $1/[k(k+1)]$ to size $k$ and divides it among the signed supports. Keep a maximizer if its score is positive, otherwise predict zero. For a fixed true rule, $\log 19$ times its unpenalized gain is the log likelihood ratio against a constant-negative latent rule under the 5% flip model. Under that **specific null**, a union bound and Markov's inequality on each likelihood ratio limit the probability of selecting any rule to 5%, even with data-dependent search. The placebo instead has observed prevalence $0.05+0.90/32$, so this bound cannot be claimed for it.

The strong control is a width-16 beam search. At each extension it considers every unused positive or negative literal. It ranks conjunctions by their covered row count times one-sided Bernoulli KL divergence from the global empirical positive rate. It deduplicates equivalent signed supports, and applies the same final score at all levels up to eight. A further exploratory union of both proposal sets keeps the higher scoring winner, with ties favoring the intersection search. This hybrid was added after viewing both methods on these seeds. It has no separate confirmation sample.

## What probability of discovery can we prove?

Assume the signed conjunction model, $k\le8$. Condition on the target coordinates, all observations on them and the label noise. Let $m$ be the number of observed positives, $g$ the number of these that are true positives, and $w$ the smallest observed-positive count of a target literal. The remaining $d-k$ columns are still iid fair bits. The counts $g,w$ serve only for analysis.

For a subset of $h$ observed positives, the probability that all are true positives is $p_h={g\choose h}/{m\choose h}$. Omit $h>g$. Given a clean draw, every true literal survives. A nuisance column can precede a true one only if it is constant on the draw and its corresponding literal occurs at least $w$ times among the $m$ rows. This event has probability

$$
a_h=2^{1-h}\Pr\{\operatorname{Bin}(m-h,1/2)\ge w-h\}.
$$

With no such nuisance column the first $k$ literals propose exactly the true conjunction. Setting $w=0$ gives a stricter sufficient event that requires no nuisance survivors. Write $r_h$ for the number of draws and $Z$ for the number of these sufficient events. Then

$$\mu=\mathbb E Z=\sum_h r_h p_h(1-a_h)^{d-k}.$$

Repeated draws share the same data, so a naive power of one minus the marginal success probability need not be valid. Conditional on two draws being clean, their overlap $j$ has mass $H_{hl}(j)={h\choose j}{g-h\choose l-j}/{g\choose l}$. For a nuisance column the probability of being bad in both is at most

$$b_{hlj}=\min(a_h,a_l,2^{2-h-l+\max(0,j-1)}).$$

Indeed, disjoint draws may be constant with different polarities, while a nonempty intersection forces constancy on their union. The bound ignores the frequency test when bounding simultaneous constancy. Conditional on the subsets, the columns are independent. Inclusion-exclusion yields

$$
\mathbb E Z^2\le V=\mu+
\sum_{h,l}r_h(r_l-\mathbf1_{h=l})p_hp_l
\sum_j H_{hl}(j)(1-a_h-a_l+b_{hlj})^{d-k}.
$$

By Cauchy–Schwarz, $\Pr(\text{true rule proposed})\ge\Pr(Z>0)\ge\mu^2/V$, interpreted as zero if $\mu=0$. All probabilities integrate over nuisance bits and search randomness conditional on the earlier fixed variables. This controls proposal only. If the true score is nonpositive it cannot win, and a rival can also score higher. For example the penalty alone is 13.49 extra hits at five literals and 15.58 at six. Expected unpenalized gains at 768 labels are 21.6 and 10.8, respectively. The six-literal regime tests the cost of this conservative decision.
## Observed results

Each task pools 49,152 test predictions from 24 independently generated training sets. Recall and precision are pooled over examples. Exact recovery counts seeds for which the final signed rule equals the target. A dash under precision means no positive prediction.

| Task | Search | Exact / 24 | TP | FP | FN | Recall | Precision | Error |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Five | Screen or constant | — | 0 | 0 | 1,532 | 0% | — | 3.117% |
| Five | Intersection | 16 | 1,041 | 0 | 491 | 67.95% | 100% | 0.999% |
| Five | Beam | 19 | 1,208 | 0 | 324 | 78.85% | 100% | 0.659% |
| Five | Hybrid | 20 | 1,274 | 0 | 258 | 83.16% | 100% | 0.525% |
| Six | Screen, constant or intersection | 0 for rule searches | 0 | 0 | 789 | 0% | — | 1.605% |
| Six | Beam or hybrid | 2 | 59 | 0 | 730 | 7.48% | 100% | 1.485% |
| Placebo | Every method | — | 0 | 0 | 1,460 | 0% | — | 2.970% |

At five literals, beam alone recovered three more rules than intersection and took less CPU time (0.175 versus 1.120 seconds per seed on this machine). Both searches recovered the rule on 15 seeds, beam alone on four, intersection alone on one and neither on four. Under equal chances of winning conditional on disagreement, the two-sided exact paired binomial test gives $2(1+5)/2^5=0.375$. These five discordant seeds offer limited evidence for comparing the searches. The post hoc hybrid added just one recovery over beam at about 1.295 CPU seconds per seed. Label budgets match across searches, compute budgets differ. At six literals all searches missed most positives. Precision is descriptive and depends on how often the system defaults to zero. The independent placebo generated no positive predictions in these trials. The 24 seeds are the units for judging reproducibility across training sets. A fresh comparison is needed before claiming a hybrid advantage.

Averaging the conditional proposal bounds across seeds gives 8.33% without ranking information and 43.78% with ranking information at five literals. At six, these figures drop to 0.094% and 0.519%. These averages describe the sampled target columns and noise, with nuisance columns integrated out.

## Reproduction

Run from this directory with Python 3.11+ and NumPy 2+.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B rare.py
python -B -m unittest -v test_rare
```

The first command after setup regenerates `rare.json` with two worker processes. CPU times vary. Entries in `raw` contain a seed and a map of tasks. Each task lists the observed positive count, clean positive count among them, method results and bounds. Method results list TP, FP, FN, exact signed recovery where applicable and CPU seconds. Hybrid timing includes both component searches. The bounds field lists the weakest target count, plain bound and rank-aware bound, or null for the placebo.
