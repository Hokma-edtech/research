# Discovering the tree from passive noisy examples

[Local design](DESIGN.md) · [Proofs](THEORY.md) · [Learner](collapse.py) · [Trials and recovered example](results.json) · [Chain follow-up](chains.json)

**Observation.** If two subtrees feed the same AND gate, then three of their four joint assignments produce the same conditional probability of the terminal label. A different three do so for OR. Under the assumptions below these equalities identify the siblings and gate exactly. Replace them with their computed output and repeat.

This experiment extends the [two-level operation study](../operations/README.md) in a different direction. Here the tree shape, depth, variable assignment, literal signs and gate at each node are hidden. No queries can be chosen, and no intermediate labels are given. The price is a structural assumption. Every supplied variable is used exactly once, internal nodes are binary AND or OR, and adjacent internal gates differ. Arbitrary operations, shared subgraphs, unknown support and general dependencies among raw inputs lie outside this experiment. Without alternation, regrouping three consecutive AND inputs already gives indistinguishable architectures.

## Random trees

Each primary seed supplies 32,768 passive rows of independent fair bits with 5% independent label flips. The learner receives only this design and its final noisy labels. All methods use the same rows. We compare clean predictions on 8,192 new inputs per seed. The exact reconstruction test compares the complete signed formula after canonical sorting within each sibling pair. This is stronger than a finite test-set check. The full [design](DESIGN.md) was written locally ahead of evaluation without separate public registration.

| 24-input method | Exact trees | Clean error | Mean CPU seconds |
|---|---:|---:|---:|
| Recompute conditional means after each contraction | 24/24 | 0.00% | 0.034 |
| Static mixed-difference clustering | 0/24 | 23.07% | 0.074 |
| CART | — | 3.64% | 0.171 |
| ExtraTrees | — | 4.42% | 1.848 |
| Majority | — | 24.52% | — |

There were zero observed errors on 196,608 primary test inputs. The paired mean error gap against static clustering is 23.07 percentage points, with nominal 95% Student interval 21.51 to 24.63 across 24 independently generated worlds. The static ablation orients the literals by marginal effects, then groups clusters by the largest absolute mean of their original cross-pair mixed differences. The sign sets the inferred gate. This is a heuristic ablation. It does not implement the full prior algorithms discussed below. The contraction learner has the advantage of knowing the structural family. The general-purpose predictors are evaluated only for predictive accuracy. CPU times are indicative and machine-dependent.

| Diagnostic, eight seeds each | Training rows | Exact contractions | Clean error, contraction | Static | Majority |
|---|---:|---:|---:|---:|---:|
| 48 inputs, maximum depth 6 | 131,072 | 8/8 | 0.00% | 32.69% | 40.34% |
| 24 inputs, maximum depth 5 | 2,048 | 0/8 | 18.00% | 22.01% | 23.78% |
| 16-input chain, depth 15 | 32,768 | 0/8 | 16.34% | 45.32% | 33.24% |
| 12-input parity, outside the class | 32,768 | — | 50.10% | 49.89% | 50.02% |

The [finite-sample bound](THEORY.md) covers general full-support product inputs and class-dependent noise. It depends on the least probable subtree outcome and the smallest influence on the root. It can be loose on these random trees. A good prediction can conceal a structurally wrong, rarely influential branch.

## What happened on deep chains?

After seeing the chain failure we built a [specialized learner](peel.py). This variant is told the architecture is a chain. It must still infer variable order, signs and gates. It searches for a literal value that almost forces the final answer, removes that part of the data, and learns the residual chain. This order of discovery reverses the bottom-up approach.

On the **same** eight 16-input chains it still recovered zero complete trees, but made just three clean mistakes across 65,536 fresh test rows (0.00458%). These are independent random test draws per world, not full-cube enumeration. The following exploratory study uses new seeds.

| Inputs | Training rows | Exact chains | Clean error |
|---|---:|---:|---:|
| 16 | 32,768 | 2/24 | 0.00407% |
| 16 | 262,144 | 21/24 | 0.00051% |
| 16 | 1,048,576 | 16/16 | 0% |
| 12 | 16,384 | 23/24 | 0.00203% |
| 8 | 1,024 | 20/24 | 0.12665% |

For alternating signed chains, fair bits, label flip rate $q<1/2$ and failure probability $\delta\le1/8$, the [upper and lower bounds](THEORY.md) give the exact-recovery sample order $\Theta(2^d(1-2q)^{-2}\log(1/\delta))$. Two different orders at the bottom can differ on only two out of $2^d$ inputs. The full topology can therefore be exponentially harder to learn than an accurate predictor. The unobserved depth itself is not a supplied parameter.

## Precedents and limits

[Schapire (1994)](https://www.schapire.net/papers/read-once-formulas.pdf) already learns probabilistic read-once formulas from product-distribution examples, including analysis of pair and ancestor statistics. [Rivest (1987)](https://doi.org/10.1023/A:1022607331053) introduces decision lists and learns consistent tests by progressively restricting the examples. [Angluin, Hellerstein and Karpinski](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1989/Archive/CSD-89-528.pdf) study exact read-once learning with queries. The passive family here has strong classical precedents. The conditional-cell reconstruction criterion, its sufficient bound and the exact chain sample-order argument are supplied for review. No priority claim is made.

## Reproduction

Use the [project dependencies](../README.md) and run in this directory.

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    python -B -W error study.py
    python -B -W error peel.py
    python -B -W error -m unittest -v

The study and chain scripts replace their respective result files. Each chain record gives the seed, the exact-tree indicator and the clean mistake count out of 8,192. The tests include the full three-variable signed family, a biased product law with asymmetric label noise, and the two rare-disagreement chain orders.
