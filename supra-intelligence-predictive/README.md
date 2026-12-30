# Supra-Intelligence Prédictive / Predictive Identifiability

**Research programme — Idriss Olivier Bado / Hokma Group / Hokma Africa — 2026-12-30.**
Working title: *Budgeted Predictive Identifiability with Adaptive Evidence Certificates* (BPI).
How much evidence must a predictor buy before it can answer, change a rule or accept a batch of outputs? This project studies those three decisions separately using mathematical bounds, controlled experiments and a replay of public coding-agent records.

**[Bilan scientifique en français](BILAN.md)** · [Current status and research gaps](ROADMAP.md) · [Test the full project](check.sh)

**Unknown architectures.** An [exact query calculation](architecture/THEORY.md) gives a cubic fixed design and a quadratic adaptive design for hidden binary trees over a fixed alphabet of at least three symbols. Each input must occur once and a reference with bijective unary responses must be supplied. The [adaptive method](architecture/README.md) learned 32 out of 32 main simulated hierarchies. [Separate passive experiments](passive/README.md) use independent noisy examples for alternating signed Boolean trees. Very low prediction error can coexist with failed structural recovery.

**Historical result.** Of 5,500 archived attempts covering 11 model configurations on the same 500 issues, an [adaptive audit](audits/TARGETED.md) needed 1,263 verdicts on 372 issues to resolve all 44 fixed decisions at a 10% failure ceiling. Four sets passed. A schedule without feedback needed 1,888 verdicts. A [verified hindsight certificate](audits/certificate.json) uses 1,013 verdicts on 241 issues and proves both numbers minimal for this table. These are costs of retrospective verification. Choosing the least expensive completed attempts [beat our learned selector](multimodel/README.md) at half coverage.

**Mathematical results.** A [binary tracker](anytime/THEORY.md) attains a sharp minimax equivalent under independent audits and switching noise-bounded targets while learning when to change the published rule. A [diagnostic design theorem](transport/THEORY.md) identifies the minimax information cost for estimating a mixture of two known finite report laws. The [priority review](PRIOR_ART.md) distinguishes the derivations from close predecessors. No priority claim is made.

In a simulation specified in the repository before evaluation with three changes and 25% audit probability, the program mixture reduced output error from 25.88% for the full table to 14.03%. A random-table control reversed the ranking. In a separate language-model pilot exact planning had no additional benefit. The results apply to different tasks and should be read separately.

## The challenge

A language or machine-learning model can be highly capable yet lack the evidence that
determines a particular answer. More tokens, more parameters or repeated inference
cannot necessarily recover missing information. The goal is to allocate a limited
budget to the **evidence necessary to identify the answer**, and abstain if the
remaining uncertainty cannot be certified below a specified threshold.

