# Can a predictor learn which measurements matter?

[Project](../README.md) · [Proofs](THEORY.md) · [Independent replication](replication.json) · [Handwritten digits](digits.json)

**Idriss Olivier Bado · HOKMA Research · 30 December 2026**  
Research note. This study tests discovery in a restricted family. The practical question is how a predictor can learn to correct a recurring mistake when only a fraction of its answers are checked. A future application is deciding how to use tool feedback after a retrieval or reasoning system changes. No language model or production service was tested.

## Main result

The model learns two directions from sparse feedback, compares the squares of the corresponding projections, and estimates when this comparison should change its prediction. The directions can point anywhere in six dimensions. The simulator never gives them to the learner.

In a replication with 48 streams of 4,096 accepted predictions each, the refined method made **10.99% output errors**. A quadratic SVM with the same checks made **11.74%**. The paired advantage was **0.75 percentage points**, approximate 95% interval **[0.41, 1.09]**, with lower error on **37 of 48** streams. The score averages over the policy's randomized address choice. The hidden rule is purposely drawn from the family the method searches.

| Correction fitted to the same audit stream | Output error | Streams won by refined method |
|---|---:|---:|
| Original dictionary of 63 products | 17.80% | 48 |
| SVM with radial basis kernel, C = 3 | 13.56% | 46 |
| Spectral proposal without local search | 13.14% | 47 |
| Homogeneous quadratic SVM, C = 0.3 | 14.07% | 48 |
| Homogeneous quadratic SVM, C = 3 | 11.74% | 37 |
| Homogeneous quadratic SVM, C = 30 | 11.68% | 34 |
| **Refined proposal** | **10.99%** | — |
| Oracle given the true regime and directions | 2.04% | 0 |

The primary comparator in [the replication script](confirm_rotated.py) is the degree-two SVM with C = 3. The other costs are sensitivity checks. No tuning on test labels, external preregistration or multiplicity correction was performed. The interval uses the standard error of the 48 paired differences and a Student quantile with 47 degrees of freedom. It is conditional on one trained base model and one simulator. The 196,608 rounds are not treated as independent estimates of the gap. Seeds are $124000+10i$ for $0\le i<48$, with search seed equal to stream seed plus nine. The base model uses seed 70017. There were 49,205 audits.

## How the model learns a representation

Each accepted prediction involves a nine-bit address and its value in a fresh public table of 512 independent fair bits. A [trained logistic model](../learned/study.py) gives a probability per bit. The base policy checks the five least certain bits. It accepts cases for which the product of the four remaining confidence scores is at least 0.90, computed without ground truth. A correction mask flips some of these four unchecked bits in confidence order.

After release, an independent audit with probability $p=1/4$ reveals the missing four bits and hence the correct mask. Expected cost is $5+4p=6$ bit checks per accepted prediction. These counts exclude computation and the cost of rejected inputs. The simulator scores every prediction for evaluation. Only audited feedback enters the updates.

1. Partition completed audits into globally aligned blocks of 32, 64, 128 and larger powers of two. On a completed block, use only its first half to propose features. Let $g_i$ be +1 or −1 for the two most frequent observed masks, zero otherwise.
2. Estimate the weighted mean and $H=k^{-1}\sum_i g_i(X_iX_i^\top-I)$. Propose a linear projection, two squared projections on the extreme eigenvectors, their difference, the full quadratic form and the difference of the squared coordinates with largest and smallest diagonal entries. Add the original 63 nonempty square-free products.
3. In the refined version, perturb the extreme directions at decreasing scales, orthonormalize each pair and keep those decreasing the observed mask error on the first half. Add the resulting difference of squares as a 70th candidate. The feature family is specified in advance. Its continuous parameters are learned.
4. On the second half, select the scalar, observed threshold and two output masks minimizing empirical error, allowing a constant. The new rule becomes eligible at the next prediction. The last completed block of 32 also feeds a short-memory slot.
5. The [shared tracker](../discovery/THEORY.md) combines the learned slots and 16 constant masks. The tracker uses the average of address and value errors, learning rate 1.5 and a switch budget based on four segments. The frozen policy remains in use until an absolute or comparative alarm fires, each with level 0.025. An alarm can only affect the next prediction. All fitted controls use this same tracker. The oracle is exempt from learning and activation delays.

