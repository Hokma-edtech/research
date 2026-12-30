# Finding five relevant bits among 1,024

[Protocol](PROTOCOL.md) · [Proofs](THEORY.md) · [Screen](screen.py) · [Runner](benchmark_wide.py) · [Results](results.json) · [Rare-rule follow-up](RARE.md)

The selector uses one hidden bit to choose which of two other pairs to compare for equality. No single bit predicts the answer. Two strong pair correlations identify four bits, then an interaction with a recovered pair reveals the selector. Across 24 seeds the screen recovered all five bits every time, with **zero observed errors on 49,152 clean test examples**. The prespecified ExtraTrees-minus-screen mean error gap was **50.081 percentage points** (paired 95% Student interval 49.596 to 50.567, 24 strict wins). The independent units for the interval are seeds. The [finite-sample proof](THEORY.md) gives a separate guarantee under explicit distributional assumptions.

## Experiment

Each seed 731001–731024 supplies 768 training rows with 5% independent label flips and 2,048 fresh rows scored against clean labels. Methods share the split, random feature roles and noise. The six cases share underlying data within seed. Each ordinary feature is an independent fair bit. The proxies case deliberately replaces three training columns with 90%-accurate copies of the noisy label and restores fair random inputs at test time.

The implementation tests singletons and all pairs, then products of one remaining bit with any subset of the selected bits until no addition passes or eight bits have been selected. The simultaneous threshold at 1,024 dimensions is 0.212031. Score ties favor lower indices. A cell predicts its training majority, with ties going to zero and empty cells using the global majority. Pair scoring uses blocks of 256 columns to avoid storing a full score matrix. Arithmetic cost is quadratic in dimension for pairs and exponential in the cap for extensions.

## Clean test error by mechanism

Entries are mean percentages across seeds except the count of exact support recoveries. Each row links to its seed records. Only the selector contrast above was primary.

| Case | Screen | ExtraTrees | CART | RBF SVM | Oracle table | Screen recall | Exact |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Selector](selector.jsonl) | 0.00 | 50.08 | 50.02 | 49.79 | 0.00 | 100.00 | 24/24 |
| [Two-bit routing](routing.jsonl) | 0.54 | 41.28 | 16.15 | 42.76 | 0.00 | 99.54 | 23/24 |
| [Balanced six-bit lookup](lookup.jsonl) | 25.31 | 47.04 | 36.77 | 47.58 | 0.00 | 72.71 | 7/24 |
| [Five-bit conjunction](rare.jsonl) | 3.09 | 3.09 | 12.43 | 3.09 | 0.00 | 0.00 | 0/24 |
| [63-bit majority](dense.jsonl) | 49.66 | 40.29 | 47.15 | 31.38 | — | 45.83 | 0/24 |
| [Disappearing proxies](proxies.jsonl) | 29.23 | 49.80 | 49.83 | 49.91 | 0.00 | 74.17 | 0/24 |

The sparse oracle gets the true coordinates and still estimates cell modes from noisy labels. ExtraTrees uses 96 trees and square-root feature sampling. CART is unrestricted and the SVM uses C=3 and scale gamma. On the selector, removing pairs gave 49.96% error, stopping before extensions gave 25.03%, selecting the top eight marginal scores gave 49.82%, and the majority baseline gave 49.96%. The archive includes every method's mean CPU time and descriptive paired comparisons.

The rare case illustrates why recall matters. The screen missed every positive while matching the majority baseline's low error. [RARE.md](RARE.md) studies a separate exploratory intervention on new seeds. Dense majority exceeds the support budget and the SVM performs better. Disappearing proxies break the independence assumption. This evidence covers synthetic stationary training tasks with a separate distribution-shift stress.

## Scaling diagnostic

Eight separate selector seeds 732001–732008 per dimension all recovered the exact support with zero observed error. Recorded process CPU times include selection and prediction and depend on the machine.

| Bits | Threshold | Mean CPU seconds |
|---:|---:|---:|
| 64 | 0.18756 | 0.00275 |
| 256 | 0.19885 | 0.00679 |
| 1,024 | 0.21203 | 0.04748 |
| 4,096 | 0.22678 | 0.92230 |

## Reproduction

Run from this directory with Python, NumPy, SciPy and scikit-learn. The first command checks the implementation and reconstructs the summaries from the six archives without fitting models. The second runs the expensive benchmark and overwrites those archives and results.json.

```sh
python -B -m unittest -v test_wide
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python benchmark_wide.py
```
