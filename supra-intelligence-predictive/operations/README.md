# Learning operations from their composed answers

[Protocol](PROTOCOL.md) · [Proofs and prior work](THEORY.md) · [Results](results.json) · [Recovered tables](example.json) · [Persistent faults](persistent.json)

**Finding.** A model given the two-level wiring pattern but no operator catalog learned six categorical operations, their shared outer relation and their input pairing. In each of 32 primary simulated worlds it predicted every input of four entirely withheld tasks correctly. It used an average of **7,171.6 distinct final labels out of 327,680 possible training labels**, or **2.19%**. This depends on the architectural promise and the ability to query chosen inputs.

## What was hidden?

Four visible inputs each take 16 possible values. Two are combined by a left operation and two by a right operation. The first input belongs to the left pair. The grouping of the other coordinates is unknown. Three named left and three named right operations each return one of at most four hidden states. A shared outer operation takes the two states and returns a visible bit. The learner receives no intermediate responses, hidden state names, operators or pairing. A query gives one final output for a chosen task and input.

| Left operation | Right 0 | Right 1 | Right 2 |
|---|---|---|---|
| 0 | 00 train | 01 **test** | 02 **test** |
| 1 | 10 train | 11 train | 12 **test** |
| 2 | 20 **test** | 21 train | 22 train |

Each trial evaluates all 65,536 inputs of each held-out edge, or 262,144 predictions per world. Primitive arguments recur on different edges. The generalization target is a new composition of known components. [Tests](test_operations.py) verify that all nine tasks implement different complete functions in each primary and asymmetric world.

The [learner](infer.py) places the root task in each of three rectangular layouts. A few common probe columns and rows split the arguments into response profiles. Too many distinct profiles rule out a grouping. Four classes on each side of the unique surviving grouping identify the pairing and the two operations up to relabelling under the model. The representative intersections give the outer table. Each later operation uses a smallest separating family of states from a known neighbor. The [example](example.json) stores all six 16-by-16 operations and the 4-by-4 outer relation. Indices are zero-based.

## Primary results

The local plan preceded the experiments, without separate public registration. The 32 worlds use seeds 760001–760032. Inner tables are independently permuted balanced assignments. The outer relation is either a row and column permutation of the incidence matrix of an eight-cycle or a random fair binary table conditioned on trivial row-column symmetry. The learner receives neither family name.

| Outer relation | Correct pairing | All four tasks exact | Learner accuracy | Independent relabelling | One-hot CART |
|---|---:|---:|---:|---:|---:|
| Cycle | 32/32 | 32/32 | 100% | 50.39% | 50.09% |
| Asymmetric | 32/32 | 32/32 | 100% | 59.18% | 55.95% |

The [independent-order control](experiment.py) orders each recovered inner alphabet by first occurrence without synchronizing it to the shared relation. CART receives one-hot task names and input coordinates with exactly the same queried labels. The asymmetric study used 9,014.7 distinct labels on average, or 2.75% of training cells. These are controlled simulations with 32 worlds per condition. The input rows within each world are dependent.

## When is a bridge required?

Removing edge 11 creates two groups with no operation in common. [Theorem 2](THEORY.md) identifies the entire ambiguity. Each group may independently choose a symmetry of the learned outer relation. For an edge joining groups the number of possible completed functions equals the number of simultaneous row-column symmetries.

- For the eight-cycle there are eight possibilities. With balanced inputs the minimax error on a missing cross edge is 50% before a bridge is observed. **Three binary queries are necessary and sufficient** to align the operations. The exact search found depth three and transferred perfectly to all withheld tasks in 32/32 trials. Only edge 11 was used for repair.
- The asymmetric table has one alignment, requiring **zero bridge queries**. Internal reconstruction succeeded in 31/32 worlds and completed all missing tasks exactly in those 31. Seed 760023 exhausted the anchor budget and the learner abstained. Uniqueness given full information does not ensure practical recovery at every budget.

## Observation failures

In the initial noise study on cycle tasks, the repeated vote uses the specified flip probability, an evidence threshold and a cap of 31 calls per cell. A permanent fault stays wrong on every repeat.

| Observation mechanism | Worlds answered | Exact worlds | Mean physical calls |
|---|---:|---:|---:|
| No noise | 32 | 32 | 7,172 |
| 3% independent, single call | 0 | 0 | 4,468 |
| 3% independent, repeated | 32 | 32 | 30,508 |
| 10% independent, repeated | 32 | 32 | 62,746 |
| 3% permanent, repeated | 0 | 0 | 17,873 |

In both zero-coverage cases conflicting profiles ruled out every pairing. Selective accuracy is undefined there. With independent repetitions the joint probability of accepting an erroneous completion is at most 0.05 by the sequential vote and union bound.

**Exploratory correction after observing these failures.** A [second procedure](persistent.py) measures distinct cells, clusters profiles by Hamming distance, votes over each recovered block and uses different exemplars as redundant evidence. On 32 new worlds, seeds 770001–770032, with 3% permanent independent faults across cells, all completions were exact. The method used 97,290.4 distinct labels per world on average, 29.69% of the training domain.

[Theorem 3](THEORY.md) bounds the probability of any error or abstention by 0.000326 for this variant. The bound comes from the proof. The 32 trials cannot statistically establish such a small probability. It requires balanced operations, the cycle relation, independent faults across cells and a separation margin for the wrong pairings. The simulator verified that margin for all 32 worlds after inference. Common disturbances can invalidate the guarantee.

## Reproduction

Run here with Python 3.12, NumPy 2.3.5, SciPy 1.17.0 and scikit-learn 1.8.0.

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    python -B -W error experiment.py
    python -B -W error persistent.py
    python -B -W error -m unittest -v

The scripts rewrite the per-seed results and example. Process times vary. No remote model calls are required. Arbitrary hidden architectures, real-valued operators and passive observations remain outside the analysis.
