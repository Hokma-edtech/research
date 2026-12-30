# Programme of research

## Status on 30 December 2026

The original plan appears below for comparison with what was actually run. The early architecture was a proposal. These are the present outcomes.

| Question | Resolution in the project | Remaining boundary |
|---|---|---|
| Which parts of a hidden architecture are identifiable? | [Pair tables and adaptive triples](architecture/README.md) recover the function and count all consistent tree shapes. Exact nonadaptive complexity with a distinct three-symbol coefficient. | The reference condition can fail. Repeated inputs and arbitrary graphs are excluded. The finite adaptive gap remains open. |
| Can we infer wiring passively? | [Conditional means and chain peeling](passive/README.md) recover signed alternating trees under a product input law. | Rare bottom gates can require exponentially many observations. General dependent inputs are outside the proof. |
| What if each inspection has a different price? | [Fourteen exact price intervals](certificates/README.md), polynomial matching up to overlap two and NP-hardness at three. | Prices are hypothetical and ranks are historical. Hindsight optima are distinct from executable online policies. |
| Which grades must be inspected? | [Targeted audit](audits/TARGETED.md) classifies 44 fixed sets from 1,263 of 5,500 grades. A minimum evidence witness uses 1,013 grades on 241 problems. | These are historical decisions. A prospective study needs fresh tasks and actual costs for opening cases and inspecting grades. |
| What if the model's noise level and switch cap are unknown? | [Binary adaptive proof](anytime/THEORY.md) retains the leading minimax constant with a comparative release test. | Complete-past margin and independent audits. The corresponding sharp constant for general programs is unresolved. |
| Can operators be learned? | [Six operations without a catalogue](operations/README.md) and a criterion for transfer between disconnected components. | A two-level architecture and active access to chosen inputs are supplied. |
| Can the method scale? | [Sparse screen](wide/README.md) through 4,096 independent bits. [Rare-task follow-up](wide/RARE.md) attains 83.16% recall for five literals in an exploratory combination. | Quadratic pair search. Poor results for dense functions and six rare literals. Full program averaging is still exponential. |
| Can we dispense with new target labels? | [Transport under two historical laws](transport/README.md) and [optimal diagnostic information](transport/THEORY.md). | The joint mixture is essential. In [50 of 51 empirical matches](drift/README.md) at median resolution, adding grades rules out a mixture. |
| Can the rule family change? | [All finite programs over six tests](programs/README.md), full table, fresh controls and extracted programs checked on all inputs | The tests and branching operation are supplied. A unique causal graph need not be identifiable. |
| Can one adapt without knowing change times? | [Description-length and matching minimax bounds](programs/THEORY.md) under independent audits and a strong conditional margin | Exact computation scales exponentially with tests. General adversarial missingness is excluded. |
| What happens beyond trees? | [Finite DAG theory](dag/THEORY.md) handles overlapping witnesses, latent gates, heterogeneous costs, correlated reports, pair relaxations, truncated planning and mismatched laws | No guaranteed speedup in large graphs. Potential observations must be consistent across query orders. |
| Which mistakes in the graph matter? | Equality of affordable labelled marginals characterizes performance equivalence under the stated score conditions. A hidden-flip identity gives an impossibility result. | Arbitrary omissions cannot be diagnosed from unlabelled evidence alone. |
| How do planners compare? | [Independent circuit split](dag/README.md) with disjoint truth tables, changed depth and noise, exact Bellman, information gain, EC², random, learned and oracle controls | One fitted premise model. The learned ranker lost the main comparison to exact planning. No general improvement claim. |
| Can selective risk be validated after searching policies? | [196,608 fresh episodes](dag/VALIDATION.md) across three laws. Simultaneous risk control for the frozen menu. | This original validation uses representative labels in each environment. The new transfer experiment replaces this requirement under a joint mixture assumption. |
| Does this transfer to real observations? | [Digit decoding](programs/digit_probe.json), [real historical offset records](language/README.md) with simulated retrieval failures, a [48-task language-model pilot](pilot/README.md) and [11 historical model configurations](multimodel/README.md) | The full-pixel SVM wins on digits. Planning did not improve either source-selection pilot. The historical runs share issues. No prospective evaluation with new pinned checkpoints, uncontrolled search or measured service bills. |

## Literature and priority check

The [extended comparison](PRIOR_ART.md) identifies a direct precedent for the run-length code, a stochastic analogue of the leading constant and a sharp discrepancy multiplier for adaptive binary trees. The individual ingredients have close predecessors. This targeted review covers the following comparisons.