OpenAI's [Why language models hallucinate](https://openai.com/index/why-language-models-hallucinate/)
(2025) and [BrowseComp](https://openai.com/index/browsecomp/) (2025) document the
relevance of hallucinations and difficult information acquisition. This project is
independent and does not imply endorsement or collaboration.

## Research question

Can a learned predictor discover a compact, task-dependent proof of identifiability,
acquire its missing premises using tools, and give calibrated answers at lower
evidence and compute cost than existing adaptive prediction methods?

Define a predictive frontier indexed by an evidence budget and an admissible risk,
rather than labelling a model as universally intelligent. Learn a proposal mechanism
for such certificates; validate separately against the available evidence.

## Contents

- [Hidden tree reconstruction](architecture/README.md) · [Sharp query costs and ambiguity](architecture/THEORY.md) · [Structural precedents](architecture/RELATED.md).
- [Passive learning of signed Boolean trees](passive/README.md) · [Exact-recovery sample bounds](passive/THEORY.md).
- [Unequal prices for inspecting model verdicts](certificates/README.md) · [Complexity threshold and proof of the cost curve](certificates/THEORY.md).

- [Archived model runs](multimodel/README.md) · [Pinned sources](multimodel/SOURCES.md) · [Diagnostic limits across repositories](drift/README.md).
- [Exact power of a random audit](audits/README.md) · [Targeted verification and optimal witnesses](audits/TARGETED.md).
- [Inferring unknown finite operations](operations/README.md) · [Symmetries and missing bridge queries](operations/THEORY.md).
- [Sparse recovery up to 4,096 features](wide/README.md) · [Conditions for exact recovery](wide/THEORY.md) · [Rare positives](wide/RARE.md).
- [Calibrated transfer without target labels](transport/README.md) · [Information and risk guarantees](transport/THEORY.md).
- [Adaptive binary tracking with a release test](anytime/README.md) · [Proof](anytime/THEORY.md) · [Prior work and sharp comparisons](PRIOR_ART.md).

- [Learning and replacing composite rules](programs/README.md) · [Tracking bounds and matching minimax order](programs/THEORY.md) · [Extracted programs](programs/readout.json).
- [Evidence selection in noisy graphs](dag/README.md) · [Three finite-graph theorems](dag/THEORY.md) · [Independent validation under three laws](dag/VALIDATION.md).
- [Fact retrieval with a small trained neural model](language/README.md) · [Language-model routing pilot](pilot/README.md).

- [Learning two hidden directions from sparse feedback](representation/README.md) · [Representation and tracking bounds](representation/THEORY.md) · [48-stream replication](representation/replication.json) · [Handwritten digit results](representation/digits.json).

- [Learning new correction rules from sparse audits](discovery/README.md) · [Discovery and tracking theorem](discovery/THEORY.md) · [Example learned rule](discovery/example.json).

- [Comparative activation under random audits](relative-gate/README.md) · [Sublinear tracking regret](relative-gate/THEORY.md) · [Sharp minimax waiting cost](relative-gate/MINIMAX.md).

- [Learned address recovery and selective risk](learned/README.md) with a frontier proof, independent synthetic replication and distribution shift test.

- [Mathematical foundation and proofs](THEORY.md)
- [Experimental findings and caveats](EXPERIMENTS.md)
- [Reproducible benchmark](benchmark.py), [unit tests](test_benchmark.py), [raw results](results.json)
- [Programme for genuine ML and LLM evaluation](ROADMAP.md)

## Checking the full project

Run the following commands from the project folder with Python 3.12, a C++17 compiler and make on Linux. The plotting dependency is optional. No paid API is required to check the recorded pilot.

    python -m pip install numpy==2.3.5 scipy==1.17.0 scikit-learn==1.8.0
    sh check.sh

The script builds the native tree recursion and runs 131 tests in separate suites. The full run is offline. The new [audit plot](audits/controle.svg) can be regenerated using Matplotlib with python audits/plot.py. Full experiments have their own reproduction commands in each subdirectory. To redraw the [risk figure](risque.svg), install Matplotlib and run the [figure script](figure.py) from the same folder.

## Reproducing the initial tree benchmark

Python 3.12, NumPy (version in results.json), no network, no paid model or API.

    python -m pip install numpy
    python -m unittest -v
    python benchmark.py --trials 500 --seed 20261230

The benchmark fixes the known problem structure, varies hidden worlds, and compares
equal oracle-call budgets. For the noisy setting the calibration and test worlds are
separate. It does not compare with a trained neural language model.

## Initial results

- Noiseless binary-tree routing: an explicit adaptive witness solves every instance
  in d+1 calls; any nonadaptive strategy with B queries has population accuracy
  at most 1/2 + min(1,B/2^d)/2 under the specified uniform world distribution.
- With d=9 and B=10, 500/500 test episodes solved by the witness method,
  versus 276/500 by exact one-step predictive information gain (EPIG).
- Noisy routing: a conservative estimated-noise witness provides a finite-sample
  conditional Bayesian safety statement under a well-specified independent bit-flip
  model. At depth 5 and a cap of 30 calls, 439/500 episodes produced certificates,
  of which 2 were wrong; mean calls 22.72. These are synthetic observations,
  not estimates of the hallucination rate of any commercial model.

## Novelty discipline

The underlying concepts connect with Bayesian decision theory, adaptive query
complexity, active learning, selective prediction and experiment design. The
elementary lemmas are not asserted as new to the literature. The newer finite-graph results and tracking bounds are candidates for independent mathematical and bibliographic review. The experiments do not establish general superiority on retrieval or reasoning tasks. See [the evidence map](ROADMAP.md).
