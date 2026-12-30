# Learning the rule and when to replace it

[Prospective protocol](PROTOCOL.md) · [Theory and lower bound](THEORY.md) · [Results by task](summary.json) · [Second experiment](followup.json) · [Extracted programs](readout.json)

**Idriss Olivier Bado · HOKMA Research · 30 December 2026**

Suppose the correct action sometimes depends on a comparison of two signs, but a third sign decides which pair to compare. A single cut on one product cannot generally express this rule. We let the learner consider all compositions of binary tests, including repeated use of different subprograms in different branches. It also decides how much historical data is relevant after a change.

**Main finding.** On a controlled stream with three changes the program mixture made **14.03%** output errors, compared with **25.88%** for a full lookup table with the same restart opportunities. The paired difference was **11.85 percentage points**, approximate 95% interval **[11.39, 12.31]** across 24 streams. All 24 differences favored the mixture. On unstructured random truth tables the mixture lost to the table. The new method also used appreciably more computation.

## What is learned?

The only explicit input to the program is the vector of six signs of a standard Gaussian context. A decision may return any of 16 masks, or choose one unused sign and construct separate programs for its two outcomes. No sign is repeated on one path. This includes every possible function on the 64 inputs, or $16^{64}$ different maps. Code length favors simpler maps. The algorithm integrates over program shape, test order, leaf labels and possible dates at which to forget the earlier observations. It does not receive the type or timing of a change. The six questions and the operation of branching are supplied.

Here is a concrete [recovered rule](readout.json) from the first selector trial with 512 noisy labels. Number the six bits from zero. When bit 4 is zero, compare bits 0 and 3. Otherwise compare bits 2 and 5. Return mask 12 for equality and 13 for inequality. This program gives the right output on all 64 inputs. The complete table does not uniquely determine the causal mechanism.

The [proof](THEORY.md) bounds the number of mistakes relative to an ideal correction in terms of program descriptions, change times and approximation error. For a fixed finite language, $S$ changes, independent audit rate $p$ and a correct systematic mask with conditional probability at least 0.9, the minimax expected positive part of cumulative joint excess loss has order

$$\min\left\{T,\frac{1+S\log(1+pT/S)}{p}\right\}.$$

At zero changes the logarithmic term is zero. This is an order statement under an audit-only observation model. It relies on the same underlying set of checked bits and is distinct from the earlier result for continuous [rotated directions](../representation/THEORY.md). The constants can make upper bounds uninformative at short horizons. A countable-language extension is theoretical only.

## Registered comparison

