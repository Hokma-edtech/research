# Can an audit rule transfer to real language-model runs?

[Design](DESIGN.md) · [Primary sources](SOURCES.md) · [Retention scores](metrics.json) · [Finite audit](audit.json) · [Paired routing](pairs.json)

**We applied the same decision rules to 5,500 existing agent runs covering 11 model configurations on the same 500 issues.** At matched coverage of 50.4%, the project's tree mixture reduced mean benchmark failure from 28.61% for uniform retention to 21.86%. Simply retaining the least expensive attempts did better at 18.07%. A second test of switching between models also favored a simpler baseline. Results concern postprocessing of historical runs. No model was queried, retrained or charged for this analysis.

## What the observations mean

The [SWE-bench registry](https://github.com/SWE-bench/experiments) lists agent submissions and their repositories. We identified eleven Verified entries dated 20260217 using mini-SWE-agent 2.0.0 with one reported attempt per task. They cover seven organizations. We recovered the three per-issue numerical tables from each pinned submission. Matching was exact on the 500 identifiers. The [manifest](sources.json) gives every revision and blob identifier. No patch, prompt, model rationale or individual execution log is needed to run the study.

The [official leaderboard](https://www.swebench.com/) describes the common agent setting. Different submissions can still use different model settings, limits and pricing. The labels are historical test-suite verdicts. [OpenAI's benchmark audit](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/) documents contamination and grading problems. A failed benchmark verdict is not necessarily an incorrect patch or a hallucination. A passing verdict need not imply a correct solution outside the tests. This study does not rank current commercial products.

## Experiment 1 · Which completed runs should be accepted?

For each model, hold out one of the 12 source repositories at a time. Build six predicates from whether the number of calls and reported cost exceed their respective training quartiles. Use the [program mixture](../programs/THEORY.md) trained on the other repositories, with no restarts, a learning rate of 1.5 and two used labels. Its score is the mass on success divided by the combined mass on the two used labels. The other fourteen possible labels retain the original prior. The resulting score is used for ranking only. The strong low-noise assumption of the program theorem has not been established for this benchmark.

Within each held-out repository retain the highest scores, rounding target counts upwards. The retained counts per model are 129, 252, 380 and 500. Uniform retention is evaluated by its exact expectation at the same counts. The label-free controls favor fewer calls, lower reported cost, or a smaller mean of the two within-repository ranks. Logistic regression uses the same two measurements transformed by log(1+x). A privileged oracle sees the target grades. All methods use the same original attempts. No one saves inference costs by rejecting a completed attempt.

| Mean failure among retained runs | 129 | 252 | 380 | 500 |
|---|---:|---:|---:|---:|
| Uniform within repository | 28.88% | 28.61% | 28.78% | 28.67% |
| Program mixture | 21.35% | 21.86% | 24.57% | 28.67% |
| Fewer calls | 15.15% | 19.41% | 23.88% | 28.67% |
| Lower cost | 13.39% | 18.07% | 22.89% | 28.67% |
| Mean rank | 13.32% | 18.87% | 23.30% | 28.67% |
| Logistic | 14.09% | 18.94% | 23.25% | 28.67% |
| Oracle | 0.92% | 1.55% | 8.61% | 28.67% |

At 252 retained runs the mixture beats uniform retention on 10 of the 11 configurations, a mean improvement of 6.75 percentage points. It records 606 failures among 2,772 retained runs. The cost rule records 501. The repository with the most observations contributes 231 of 500 issues. Two Gemini records have reported zero cost. They are kept as published. The association between time spent on a problem and difficulty may explain some of the signal. Decreasing spending on an individual attempt has not been shown to improve it.

| Model in the archive | Full failure | Uniform at 252 | Program at 252 | Low cost at 252 |
|---|---:|---:|---:|---:|
| Claude 4.5 Haiku high | 33.40% | 33.31% | 24.21% | 18.65% |
| Claude 4.5 Opus high | 23.20% | 23.14% | 16.27% | 9.92% |
| Claude 4.5 Sonnet high | 28.60% | 28.53% | 19.44% | 17.06% |
| Claude 4.6 Opus | 24.40% | 24.34% | 20.63% | 15.08% |
| DeepSeek V3.2 high | 30.00% | 29.94% | 21.43% | 16.67% |
| Gemini 3 Flash high | 24.20% | 24.15% | 25.00% | 17.06% |
| GLM 5 high | 27.20% | 27.16% | 18.25% | 18.25% |
| GPT 5.2 high | 27.20% | 27.12% | 21.43% | 19.44% |
| GPT 5 mini | 43.80% | 43.73% | 32.94% | 33.33% |
| Kimi K2.5 high | 29.20% | 29.16% | 23.81% | 19.84% |
| MiniMax M2.5 high | 24.20% | 24.16% | 17.06% | 13.49% |

The [fold file](folds.json) contains matched counts by repository. These are finite-table contrasts. There is no independence assumption across models, repeated issues or cross-validation folds. The same 500 issues recur across all eleven columns.

## Experiment 2 · Can 125 random audits validate the selector?

Freeze the **label-free** mean-rank rule separately for each model, now ranking the entire batch without repository quotas. Each model offers fixed acceptance sets of 125, 250, 375 and 500. Select 125 issue IDs uniformly without replacement and inspect all eleven grades on each selected issue. This represents 1,375 grade observations, shared across the candidate sets. The audit is a retrospective replay of withholding public labels, using the prespecified seed. The proof below describes a fresh uniform random audit, conditional on those 44 fixed sets.

For a given candidate let $N$ be the number accepted, $K$ the unknown number of failures among those accepted, $n$ the number of accepted IDs audited and $k$ their observed failures. Conditional on $n$, the audited accepted subset is uniform. Consequently $k$ has the hypergeometric distribution with parameters $(N,K,n)$. Define

$$
U=\max\{j\in\{k,\ldots,N-n+k\}:\Pr_{N,j,n}(X\le k)\ge0.05/44\}.
$$

The lower-tail probability is nonincreasing in the hypothesized failure count by coupling the populations with nested failure sets. If $U<K$, the true count's lower-tail probability at the observed outcome is below $0.05/44$, an event with probability at most that level by discreteness of the cumulative distribution. A union bound controls all 44 risks $K/N$ simultaneously with at least 95% probability over auditing. No independence between the sets or model columns is needed. For zero inspected acceptances the limit is one. The same bounds may be used for both 10% and 20% targets.

**At the 10% ceiling no candidate passed**, although four candidates happen to have actual failure at most 10% in the complete table. At 20%, one qualified. For Claude 4.5 Opus high the rule retained 125 attempts, of which 29 were audited with zero failures. Its simultaneous upper limit was 22/125 = 17.6%. The full table reveals 9/125 = 7.2% failures. This illustrates the cost of validating a large menu on a limited audit budget. See [all 44 checks](audit.json). The result concerns a finite historical population. It does not certify future generations or the learned selectors from Experiment 1. Retrospective public-data access cannot substitute for a prospectively concealed random draw.

## Experiment 3 · Which attempts merit a second model?

After the first study, we explored all 110 ordered pairs $(A,B)$. Start with A on every issue. Assign 252 issues to B, rounding up within each held-out repository. When assigned, always use B's recorded outcome. This models an independent replacement with no access to A's text. The policy sees only A's cost and call count on the target repository. B's measurements and both test grades are hidden until scoring. The paired program learns four outcomes on the other eleven repositories, coded $2Y_A+Y_B$ with $Y=1$ on resolution. It ranks by

$$
\Pr(Y_A=0,Y_B=1\mid X_A)-\Pr(Y_A=1,Y_B=0\mid X_A)
$$

estimated by normalized program masses. This difference equals the expected resolution increment from switching. A failure score alone misses cases where both attempts fail. The logistic comparison subtracts two logistic estimates using the same input. Costs include the entire first run even when its result is discarded. All replacement policies use 752 historical attempts per pair, but actual call counts and reported prices differ. Prices are archived estimates, not current pricing.

| Policy averaged over ordered pairs | Resolution | Calls per issue | Reported USD per issue |
|---|---:|---:|---:|
| Use A alone | 71.33% | 51.28 | 0.398 |
| Uniform replacement | 71.33% | 77.10 | 0.598 |
| Replace expensive A attempts | 71.34% | 81.99 | 0.660 |
| Replace high-call A attempts | 71.37% | 81.85 | 0.654 |
| Replace high mean ranks | 71.31% | 81.98 | 0.658 |
| Paired program | 72.09% | 77.44 | 0.608 |
| Paired logistic | 72.27% | 78.19 | 0.618 |
| Replacement oracle | 78.59% | 76.84 | 0.597 |
| Choose one model from training repositories | 74.20% | 48.63 | 0.460 |

The paired program beats random assignment in 77 of 110 orderings, improving the mean by 0.76 percentage point. Uniform replacement has the same average resolution as using A alone because every ordered pair has its reverse. A further [simpler feasible control](single.py) chooses just one member of each pair by resolution on the training repositories with reported cost breaking ties. It beats both learned replacement strategies in average resolution while spending less. The hypothesis that learned switching improves this frontier is unsupported. A distinct hindsight control selecting the better overall model per pair achieved 74.39%. The 110 orderings are highly dependent. See [per-pair results](pairs.json) and [the single-model control](single.json).

## Reproduction

Use the [full project](../README.md) and its dependencies. To replay locally from this directory run

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    make -C ../programs forest.so
    python -B replay_agents.py
    python -B pair_route.py
    python -B single.py
    python -B -W error -m unittest -v

Each of [batch1](batch1.json), [batch2](batch2.json) and [batch3](batch3.json) stores arrays keyed by model in [sorted issue order](ids.txt). Rows contain [resolved, calls, cost] with resolution encoded as 0 or 1. The loader verifies all published aggregate success rates, call counts and costs. The [optional online check](verify_sources.py) verifies the pinned Git blob identifiers and compares each score with the local snapshot. It requires internet access to raw.githubusercontent.com. Data were accessed via the GitHub connector. The optional direct-download path was not used to run these experiments. The study never runs code from benchmark submissions.