The [proof](THEORY.md) shows why the approach can recover a hidden pair. For independent standard Gaussian coordinates, orthonormal $u,v$ and independent XOR noise, the population moment is

$$\mathbb E[g(XX^\top-I)]=\frac{2\theta}{\pi}(uu^\top-vv^\top),$$

where $\theta$ is the probability of no error minus the probability of exactly swapping the two masks. With noise probability at most 0.1 and fixed dimension, the refined rule has expected ideal-mask disagreement $O(\log(em)/m)$ after $m$ pure audits. With $J$ stationary segments over $T$ accepted predictions the earlier release analysis gives $O(J\log^2(eT)/p)$ for the expected positive part of cumulative excess joint loss. The constants depend on dimension and can be large. These statements do not supply a finite-sample guarantee of the empirical percentages above.

## What happens when the problem changes?

The context $X$ consists of six new independent standard normals per round. A stable first quarter requires mask zero. A change then chooses one of two distinct nonzero masks by the sign of a fixed function of $X$. The rotated task uses $(u^\top X)^2-(v^\top X)^2$ for a hidden orthonormal pair from Gaussian QR. In the return task the third quarter switches back to zero before the same pair returns. The placebo exposes an independent context while the hidden rotation still controls the answer.

The [16-stream comparison](fresh.json) used new seeds 123000–123015, training seed 60017, 16,525 audits and the same horizon. Entries are mean **output error percentages** over the full stream. Lower is better.

| Change | Old | Spectral | Refined | RBF SVM | Quadratic SVM | Oracle |
|---|---:|---:|---:|---:|---:|---:|
| Product of three coordinates | 4.77 | 4.98 | 4.98 | 19.24 | 21.29 | 1.93 |
| Linear projection | 14.12 | 8.90 | 8.93 | 8.15 | 21.43 | 1.91 |
| Difference of coordinate squares | 18.06 | 5.63 | 5.63 | 13.71 | 11.68 | 1.92 |
| Difference of rotated squares | 17.58 | 12.49 | 10.81 | 13.47 | 11.56 | 1.90 |
| Return to the rotation | 13.38 | 10.42 | 9.59 | 10.90 | 9.84 | 1.89 |
| Independent context | 20.96 | 20.89 | 20.88 | 21.08 | 21.31 | 1.90 |

Both SVMs use all block labels, C = 3 and scale-based gamma. The polynomial kernel has degree two and zero constant. It is even in the input, which limits it on odd targets. The degree-two control was added after inspecting the first comparison and the other methods reproduced exactly. Consecutive exploratory seeds can overlap across the stream and search random generators. Only the separate 48-stream experiment is used for the main interval.

The original dictionary wins on its own product task. The RBF SVM wins on linear changes. The near tie of spectral and refined methods on coordinate squares suggests that local search matters mostly for hidden rotations. The independent context leaves a large gap to the oracle. A lower loss on one structured family does not establish general superiority.

## Learning the mask in isolation

This study removes the release gate, tracker and lookup table. Each training block contains only the rotated regime. Masks 5 and 13 are corrupted independently with probability 5% by XOR with a uniform nonzero mask. For each block size, 48 independent trials compare the two methods on the same 4,096 fresh contexts per trial. The endpoint is disagreement with the **noiseless mask**. The second half of the training block still fits the cut and both labels.

| Audited examples | Spectral error (%) | Refined error (%) | Paired SE of difference (points) | Refined feature selected |
|---:|---:|---:|---:|---:|
| 64 | 36.543 | 33.911 | 1.147 | 15/48 |
| 128 | 26.687 | 21.858 | 0.862 | 27/48 |
| 256 | 17.746 | 10.274 | 0.838 | 43/48 |
| 512 | 12.831 | 4.755 | 0.385 | 48/48 |
| 1,024 | 8.400 | 2.416 | 0.341 | 47/48 |
| 2,048 | 6.243 | 1.169 | 0.294 | 48/48 |
| 4,096 | 4.490 | 0.566 | 0.141 | 48/48 |

