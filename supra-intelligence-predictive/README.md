# Supra-Intelligence Prédictive / Predictive Identifiability

**Research programme — Idriss Olivier Bado / HOKMA Research — 2026-12-30.**
Working title: *Budgeted Predictive Identifiability with Adaptive Evidence Certificates* (BPI).
The project contains mathematical notes, reproducible simulations of evidence acquisition, monitoring and representation learning, and an offline test on handwritten digits. Evaluation on real language models and a full novelty review remain open.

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

- [Learning two hidden directions from sparse feedback](representation/README.md) · [Representation and tracking bounds](representation/THEORY.md) · [48-stream replication](representation/replication.json) · [Handwritten digit results](representation/digits.json).

- [Learning new correction rules from sparse audits](discovery/README.md) · [Discovery and tracking theorem](discovery/THEORY.md) · [Example learned rule](discovery/example.json).

- [Comparative activation under random audits](relative-gate/README.md) · [Sublinear tracking regret](relative-gate/THEORY.md) · [Sharp minimax waiting cost](relative-gate/MINIMAX.md).

- [Learned address recovery and selective risk](learned/README.md) with a frontier proof, independent synthetic replication and distribution shift test.

- [Mathematical foundation and proofs](THEORY.md)
- [Experimental findings and caveats](EXPERIMENTS.md)
- [Reproducible benchmark](benchmark.py), [unit tests](test_benchmark.py), [raw results](results.json)
- [Programme for genuine ML and LLM evaluation](ROADMAP.md)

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
elementary lemmas are not asserted as new to the literature. A publishable contribution
would require a nontrivial general certificate-search theorem and empirical
improvement on tasks with learned, imperfect predictive structure. See ROADMAP.md.