The [design commit](https://github.com/Hokma-edtech/research/commit/dee1d01cb49c0d56d56daccb71124040812f54fe) preceded evaluation. There are 2,048 accepted predictions per stream, with a common trained logistic baseline and independent random seeds for 24 streams. Each round checks five of nine bits before release. A fresh audit reveals the remaining four only after release with probability 1/4. Their corrections are encoded by masks. Each address points to a value in a fresh lookup table of fair bits. All learned policies start frozen and share the [alarm criteria](../relative-gate/README.md). Scores integrate over any randomized choice without adding sampling noise. There were 12,305 audits across 49,152 rounds per task, averaging 6.001 bit checks per accepted prediction. The six tasks reuse the same underlying streams.

The initial quarter is stable. The switching task then has a two-mask selector, an eight-mask tree and the original selector again in successive quarters. The next four tasks retain a single mechanism after the first quarter. The last hides the useful context and shows independent Gaussian inputs. The same marginal signs are visible for the controls. The earlier refined method sees the original numerical coordinates. Results are full-stream output error percentages, including startup and changes. Lower is better.

| Predictor | Switch | Selector | Tree | Random table | Product | Hidden context |
|---|---:|---:|---:|---:|---:|---:|
| Program mixture | **14.03** | **6.10** | **6.06** | 17.28 | **6.02** | **26.05** |
| Full table with restarts | 25.88 | 16.56 | 16.56 | 16.54 | 16.59 | 32.41 |
| Program mixture without restarts | 28.25 | 17.20 | 17.25 | 26.61 | 17.25 | 35.42 |
| One split on products | 31.17 | 23.42 | 37.95 | 37.29 | 15.26 | 35.48 |
| RBF SVM, full prefix | 28.17 | 18.21 | 17.99 | 21.62 | 19.09 | 33.95 |
| RBF SVM, recent 128 | 22.19 | 9.98 | 9.86 | 13.55 | 10.90 | 31.04 |
| CART, full prefix | 28.62 | 19.76 | 19.91 | 19.92 | 19.95 | 34.27 |
| CART, recent 128 | 22.78 | 11.33 | 10.68 | **13.53** | 11.63 | 31.73 |
| Earlier refined tracker | 22.96 | 16.31 | 32.12 | 32.03 | 7.12 | 26.63 |
| Oracle given the active rule | 2.00 | 2.01 | 2.03 | 2.09 | 2.04 | 2.00 |

The mixture and the table update after each audit with identical exponential weighting and restart prior. SVM, CART and the split refit after every 16 audits. The refined tracker uses completed blocks of 32 or more. The cleanest comparison is the table. The controls have different update frequency and training costs. Mean CPU time on the switching problem was 0.615 seconds per stream for the program mixture, 0.011 for the table, 0.140 for the recent SVM and 0.086 for recent CART. These process timings include algorithm-specific prediction and release computations and exclude shared simulation, BLAS setup and compilation. They do not measure remote tool latency. The posterior mixture costs grow quickly with input dimension and the number of possible run starts.

The table lacks the ability to pool constant outcomes across distinct contexts in the stable quarter. The hidden-context case still permits estimation of time-varying label frequencies. Neither effect should be mistaken for learning an invisible selector. The oracle uses hidden information from the simulator and is exempt from alarms.

## Further controls after inspecting the primary comparison

### Does the learner only recognize the constant initial period?

A stronger control assigns equal prior mass to a constant and to an unrestricted table **at every run start**. In [24 new streams](followup.json), seeds 520001–520024, both methods also have the option to release the most probable mask instead of drawing one. The release alarms are recomputed for each decision rule. The underlying logistic fit and simulator family are shared with the first study.

| Method | Switch, mixture | Switch, mode | Random table, mixture | Random table, mode |
|---|---:|---:|---:|---:|
| Program trees | 13.62% | 12.77% | 17.46% | 14.43% |
| Constant or full table | 24.38% | 21.43% | 16.72% | 9.17% |
| Full table | 25.92% | 19.57% | 16.66% | 9.60% |

On switches the gain against the stronger constant-or-table control is 10.75 percentage points for the randomized policy, paired interval [10.40, 11.10]. The equivalent comparison on the random table is a **loss** of 0.74 point. Local subprograms help share observations when multiple contexts require the same output. They also favor shorter descriptions even where no such structure exists.

### Can we extract a readable rule?

The [program readout](readout.py) maximizes the weight of one whole tree on a pure audit block with 5% independent corruption by a uniformly selected nonzero mask using XOR. This is separate from the online experiments. Thirty-two trials per task train on independent uniformly sampled rows with replacement, reuse prefixes across sample sizes and check **all 64 possible inputs** against the noiseless target. The counts below measure exact function recovery out of 32, including every possible input whether seen or unseen in training.

| Rule family | 32 labels | 64 | 128 | 256 | 512 |
|---|---:|---:|---:|---:|---:|
| Selector | 0 | 3 | 32 | 32 | 32 |
| Eight-leaf tree | 0 | 18 | 32 | 32 | 32 |
| Three-sign product | 0 | 4 | 32 | 32 | 32 |
| Random table | 0 | 0 | 0 | 0 | 8 |

Each three-element list in [the examples](readout.json) represents a test index, the subtree if zero and the subtree if one. An integer denotes an output mask. Truth tables are in lexicographic order. The raw pairs record the number of wrong rows and the number of leaves. Exact recovery of the generating syntax or causal graph is not identifiable in general.

### Can programs decode six learned questions about real digits?

The [digit probe](digit_probe.py) reuses the [five outer folds](../representation/README.md) on 1,797 handwritten digits. Each training fold is split into stratified halves A and B. On A, six binary radial basis SVMs learn the individual bits of a fixed ten-word binary codebook, built by greedy farthest-point selection among even-parity words. On B, each decoder learns to read those six predictions. Evaluation uses only the held-out fold. The program decoder uses no restarts, with unused labels excluded at prediction. The nearest-word decoder needs no training on B. The two pixel controls receive the original 64 entries of each image.

| Decoder | Correct images | Accuracy |
|---|---:|---:|
| Nearest codeword | 1,701 | 94.66% |
| Full table | 1,719 | 95.66% |
| CART on six bits | 1,722 | 95.83% |
| SVM on six bits | 1,726 | 96.05% |
| Tree mixture on six bits | 1,729 | 96.22% |
| SVM on pixels, A only | 1,771 | 98.55% |
| SVM on pixels, full training fold | 1,781 | 99.11% |

The three-image difference against the SVM decoder is small. The [results](digit_probe.json) show that compressing to six answers loses information in this setup. This probe uses six trained SVMs, a different feature map from the earlier digit study. It cannot establish a compute advantage, a cross-writer guarantee or a gain over a full image classifier.

## Reproduce

Use the full project tree on Linux with a C++17 compiler and make. Tested with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and scikit-learn 1.8.0. Run from this directory.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
make check
python -B audit_study.py
python -B followup.py
python -B readout.py
python -B digit_probe.py
```

The [engine](forest.cpp) and [Python interface](marginal.py) expose the pre-update probabilities. Tests compare small cases with exhaustive enumeration of all restart schedules and independent recursive tree sums, verify every last-round label probability, mask future information and check symmetry. The six JSONL files store one line per stream with seed, audit count and the matrix of metrics in the method and column order specified in [summary.json](summary.json). Intervals are Student intervals over paired streams with 23 degrees of freedom conditional on one fitted baseline. Review the [assumptions and prior work](THEORY.md) before extrapolating.
