# Discovering an unknown computation tree

[Design fixed before the runs](PROTOCOL.md) · [Theorems and proofs](THEORY.md) · [Prior work](RELATED.md) · [Estimator](recover.py) · [Independent evaluator](study.py)

## Replication package

[**Learning read-once computation trees from final outputs**](#reproduce) · [Download the complete replication archive](https://github.com/Hokma-edtech/research/raw/main/supra-intelligence-predictive/architecture/Bado_Replication.zip) · [Checks for the separating designs](check_designs.py) · [Recalculate the tables](tables.py)

The source files and synthetic observations are also available individually in this directory. To reproduce the experiments, run [reproduce.py](reproduce.py) as described [below](#reproduce).

## What can be recovered?

Imagine seeing only the final reading of a circuit with 12 controls, each taking four positions. The wiring, depth and tables inside the circuit are hidden. A reference configuration is supplied. Moving one control at a time around that reference must allow all four readings. Each control occurs once and each intermediate message takes at most four values. Under these assumptions we can learn the complete input-output map and count the possible labelled tree shapes.

With four states and 64 inputs the exact minimum fixed design requires **1,143,201** final readings. An adaptive procedure has a worst-case cap of **19,091** including extra unary checks. The four tested trees used 18,727.5 readings on average. The proof allows any input query, including large simultaneous changes. It does not require a catalogue of permitted operations.

## Architecture of the learner

1. Measure the reference and one-input responses. Use the resulting permutations to name all messages by their final output with exterior inputs at reference.
2. Read each pair of controls. These tables reveal the operations at common ancestors. Group equal tables up to transposition, and recover the reduced hierarchy from the resulting pair labels.
3. At an associative component count the interchangeable groupings. At a nonassociative one choose entries of three-input tables to discover the closest pair in a triple. Insert the next block by repeatedly halving its possible attachment positions.
4. Compile the inferred binary tables and connections into an executable predictor. No query is made during prediction.

See [passive learning](../passive/README.md) for a distinct experiment without selected inputs, and [multi-task operation inference](../operations/README.md) for the earlier two-level study.

## Twelve controls

Every row uses 32 worlds, each evaluated on 4,096 independent uniform inputs excluding the training probes. The assignment of leaf names, input encodings and reference positions is hidden. The reference vector itself is given to the learner. The oriented gate is known only through its measured responses. The same shape generator and leaf permutations are used across methods within each world. [Raw data](worlds12.json) include every seed.

| Operation family | Exact original hierarchy | Compatible shapes per world | Mean queries | Adaptive error | Pairs only | CART |
|---|---:|---:|---:|---:|---:|---:|
| Common symmetric, nonassociative | 32/32 | 1 | 667.375 | 0% | 53.08% | 69.97% |
| Common ordered, nonassociative | 32/32 | 1 | 655.125 | 0% | 59.93% | 67.47% |
| Independent tables | 32/32 | 1 | 631 | 0% | 0% | 73.42% |
| Addition modulo four | 0/32 | 13,749,310,575 | 631 | 0% | 0% | 74.86% |
| First nonidentity | 0/32 | 58,786 | 631 | 0% | 0% | 0.31% |

A pair-only decoder uses a left bracketing of the inferred blocks. It recovers none of the 32 original trees in the first row. The decision tree classifier uses the full list of adaptive probes and outputs with one-hot inputs. It has no structural promise. These comparisons demonstrate dependence on the chosen model class. In the last two rows all compatible hierarchies agree on every possible input. Recovering the particular simulator tree cannot be required.

**Noise stress.** A single response with independent 5% uniform replacement among other labels caused rejection in all 32 primary worlds. Repeating each query nine times recovered all 32, at a mean of 6,006.375 physical calls per world. The one-world probability bound is based on at most 709 probes. The [tests](test_architecture.py) also show how a change outside all queried inputs defeats any claim of model verification without a promise.

## Exhaustive and scaling checks

In [40 six-input worlds](worlds6.json) the adaptive decoder made zero errors on all 157,545 unqueried assignments. In the following scaling study every original topology and all 16,384 test outputs per row were correct.

| Inputs | Mean adaptive probes | Full radius three | Minimum fixed design |
|---|---:|---:|---:|
| [16](worlds16.json) | 1,183 | 16,249 | 16,233 |
| [32](worlds32.json) | 4,714 | 138,481 | 138,449 |
| [64](worlds64.json) | 18,727.5 | 1,143,265 | 1,143,201 |

The primary implementation measures all unary entries to check the reference. The compact variant saves one per input under the promise. The exact fixed-design optimum is a theorem, not a competitor fitted on all million points. The fixed decoder and compact adaptive learner are tested by exhaustive small-world evaluation. The balanced-edge search prioritizes query cost over computation. Enumerating candidate edges and scanning possible table entries can take substantial CPU time.

## Reproduce

In a Python 3.12 environment, run these commands from this directory or from the extracted archive.

    python -m pip install -r requirements.txt
    python -B reproduce.py

The driver runs the finite checks and seven tests, regenerates all five JSON files in a temporary directory, verifies that the records agree byte for byte and prints the two result tables. It leaves the archived records untouched. For a quick check using only the Python standard library, run the two scripts separately.

    python -B check_designs.py
    python -B tables.py

The SHA-256 digest of [Bado_Replication.zip](Bado_Replication.zip) is `e549380fa2f7ac0825bf2094dde3279abb37d9f721ce1be15892bb391e4a3317`.

### Original simulation commands

To run the evaluator directly, use the [project dependencies](../README.md) and run

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    python -B -W error -m unittest -v
    python -B -W error study.py

The second command rewrites the five result files. The primary protocol is [commit fb8f4bc](https://github.com/Hokma-edtech/research/commit/fb8f4bc1ca5eddb8616989ae69ed1e8cd9922133). The sharper fixed design was derived separately and does not change the measurements. The query count includes distinct training inputs only. The code in the simulator, test checks and held-out scoring have access to the generator. The estimator receives the output function, reference vector and alphabet size alone.
