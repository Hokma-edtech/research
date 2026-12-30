# Exact evidence costs with unequal prices

[Theorems](THEORY.md) · [Verified price curve](curve.json) · [Audit replay](replay.json) · [Greedy results](greedy.json)

An issue may require an initial setup, such as loading a test environment, followed by a separate inspection of each model's verdict. These two costs can vary across issues and models. This study asks how much evidence is necessary to resolve the [44 historical threshold decisions](../audits/TARGETED.md) simultaneously.

**Result.** We computed a minimum-cost certificate for every nonnegative ratio between setup and grading prices. The exact minimum is a continuous piecewise-linear curve with 14 segments. Its proof uses only the archived table, integer comparisons and rational arithmetic after establishing the rankings. A separate heuristic that does not inspect future grades lowers the cost of the earlier adaptive rule at each of eight tested ratios. The comparison is retrospective.

## A transparent pricing scenario

Use the original 11 models, 500 shared issues, 10% ceiling and four nested acceptance sizes per model. The archive supplies call counts $a_{ij}$ on every completed attempt. Define the price of grade $(i,j)$ as $1+\lfloor a_{ij}/25\rfloor$ and the opening price for issue $j$ as $t(1+\lfloor\operatorname{median}_i(a_{ij})/25\rfloor)$. The multiplier $t$ is nonnegative. Prices are hypothetical workload tiers. The archive contains no measured human verification fee. The rule for choosing prices was defined after the historical study.

The [fixed table](../multimodel/SOURCES.md) is treated as a finite population. A conclusion is exact when it holds for all completions of the uninspected verdicts. Certifying that an archived set passed or failed does not forecast the quality of future model answers.

## The minimum cost at all prices

On each half-open interval starting at the indicated $t$ and ending at the next start, the answer is $G+tC$. The last interval extends to infinity. At each boundary either adjacent witness is optimal. Each displayed witness uses exactly 1,013 grades. The distinct issue count is for that witness and other optima may tie.

| Start | Grade price sum G | Opening price sum C before scaling | Issues |
|---:|---:|---:|---:|
| 0 | 1,777 | 592 | 287 |
| 1/4 | 1,779 | 584 | 285 |
| 1/3 | 1,792 | 545 | 272 |
| 1/2 | 1,801 | 527 | 264 |
| 2/3 | 1,817 | 503 | 256 |
| 1 | 1,829 | 491 | 251 |
| 3/2 | 1,835 | 487 | 249 |
| 5/3 | 1,840 | 484 | 248 |
| 2 | 1,850 | 479 | 246 |
| 7/3 | 1,857 | 476 | 245 |
| 5/2 | 1,862 | 474 | 244 |
| 9/2 | 1,871 | 472 | 243 |
| 6 | 1,877 | 471 | 242 |
| 13/2 | 1,890 | 469 | 241 |

At $t=1$, opening 251 issues at the indicated prices gives a joint cost of 2,320. Minimizing the number of issues alone can be suboptimal. For example, the final 241-issue witness costs 2,359 when evaluated at $t=1$.

The exact computation sees all grades in advance. An [offline greedy rule](greedy.py) also sees all grades, but simply chooses the cheapest cost per additional matching slot at each step. Its eight costs are within 1.9% of the optimum. The proved general guarantee is a harmonic factor depending on the maximum number of useful grades per issue. The theory also gives a polynomial matching reduction at overlap two and an NP-hardness construction at overlap three.

## Choosing what to inspect without the answers

In [the replay](replay.py), the original adaptive policy uses already revealed failures and archived ranks. A price-aware variant divides its priority by the next inspection cost, including setup only for an unopened issue. Both policies can learn a verdict only by paying for it, and both use the same decisive witness counts. This tweak is exploratory. It was compared on the same historical records used to develop the algorithm.

| Opening multiplier | Exact offline | Greedy offline | Original schedule | Price-aware schedule | Grades, price-aware | Issues, price-aware |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1,777 | 1,777 | 2,671 | 2,235 | 1,238 | 424 |
| 1/4 | 1,925 | 1,928.50 | 2,885.50 | 2,560.75 | 1,268 | 372 |
| 1/2 | 2,064.50 | 2,070.50 | 3,100 | 2,887.50 | 1,322 | 360 |
| 1 | 2,320 | 2,333 | 3,529 | 3,292 | 1,372 | 333 |
| 2 | 2,808 | 2,820 | 4,387 | 4,119 | 1,469 | 321 |
| 4 | 3,758 | 3,788 | 6,103 | 5,759 | 1,628 | 321 |
| 8 | 5,642 | 5,725 | 9,535 | 8,458 | 1,679 | 320 |
| 16 | 9,394 | 9,572 | 16,399 | 13,658 | 1,695 | 319 |

At $t=8$, the alternative spends 11.30% less than the original schedule while reading 416 more grades and opening 52 fewer issues. No guarantee of improved online cost on new data follows. Both decisions and prices should be fixed prospectively for such a study.

## Reproduction

Use the [project dependencies](../README.md). Run in this directory with Python 3.12, NumPy and SciPy.

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    python -B -W error -m unittest -v
    python -B frontier.py
    python -B greedy.py
    python -B replay.py

The first command after setup verifies the archived curve without solving a linear or integer program. It checks every endpoint, two forms of deliberately corrupted evidence, all historical replay totals and small instances. The last three commands regenerate the artifacts. Different solvers can choose other tied witnesses. The [frontier search](frontier.py) starts with optimal solutions at zero and a very large price, evaluates intersections of candidate lines recursively and checks the resulting support after removing ties. The method uses a problem-specific branch at one endpoint. For a different table it may require extra splits.

In [curve.json](curve.json), each segment stores a hexadecimal grade mask. The bit at position $500i+j$ refers to model $i$ in the manifest and issue $j$ in the sorted archive, counting both from zero. Bounds store row prices on the integral scale after multiplying by the denominator of $t$. Row order is model first then prefix length. The branch lists are ordered closed, open. The polynomial matching algorithm is a theoretical result. The full archive exceeds its overlap bound and uses the parametric optimization instead.