- [Nijssen (2008)](https://icml.cc/Conferences/2008/papers/455.pdf) already treats exact averaging over decision trees. [Adams and MacKay](https://arxiv.org/abs/0710.3742) handle online run lengths. [Koolen and de Rooij](https://arxiv.org/abs/0802.2015) analyze expert sequences. [Mourtada and Maillard](https://proceedings.mlr.press/v76/mourtada17a.html) address growing expert sets.
- Label budgets have an extensive [prediction literature](https://stoltz.perso.math.cnrs.fr/Publications/CBLS-LabelEff.pdf). Related problems include [noisy filtering in finite Markov chains](https://www.sciencedirect.com/science/article/pii/0304414996000609) and [partition weighting for changing bandits](https://arxiv.org/abs/2502.19325). Compare the proof's observation model, comparator and loss explicitly before asserting priority for the rate.
- The [graph note](dag/THEORY.md) compares stochastic Boolean evaluation, decision-region cutting, partially observable search, robustness and selective prediction. The [continuous-feature note](representation/README.md) gives precedents for the moment and local-search steps.

The most useful targets for independent review are the hard-cap binary equivalent with adaptive release, the finite information bound over affordable diagnostic trees and the recognition of operation symmetries. Their priority has not been established. A rigorous deployment study would need independent labelled tasks across new domains, real tool failures and costs, a fixed version of each comparator and time-separated train, calibration and test periods.

## Original technical target and evaluation plan

The opportunity is a predictor that changes the evidence it acquires rather
than simply spending more inference tokens on the same evidence. Start from
settings in which the experiment and its result can be independently verified.

### Proposed architecture (not implemented as a neural network yet)

1. **Hypothesis proposer:** a learned sequence or graph model predicts a
   distribution over candidate answer-relevant structures: dependency DAGs,
   programs, or claims and sources.
2. **Certificate proposer:** produces candidate sets of premises whose joint
   truth implies a target answer, and indicates which premises remain uncertain.
3. **Evidence planner:** selects the next permitted, unit-cost/cost-aware
   experiment by estimated eventual certificate attainability rather than only
   immediate entropy reduction.
4. **Evidence updater:** uses independent tool outputs to update the hypothesis
   and certificate state. It can reject the learned structure if contradicted.
5. **Verifier & abstention:** verifies the premises and implication, includes
   a calibrated allowance for omitted hypotheses/source errors, and returns
   the answer or abstains.

Learning objective for a policy pi, with observed target Y, is to minimize

    E[ c(H_tau) + lambda 1{answered and wrong}
                + gamma 1{abstained} ]

subject to an explicit risk and budget constraint. Costs include separate
measures of tool calls, tokens, wall-clock and monetary expenditure. The
constrained objective and Pareto frontier are essential; the reward alone
cannot ensure low error. Train using independent ground truth, not a model's
self-reported confidence. This is a candidate design, not an established
alternative to transformers.

## Phase I — theory & exact evaluation

- [x] Specify frontier, identifiability obstruction, adaptive separation,
  robust certificate with calibrated noise and transfer under posterior mismatch.
- [x] Reproduce synthetic tree results with actual exact predictive entropy
  baseline and nonadaptive baselines; verify small worlds exhaustively.
- [x] Addressed in the finite setting. Generalize beyond trees with a DAG containing overlapping witnesses, latent gates,
  costly alternative evidence, and correlated errors. Derive lower and upper
  bounds for the optimal certificate-search policy. Seek conditions enabling
  approximate planning with sublinear search or a provable approximation ratio.
- [x] Addressed through performance equivalence and counterexamples. Investigate identifiability of the learned structure (missing nodes,
  sources, wrong causal dependencies). Construct realistic counterexamples and
  a theorem controlling answer risk despite misspecification.
- [x] Completed on the finite circuit study. Compare full Bayes planning where feasible and strong decision-region
  or adaptive-submodular acquisition algorithms. EPIG alone is insufficient.

## Phase II — ML experiment with learned structure

Generate training and testing instances from randomized executable DAGs, with
disjoint graph structures and depth splits. During training, a graph model or
small transformer can observe labelled traces; at test time the graph is
partially hidden and no ground-truth target answer is accessible through
the tool directly. Learn both premise likelihoods and action rankings.

Compare:
- passive model with matched parameter budget;
- same learned model + random evidence, exact/approximate predictive entropy;
- same model + lookahead planner, learned certificate planner, and ablations;
- strongest implementable active-learning/decision-region policy and oracle
  graph planner as a ceiling.

Pre-register seeds, train/calibration/test splits, data generation and evaluation
scripts. Test shifted depth, topology, priors and noise level; expose unanswerable
tasks and omitted-hypothesis failures. Evaluate forced accuracy, Brier/log loss,
risk-coverage curves, number of evidence calls, actual runtime and total compute.
Use paired confidence intervals across shared test worlds and multiple seeds.

**Gate before making a research claim:** improve the risk-cost Pareto frontier
against the strongest relevant baseline on held-out task structures, not only
the oracle tree benchmark. Negative results will be retained.

## Phase III — frontier LLM research relevance

Use an independently labelled set of multi-hop questions and constrained tool
queries to compare the *same* LLM with and without the evidence planner.
Potential evaluation directions include BrowseComp-style tasks, fact questions
with deliberately missing evidence, and executable code/debugging tasks.
Prevent training leakage and direct exposure of answer labels. When available,
measure actual token usage and latency as well as tool calls. Include LLMs'
strongest native search and reasoning policies, not only naive prompting.
Do not present a synthetic tree performance figure as an LLM benchmark.

## Related directions (initial literature, not exhaustive)

- Kalai, Nachum, Vempala, Zhang, *Why Language Models Hallucinate* (2025):
  https://openai.com/index/why-language-models-hallucinate/
- Wei et al., *BrowseComp: A Simple Yet Challenging Benchmark for Browsing
  Agents* (2025): https://openai.com/index/browsecomp/
- Bickford Smith et al., *Prediction-Oriented Bayesian Active Learning*
  (AISTATS 2023): https://proceedings.mlr.press/v206/bickfordsmith23a.html
- Golovin, Krause, Ray, *Near-Optimal Bayesian Active Learning with Noisy
  Observations* (2010): https://arxiv.org/abs/1010.3091
- Geifman, El-Yaniv, *Selective Classification for Deep Neural Networks*
  (NeurIPS 2017): https://arxiv.org/abs/1705.08500

The literature already addresses goal-directed acquisition, strong
adaptive evidence policies and abstention. Our proposed research focus is
their integration through *learned, explicitly verifiable predictive
certificates under model mismatch*, measured at matched resource budgets.
A comprehensive prior-art search is required before claiming novelty.
