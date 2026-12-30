# Can a new repository be treated as a mixture of the others?

[Historical run tables](../multimodel/README.md) · [Unlabelled transfer study](../transport/PROTOCOL.md) · [Analysis](drift.py) · [All witnesses](results.json)

**An observable match can conceal a label mismatch.** In 51 of 132 leave-one-repository-out comparisons, the held-out call and cost histogram at median resolution is exactly reproducible as a convex mixture of the other repositories. In **50 of those 51**, adding the historical benchmark verdict makes an exact mixture impossible. Both the 51 feasible visible mixtures and the 50 contradictions have rational certificates.

This retrospective diagnostic reuses 500 common SWE-bench Verified issues, 12 repositories and 11 archived model configurations. One model and one target repository form a comparison. The target is the uniform finite population on that repository. Each source has its own uniform population. Source weights are unrestricted and may vary by model and target. The question concerns equality of these **empirical tables**. Sampling variation alone can move small samples outside a hull even when population laws agree. Repository sizes range from 1 to 231. The comparisons overlap extensively. No significance test, new model run, claim of population drift or prediction of patch correctness is implied.

## Label-free rejection

Compute call and reported-cost quartiles on the pooled eleven source repositories only. Count thresholds strictly exceeded, forming a $4\times4$ histogram. At median resolution collapse each axis into two bins. Let $p$ be the visible target masses and $q_j$ the visible source masses. With $\Delta$ the probability simplex, solve

$$d=\min_{w\in\Delta}\frac12\left\|p-\sum_j w_j q_j\right\|_1
=\max_{0\le f\le1}\left[p\cdot f-\max_j q_j\cdot f\right].$$

For zero-sum residuals the positive parts sum to total variation. Maximizing against a bounded vector takes exactly this sum. Interchanging the finite linear programs gives the dual. For **any** bounded vector the displayed gap is a lower bound, even if the optimizer was inaccurate. The code rounds its dual vector to millionths, then computes this gap with exact integer fractions from the original counts. A strictly positive gap proves infeasibility. A zero gap alone proves nothing. For feasible coarse cases we independently recover rational mixture weights and check every coordinate. The one feasible coarse joint case is similarly checked in the tests.

| Visible features | Comparisons | Certified outside hull | Median minimum TV |
|---|---:|---:|---:|
| Quartiles, all targets | 132 | 132 | 0.1764 |
| Quartiles, targets of at least 20 issues | 77 | 77 | 0.1061 |
| Medians, all targets | 132 | 81 | — |
| Medians, targets of at least 20 issues | 77 | 36 | — |

The smallest quartile distance was 0.00310. A procedure requiring exact visible mixture equality would therefore reject every quartile case before seeing a target grade. Coarsening can hide a contradiction. Among the 51 coarse matches, 49 have positive coverage under the cost rule below. Their observed risks fall outside the exact-mixture identification interval in 25 cases, including 12 above its upper endpoint.

## How much unseen label drift must be allowed?

For a joint source histogram $Q_j$ over bins and success or failure, retain attempts whose cost does not exceed the pooled source median. Write $A$ for these bins. Let $e_z$ be target failure mass in bin $z$. Before accessing target grades, minimize and maximize

$$
\frac{\sum_{z\in A} e_z}{\sum_{z\in A}p_z}
\quad\text{subject to}\quad
0\le e_z\le p_z,\quad w\in\Delta,\quad
\mathrm{TV}\left((e,p-e),\sum_j w_j Q_j\right)\le d+\epsilon .
$$

This interval is sharp for unrestricted probability masses with those assumptions, since each feasible point constructs a law. Its endpoints allow fractional counts and are numerical LP values, not confidence limits. The minimum feasible radius is $d$. Marginalization gives necessity. For sufficiency scale each nearest source-mixture bin to the target bin mass, splitting new bins arbitrarily. This construction charges only marginal TV. It need not match the actual failure labels.

The quartile analysis retains 2,846 of 5,500 completed attempts with 496 historical failures. Ten folds retain nothing. The last three columns use the 122 nonempty folds. Joint compatibility uses all 132 and a numerical tolerance of $10^{-7}$.

| Additional TV $\epsilon$ | Compatible labelled histograms | Median interval width | Observed risk above upper bound | Above after hypothetical 30% flips |
|---|---:|---:|---:|---:|
| 0 | 5 | 0.186 | 32 | 75 |
| 0.02 | 7 | 0.404 | 15 | 40 |
| 0.10 | 80 | 0.713 | 2 | 2 |

An independent hidden flip of each binary verdict at rate $u$ gives expected selective risk $u+(1-2u)r$ and preserves all observables. The flip column is a counterfactual stress, not a report of grading errors. Even without injected flips, only four minimum-radius upper endpoints were at or below 10%, and three of those four underestimated an actual risk above 10%. Adding 0.02 TV leaves no such endpoint. Without a restriction on hidden label shift, any positive-coverage acceptance set can have any population risk between zero and one while keeping the same unlabelled histogram.

## Reproduce

Use NumPy and SciPy with the sibling multimodel tables, from this directory.

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B drift.py
    python -B -W error -m unittest -v

Records are model-major, repository-minor in the listed order. Bin indices are four times the call bin plus the cost bin, or twice for median bins. Joint rows interleave failure then success. The vectors w and cw are bounded witnesses in millionths for quartiles and medians. The associated gaps are exact fractions. The coarse_passes map uses zero-based record indices, and its nonzero mixture weights index sorted repositories with the held-out one removed. Its w and gap concern the joint labelled table. Inputs and benchmark caveats are documented in the [source manifest](../multimodel/SOURCES.md).
