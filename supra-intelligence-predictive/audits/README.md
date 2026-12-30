# How many issue IDs must a fresh audit inspect?

[Targeted audit of the same 44 decisions](TARGETED.md) · [Exact power curves](power.json)

The [historical audit](../multimodel/README.md) certified 0 of 44 candidate sets at a 10% failure ceiling. With the complete historical labels held fixed, **a uniform draw of 125 out of 500 IDs would have less than a one-in-a-million chance of certifying even one of the four genuinely eligible sets**. An upper bound on the sum of their marginal probabilities is $6.8971\times 10^{-7}$, which also bounds the union. The expected total across all 44 sets is 0.000513 certificates. Most of this expectation comes from false certificates, particularly the set with 26 failures among 250 accepted IDs (10.4%).

This exploratory calculation uses the historical counts in [audit.json](../multimodel/audit.json), recovered as $K=N\,\mathrm{actual}$. It preserves all 11 models, four acceptance sizes per model, the original label-free ranking, and the simultaneous 95% procedure. We use the four eligible sets to describe results only. All 44 still enter the multiplicity correction.

| Eligible set | Historical failures | Minimum IDs for 80% | Power there | Minimum IDs for 95% | Power there |
|---|---:|---:|---:|---:|---:|
| Claude 4.5 Opus high | 9/125 | 477 | 80.81% | 484 | 95.68% |
| Claude 4.6 Opus | 11/125 | 497 | 87.18% | 499 | 100% |
| GLM 5 high | 12/125 | 500 | 100% | 500 | 100% |
| MiniMax M2.5 high | 9/125 | 477 | 80.81% | 484 | 95.68% |

Each budget counts distinct issue IDs in a **single new fixed-size draw** without replacement. Multiply by 11 for the grade count. The percentages measure individual certification probabilities. The simultaneous 95% level concerns control of false certification over the full menu. For GLM at 499 IDs, the audit passes only if the omitted ID lies outside the accepted set or is one of its 12 failures. This yields $(375+12)/500=77.4\%$. No smaller budget attains even 80% on this set. Thus certifying **all four together** with probability at least 80% or 95% also requires a census here.

## Exact calculation

Write $b$ for the number of IDs drawn, $N$ for accepted IDs, $n$ for the random number of accepted IDs audited, and $k$ for the failures seen among those. Write $F_{N,j,n}(k)$ for the hypergeometric lower tail assuming $j$ failures among the $N$ accepted. The first unacceptable population count is $J=\lfloor N/10\rfloor+1$. By monotonicity in $j$, the original inverted upper limit passes precisely when $F_{N,J,n}(k)<1/880$, where $1/880=0.05/44$. Equality retains $J$ and fails the audit. Let $c_n$ be the largest passing $k$, or $-1$ when none pass.

The overlap $n$ is hypergeometric with parameters $(500,N,b)$. Conditional on $n$, the accepted subsample is uniform. Averaging $F_{N,K,n}(c_n)$ over that overlap and cancelling the subset count gives

$$
P_{N,K}(b)=
\frac{\displaystyle\sum_{n=0}^N {500-N\choose b-n}
\sum_{k=0}^{c_n}{K\choose k}{N-K\choose n-k}}
{{500\choose b}}.
$$

Impossible binomial coefficients are zero. The code uses integer counts, comparing exact fractions at all 501 budgets because discrete power can decrease. It converts to decimals for reporting. Shared IDs induce dependence across the 44 decisions. Summing their probabilities gives an expected count without assuming independence.

## Reproduce

Run in this folder with Python 3.10+ and its standard library.

    python -B audit_power.py
    python -B -W error -m unittest -v test_audit_power

[power.json](power.json) records all 44 sets at the listed budgets, threshold crossings with previous-budget powers, and full curves for the eligible count pairs indexed by $b=0,\ldots,500$. The function `numerators(N,K)[b]` returns the exact numerator for any set. Tests include exhaustive enumeration and direct inversion on a small population.

These are retrospective planning probabilities conditional on one historical table. No fresh audit was performed. The calculation provides no new certificate, prospective performance estimate, optional stopping rule or adjustment for changing the menu after inspecting grades.