The [paired experiment](comparison.json) is separate from the [initial recovery diagnostic](recovery.json), which also measures mean absolute cosine after matching axes up to signs and permutation. That alignment reaches 0.997 for the initial estimator at 4,096 observations. Small angular errors can still flip predictions near a boundary. The empirical trend alone does not prove an asymptotic rate.

## Earlier runs and diagnostic checks

The [initial study](online.json) used two batches of 12 streams with baseline training seeds 40017 and 50017. There were 24,622 audits. The original dictionary, its second-half-only variant, shuffled proposal labels, spectral features and RBF SVM attained 17.87%, 18.36%, 18.21%, 13.10% and 13.50% output errors respectively on the rotated task. The stable control was 1.97% throughout. Each row of [streams.jsonl](streams.jsonl) contains the seed, audit count and one output-error vector per case, in the CASES and METHODS order of [online.py](online.py). The JSON summaries also report address error, joint loss and last-quarter value error.

For stream 121000 a [recorded proposal](trace.json) trained on 512 audits became eligible at prediction 3945. Its two axes have absolute cosines 0.9963 and 0.9870 after matching them to the hidden axes. It chose a contrast threshold of −0.04083 and masks 7 and 13. Eligibility alone does not show how much weight it received.

The [independent noise checks](checks.json) use 10,000 new accepted addresses for each of four base models. The one-sided binomial upper bounds range from 4.31% to 4.76%, with simultaneous coverage at least 99% by Bonferroni. Independence of the new context from the base residual is part of the generator. These checks cannot establish a context-conditional guarantee on real data.

## A test on real handwritten digits

The [digits experiment](digits.py) uses the 1,797 images from [scikit-learn load_digits](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html). Pixels are divided by 16. Five stratified shuffled folds use seed 90721. Each training fold fits all 45 digit pairs. Every test image receives one vote per pair, with ties broken by the smaller class. The representation method centers on the first half of each shuffled pair, proposes its six spectral or mean features, and selects among them and 64 pixels on the other half. The pixel baseline uses one fitted threshold per pair. Standard controls use the full training pair.

| Pairwise classifier | Correct images | Ten-class accuracy |
|---|---:|---:|
| Best single pixel | 1,476 | 82.14% |
| Shuffled proposal labels | 1,477 | 82.19% |
| Nearest centroid | 1,623 | 90.32% |
| Learned representation without refinement | 1,626 | 90.48% |
| Logistic regression | 1,757 | 97.77% |
| RBF SVM | 1,781 | 99.11% |

The mean projection won in 210 of 225 classifiers, a full quadratic form in seven and a pixel in eight. Just three more images were correct than with nearest centroids. This is an offline probe of the unrefined module, with no separation by writer. It supplies no evidence that the refined online agent beats standard classifiers on real data. [Full results, fold scores and confusion matrices](digits.json).

## Relation to earlier work

[OC1](https://arxiv.org/abs/cs/9408103) studied randomized optimization of oblique splits. [Yang et al.](https://proceedings.neurips.cc/paper_files/paper/2017/file/4db0f8b0fc895da263fd77fc8aecabe4-Paper.pdf) studied second-order moments for multi-index recovery. [La Cava et al.](https://arxiv.org/abs/1807.00981) studied learned concise representations. The research question here concerns the combination of a two-direction search, independent cut selection and a release policy under sparse audits. A broader priority review remains necessary.

A relevant next test would use real retrieval failures with timestamped evidence, a fixed audit budget, multiple model families and held-out domains. It should measure wrong answers and abstentions together, compare tuned retrieval and calibration baselines, and charge for latency and computation as well as labels. No deployment claim follows from the current simulations.

## Reproduction

Use the full project directory, since the scripts import the earlier discovery, gate and logistic experiments. Tested with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and scikit-learn 1.8.0. Run from this directory. The scripts replace their own result files locally. Parallel experiments use up to four worker processes.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B online.py
python -B verify.py
python -B recovery.py
python -B compare.py
python -B fresh.py
python -B confirm_rotated.py
python -B digits.py
python -B -W error -m unittest -v
```

The [feature code](features.py) and [refinement code](refine.py) are shared across simulations. The replication stores all paired output errors and its seed list. Floating-point eigenspaces and ties may vary across numerical libraries.
