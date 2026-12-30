# Programme of research

## Technical target: evidence efficiency for reliable reasoning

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
- [ ] Generalize beyond trees: DAG with overlapping witnesses, latent gates,
  costly alternative evidence, and correlated errors. Derive lower and upper
  bounds for the optimal certificate-search policy. Seek conditions enabling
  approximate planning with sublinear search or a provable approximation ratio.
- [ ] Investigate identifiability of the learned structure (missing nodes,
  sources, wrong causal dependencies). Construct realistic counterexamples and
  a theorem controlling answer risk despite misspecification.
- [ ] Compare full Bayes planning where feasible and strong decision-region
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
