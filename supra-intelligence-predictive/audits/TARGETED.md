# Which verdict should an auditor inspect next?

[Uniform audit](README.md) · [Scheduler](shared.py) · [Replay](shared.json) · [Lower bound](certificate.py) · [Integer witness](certificate.json)

## Main observation

On the same 5,500 archived attempts, the adaptive schedule determines all 44 threshold decisions from **1,263 individual grades on 372 different issues**. Four sets meet the ceiling of 10% historical failures. The other forty violate it. The earlier random audit of 125 shared IDs used 1,375 grades and certified no pass. The two designs differ in how many distinct issues must be opened. If all models must be graded together, this schedule is expensive.

This exploratory analysis followed inspection of the earlier comparisons. It measures the cost to certify fixed historical outcomes if grades were hidden. No API call was made. No statistical conclusion about unseen attempts is implied. The decisions hold for every assignment of the grades left unseen in this replay.

## Algorithm and certificate

Keep the original [mean-rank ordering and tie rule](../multimodel/replay_agents.py) within each model, using only calls and reported cost. For each prefix size $n=125,250,375,500$ in order, decide all 11 models, reusing earlier observations. In a round visit each undecided model once, in the manifest order. Query one ungraded attempt in the current prefix. Let $h=\lfloor n/10\rfloor$.

- Pass once at least $n-h$ successes are known.
- Fail once at least $h+1$ failures are known.
- Otherwise the remaining attempts can be filled with either all successes or all failures to change the answer. Continue querying.

There is no probability threshold in this stopping rule. The two witness counts are necessary and sufficient without assumptions linking ungraded cells. The order of inspection can depend arbitrarily on previous results.

For issue $j$, let $d_j$ be its mean zero-based position across the eleven orderings divided by 500. With $F_j$ failures in $A_j$ grades already inspected on the issue, choose the eligible issue maximizing

$$
    \frac{d_j+F_j}{1+A_j}.
$$

Break ties by the index in [ids.txt](../multimodel/ids.txt). The score is a heuristic for finding additional failures. It cannot override a required witness count. All 5,500 call and cost records must already be available. The method only economizes on grading.

| Method for all 44 decisions | Grades inspected | Distinct issues |
|---|---:|---:|
| Complete archive | 5,500 | 500 |
| Within each model, low rank first | 3,090 | 451 |
| Within each model, high rank first | 2,204 | 497 |
| Mean rank across models, without feedback | 1,888 | 499 |
| Mean rank updated with inspected failures | **1,263** | **372** |
| Minimum conclusive evidence in hindsight | 1,013 | 241 |

The within-model policies scan the current prefix from the indicated end and skip already queried cells. See [individual counts](targeted.json). The feedback schedule uses 747, 952, 1,101 and 1,263 grades cumulatively after each of the four stages. Across 100 random model visit orders, with the same fixed data and unchanged formula, the total ranged from 1,191 to 1,262, median 1,205. Those permutations measure sensitivity to order and share all outcomes. A twelve-setting exploratory sweep is included in the [archive](shared.json). The table uses the initial formula, without selecting its best variant.

At a cost of one per grade and $c$ per distinct issue, matching the uniform design's expenditure requires $1263+372c\le1375+125c$, or $c\le112/247$. A limit of exactly 125 distinct issues makes a complete zero-error audit impossible here.

## Minimum sufficient evidence after seeing the full table

**Grade count for any nested menu.** Within one model, take the maximum required number of successes over passing sets and the maximum required number of failures over failing sets. An empty maximum is zero. Their sum is the minimum number of individual grades in a decisive certificate. Necessity follows since an inspected grade has just one sign. For sufficiency, visit the prefixes in order, adding just enough actual successes or failures to meet each requirement. Earlier witnesses persist because the sets are nested. The two types of evidence never conflict. Sum over models since each grade belongs to one model. Here four passing prefixes require 113 successes each and each model requires 51 failures, giving $4(113)+11(51)=1013$.

**Distinct issues.** For each required decision $r$ form the set $W_r$ of issue IDs in its prefix having the required sign, with demand $b_r$. A set $U$ of opened IDs can certify all decisions if and only if $|U\cap W_r|\ge b_r$ for every row. An integer program supplies a feasible set of 241 IDs. The following proof of minimality uses only integer arithmetic.

Take the seven rows listed in [the witness](certificate.json) and let $m_j$ count how many of their witness sets contain issue $j$. Their total demand is 542. Each open ID can supply one unit plus any overlaps. Consequently

$$
542\le\sum_{j\in U}m_j\le |U|+\sum_j(m_j-1)_+=|U|+301 .
$$

Thus at least 241 IDs are necessary. The [verifier](certificate.py) checks every inequality for the stored IDs, recomputes the seven-row bound, and constructs a 1,013-grade certificate using only those IDs. It does not trust an optimizer status for optimality. The feasibility and lower-bound checks are retrospective and make use of the grades themselves. No algorithm is promised these hindsight costs on an unseen table. Indeed an adversary can hold each 500-attempt decision unresolved through 499 grades by returning exactly 50 failures and 449 successes before the last grade. Hence worst-case exact auditing without structural assumptions can still require all 5,500 grades.

## Run locally

Use the project dependencies and build the program library as in [check.sh](../check.sh) before running these commands inside this directory.

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    python -B targeted.py
    python -B shared.py
    python -B certificate.py
    python -B -W error -m unittest -v

The stored witness uses zero-based positions in the sorted issue list. Regenerating it can select another optimum. Tests also fill every uninspected cell with success and then with failure, and exhaust small populations to check the nested-set formula.
