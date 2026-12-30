# Does a separate planner help a language model choose reliable sources?

[Protocol](PROTOCOL.md) · [Rates](rates.jsonl) · [Evidence](evidence.jsonl) · [Recorded decisions](choices.json) · [Results](results.json)

**The model matched the exact allocation on all 48 questions under both instructions.** Its reader also compared every fully supplied record correctly. Adding exact planning had zero observed advantage. This small task reached a ceiling, so it cannot establish the benefit of adding a planner in more difficult settings.

## Design

The [protocol commit](https://github.com/Hokma-edtech/research/commit/45935e8a0efacdd66a73404672962c95f9f737bc) preceded collection. This is an exploratory extension to the [local neural experiment](../language/README.md). The two experiments use the same held-out regions and different tasks. There is no independent replication on a new domain.

Three fresh language-model contexts used the session's inherited Codex model, described in the session as GPT-6. No previous conversation was provided to these contexts. There was one batch per role. The model was not called through a pinned API snapshot. Role separation and resource restrictions were specified by instruction. They were not enforced by a separate sandbox or audited with independent tool logs.

For each task the harness resolves two names to two codes and two zone identifiers using the [frozen IANA snapshot](../language/facts.json). A successful query returns four UTC offsets at 12:00 UTC on January 15 and July 15 of the sampled year. Which region has the larger absolute seasonal difference, or are the differences equal? Two standard and two premium requests are booked. Both deliver identical facts on success. The lookup costs and failure probabilities are simulated. Each route uses eight lookups and ten cost units, including the four fixed name and zone resolutions. These are conceptual costs, with no separate paid service involved.

For condition $z\in\{A,B\}$ and allocation $r$ let $p_{i,z}(r)$ be the displayed probability of obtaining record $i$. Each task has one shared hidden condition with equal prior odds. Conditional independence gives the success probability

$$C(r)=\tfrac12\prod_{i=1}^4 p_{i,A}(r)+\tfrac12\prod_{i=1}^4 p_{i,B}(r).$$

The exact method maximizes this quantity over six choices. The independence baseline maximizes the product of the four marginal success probabilities. All agents are evaluated under the same shared-condition law. For row $j$, the supported correctness score is $C_j(r_j)$ times the indicator of a correct reading. We average these values across rows, integrating out archive failures. Missing any reading forces abstention. The figures are expectations, not counts of successful external requests.

| Allocation policy | Optimal decisions | Expected supported correct |
|---|---:|---:|
| Model instructed to reason without a calculator | 48/48 | 20.5552% |
| Model allowed local computation | 48/48 | 20.5552% |
| Exact joint planner | 48/48 | 20.5552% |
| Ignore shared conditions | 40/48 | 20.3063% |

Ignoring dependence lost about 0.25 percentage point in this batch. The principal comparison, exact minus unaided, is zero. With perfect reading on this sample, evidence availability alone limits expected supported accuracy. There is no measurement here of spontaneous abstention, free-form retrieval, end-to-end web navigation or support for claims about a provider.

## Task instructions and replay

Both planners received the same 48 numbered rate rows. The four entries in each row correspond to the first January and July readings and then the second January and July readings. Each entry lists standard and premium percentages under A and then under B. They were told that the single shared condition was equally likely to be A or B, the successes were independent conditional on that condition, and the goal was to maximize all four succeeding. They returned one two-index token per row in input order. The unaided role was instructed to read the supplied file once with no additional computation tools. The tool role was permitted local Python on its assigned input. Neither was given the comparison labels.

The reader received only the ordered evidence rows and the instruction to compare absolute January–July differences and answer F, S or E for first greater, second greater or equal. It was asked to use only one read and no calculator. It had no knowledge of which routes were chosen. Its complete-record output is reused identically whenever all four records are available. This factorization holds because only the probabilities of retrieval differ by archive.

From this directory run the following commands to regenerate the inputs, score the saved choices and check the calculation.

    python -B prepare.py
    python -B score.py
    python -B -W error -m unittest -v

The saved choices make the scoring reproducible. New language-model generations can differ. The two planning outputs coincide. They are not independent statistical replicates. No service billing, model latency, hidden reasoning, API token counts or tool-use traces were collected.
