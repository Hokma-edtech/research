# Can better source selection improve a model that already learned the plan?

[Fixed protocol](PROTOCOL.md) · [Results](results.json) · [Post hoc integrity test](integrity.json)

**A controlled four-lookup task using real offset records and simulated outages.** Replacing the tiny neural agent's own route with the exact best route gave **no detectable improvement** in correct answers backed by complete evidence. The trained agent already matched 99.61% of the planner's decisions. This is a test of a five-token structured policy. No pretrained language model, commercial service or external inference engine was used.

## A question with four supporting facts

Consider the question “At 12:00 UTC on January 15 and July 15 in 2024, did the two UTC offsets for Côte d’Ivoire agree?” A name resolves to a region code, then to its zone identifier. Two further lookups retrieve the offsets in minutes. Nothing returns the comparison label. We ask both whether the offsets are equal and whether they differ.

[The snapshot](facts.json) contains the 216 region codes with exactly one row in the public-domain IANA tzdb 2026c zone.tab file. This convention makes each lookup unambiguous within these tables. It does not establish any broader claim about geography. See [IANA's data description](https://data.iana.org/time-zones/tzdb-2026c/tz-link.html). Each row stores name, code, zone and January–July minute pairs in the year order given in the file. [The extractor](facts.py) compared Python ZoneInfo with the operating system localtime implementation on **3,888 timestamps**. Both read the same zone files. This detects some conversion errors but cannot detect a shared database error.

The 96 training, 24 development and 96 test regions are disjoint. The year sets are also disjoint. The test has 96 × 4 = 384 ordinary region-year cases, or 768 questions including complements. Each region also has an omission case in which both July sources fail. See the [protocol committed before test execution](https://github.com/Hokma-edtech/research/commit/37833c486ee0111283241c0543f9c474362cd279).

## Plans and training

The two required name and zone lookups cost one each. Each date has a standard source S costing one and a premium source P costing two. Each date permits one attempt. The total budget is five. The protocol permits SS, SP and PS. The four displayed success percentages are independent discrete uniforms on 10–95 for S and 55–99 for P. A premium source can be worse. The four Bernoulli draws are independent conditional on these probabilities and are shared between all policies. All successful readings come from the same underlying database. The harness stops on the first failure and enforces abstention. A model never receives the future outcomes.

For a route $(i,j)$ the probability of acquiring both dates is $p_{Jan,i}p_{Jul,j}$. Maximizing this product over the three feasible routes is exactly optimal for complete evidence under the stated independence model. The result need not maximize reader accuracy when the reader can react differently to different routes. The greedy policy chooses by success probability per unit cost in calendar order. The random policy is uniform over feasible routes. The cheap policy always uses SS.

[The native agent](model.py) is a feedforward neural network with 4,133 learned parameters, hidden layers of 64 and 48 tanh units and a legal-token mask. Its possible outputs are SS, SP, PS, NO and YES. It reads a structured 11-number context encoding phase, comparison wording, previous action, four displayed percentages and two numerical readings. Only the phase-relevant numbers are visible. Name, zone, code and year are omitted from this neural input. The harness performs the first two lookups deterministically. This isolates the routing and reading decisions from natural-language understanding.

Each of three models learned from 8,448 supervised examples. Each training region-year and wording contributes eight imitated planning decisions and three reading demonstrations, one per route. Training uses 3,500 Adam steps with minibatches of 128. No development-based tuning was performed. In the planned condition the planner replaces the route token, and the same frozen model reads the resulting evidence. The generator seeds for training examples, development and test are 697112, 3507 and 3508. Training seeds and the bootstrap were specified in the protocol.

## Paired findings

| Policy | Correct and supported | Expected coverage from displayed probabilities | Mean calls | Mean cost |
|---|---:|---:|---:|---:|
| Learned native agent | 49.87% | 52.2854% | 3.730 | 4.527 |
| Exact planner | 49.74% | 52.2864% | 3.729 | 4.526 |
| Greedy | 42.45% | 44.6630% | 3.719 | 4.203 |
| Random | 33.59% | 36.5379% | 3.609 | 4.104 |
| Standard only | 24.22% | 27.7866% | 3.521 | 3.521 |

The paired difference, planned minus native, was **−0.13 percentage point**, with a 95% region bootstrap interval of **[−0.56, +0.17]**. Averaging over training seeds before resampling keeps complementary wordings and years for one region together. This descriptive interval conditions on these three fits and this availability sample. It does not quantify independent training-run or unseen-domain uncertainty. A slight reversal between population coverage conditional on the displayed probabilities and realized coverage is possible.

All released answers happened to be correct. Thus observed coverage equals the correct-and-supported column, matching a perfect arithmetic reader at these same routes. No answer was released for the omission cases. This was enforced by the harness. The controls below expose the limits of this result.

### Controls on the reader

With both genuine offsets supplied, the learned reader obtained 100% accuracy and always gave complementary responses to complementary questions. Replacing both readings with zero yielded 71.35% accuracy against the original labels because many regions have equal offsets. Reassigning July to the next held-out region and scoring against the **new comparison** lowered accuracy to 69.97%. On comparisons whose truth flipped, the prediction flipped only 67.76% of the time. The network learned a restricted numerical pattern. Equality outside the observed range of seasonal changes is unreliable.

### Follow-up after observing the primary result

[The stress test](integrity.py) uses a different target from the preceding control. The requested region stays fixed, and a misrouted July record is an error in the evidence. All calls succeed. For region index $i$, substitute the next region's July value in year index $i$ modulo four. Exactly one quarter of records are misrouted. All queries use SS, with no additional lookup for the returned metadata.

| Response rule | Coverage | Error among released answers |
|---|---:|---:|
| Neural reader alone | 100% | 13.93% |
| Exact comparison alone | 100% | 18.23% |
| Require reader and calculation to agree | 92.49% | 13.33% |
| Also require the returned zone key to agree, truthful keys | 75.00% | 0% |
| Same check when the source mislabels its key | 92.49% | 13.33% |

The arithmetic rule correctly compares the supplied numbers even when those numbers refer to the wrong region. The neural reader sometimes ignores a large discrepancy and accidentally scores better. Verifying the source key detects the injected fault only when that key remains truthful. Establishing source integrity is a separate assumption.

## Reproduction and external model interface

Python 3.12 and NumPy 2.3.5 suffice for the bundled snapshot. Run in this directory. Only regenerating the snapshot requires Linux with tzdb 2026c in /usr/share/zoneinfo.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B study.py
python -B integrity.py
python -B -W error -m unittest -v
```

The run records wall-clock training and evaluation times. Evaluation timing covers routing, archive calls and reading, excluding the two initial in-memory lookups and auxiliary checks. Times vary. No external token usage is inferred from local operations.

An optional local adapter can be run with `python -B study.py --engine /absolute/path/to/adapter`. The executable must read one JSON request per line, reset model context per request, use a fixed model and deterministic decoding, and flush one JSON reply per line. A request contains the task instruction, stage, region identifiers, year, comparison word, four availability percentages and legal choices. At answer time it also contains the chosen route and two retrieved offsets. No target label appears. A valid reply is `{"token":"SP","input_tokens":112,"output_tokens":1}`. Token counts are optional and should only be provided when observed. The harness records usage including controls in external_results.json. The interface was tested with a mock process only. An adapter must not read the gold snapshot or use a previous conversation.

A full language-model study would need natural, independently annotated questions such as [HotpotQA](https://hotpotqa.github.io/), controlled retrieval and a native tool-use comparator such as [ReAct](https://arxiv.org/abs/2210.03629). In particular, open-ended search, source selection learned from real outages, tokenizer costs and model-specific leakage remain untested here.
