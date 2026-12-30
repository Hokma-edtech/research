# How the overlap of useful verdicts changes verification cost

[Study](README.md) · [Original finite audit](../audits/TARGETED.md)

## 1. Evidence as a matching problem

Consider a fixed binary table with models $i$ and issues $j$. A cell is a verdict. For each model we need to decide several failure thresholds on a nested sequence of issue sets. The certificate must determine all decisions under **every** completion of the uninspected cells. Write $g_{ij}\ge0$ for the price of a cell, $c_j\ge0$ for the price of opening issue $j$ once, and $X$ for the cells inspected. The evidence cost is

$$
 C(X)=\sum_{(i,j)\in X}g_{ij}+\sum_{j:\,\exists i\ (i,j)\in X}c_j .
$$

The minimum is a hindsight benchmark. An auditor choosing new questions without knowing their answers faces a different problem.

A passing decision on $n$ cases with failure allowance $h<n$ needs $n-h$ inspected successes. A failing one needs $h+1$ inspected failures. All other verdicts can be changed adversarially. Index these requirements by $r$ with witness cells $W_r$ and demand $b_r$. The exact criterion is $|X\cap W_r|\ge b_r$ for each $r$. A cell is useful if it belongs to at least one $W_r$. Define the **overlap** $D$ as the largest number of useful cells in any one issue. The case $D=0$ is trivial.

Group requirements by model and required sign. Inside a group the $W_r$ are nested. Make $B=\max_r b_r$ slots in the group. Slot $k$ can be filled by any cell in the earliest set whose demand reaches at least $k$. Slots must be filled by distinct cells. Meeting all requirements is equivalent to filling all slots. Indeed, assign the slots in order. Each eligible set has at least $k$ inspected cells when assigning slot $k$, and at most $k-1$ are already assigned. Conversely the first $b_r$ assignments belong to $W_r$. As groups have disjoint cell sets the assignments combine. Every feasible solution can thus be reduced to exactly $\sum B$ grades without increasing cost, even with unequal prices.

## 2. A polynomial case, a hardness threshold and a parameter

**Proposition.** With nonnegative rational prices and nested decisions, the optimum is computable in polynomial time for $D\le2$. For $D\le3$ the budget decision problem is NP-complete even at unit prices, a 10% failure ceiling and two prefix sizes per model. More generally, if $k$ issues each have more than two useful cells, an exact algorithm takes $2^k$ times a polynomial in input length.

**Proof.** When $D\le2$, give every useful issue two vertices, one for each useful cell, adding a dummy vertex if necessary. Join the pair by an edge of cost $-c_j$. Join each slot to its eligible cell vertices at their grade costs. Find a minimum-weight general graph matching saturating all slots. A feasible assignment exists from the complete table. To enforce saturation with an unconstrained weighted matching algorithm, subtract from each slot edge a constant greater than the sum of absolute original edge costs. Thus any improvement of one in slot coverage dominates every possible change in original cost. General weighted matching is polynomial by [Edmonds' matching theory](https://doi.org/10.6028/JRES.069B.013).

A pair with no assigned grade can retain its negative edge. A pair with any assigned grade loses that edge. Hence the matching cost in original weights plus the constant $\sum_j c_j$ over useful issues gives the assignment cost, choosing all available pairs even in zero-cost ties. Conversely any assignment extends to such a matching. No bipartiteness assumption on interactions between models is needed.

For hardness use [minimum vertex cover on cubic graphs](https://www.cs.yale.edu/homes/aspnes/pinewiki/attachments/MarkovChains/alimanti-mis-cubic.pdf). Create an issue for each vertex and a model for every edge. Each model's first issue is a private failure. Its ten-issue prefix also contains failures on its two endpoints and seven private successes. Other entries can be arbitrary. Both the size-one and size-ten decisions fail. The first requires its private failure and the second needs at least one endpoint failure in addition. Every vertex issue can witness exactly three models. The minimum cost for $m$ edges is exactly $3m+\tau$, with $\tau$ the vertex cover number. There are $m$ compulsory private openings, $2m$ necessary grades, and the opened vertices must cover every edge. A minimum cover realizes equality by using one endpoint per edge. Checking any proposed certificate is polynomial.

Finally enumerate the open or closed status of each high-overlap issue. Discard cells at closed issues. At an open issue charge its opening price and split the cells into separate zero-opening-price copies. Solve the remaining matching problem, discarding branches where some slot cannot be filled. A branch may overpay for an unused open issue, but the branch corresponding to an optimum cannot overpay. Taking the minimum is exact. $\square$

There is a related capacity-two matching approach in [Chang, Gabow and Khuller](https://arxiv.org/abs/1208.0312). Their scheduling resource has a capacity limit. Here the restriction counts potential witness cells, with model-specific eligibility and arbitrary grade prices. No claim of priority for the underlying matching construction is made.

## 3. A polynomial bound for any overlap

Let $f(X)$ be the maximum number of slots fillable by cells of $X$. It is the rank of a [transversal matroid](https://nvlpubs.nist.gov/nistpubs/jres/69B/jresv69Bn3p147_A1b.pdf), hence monotone and submodular. There is a useful explicit deficiency formula in a single group,

$$
 B-f_{\rm group}(X)=\max\left(0,\max_r\{b_r-|X\cap W_r|\}\right).
$$

Necessity follows from the first $b_r$ slots. Add the right-hand number of fictitious cells eligible for every slot. The full assignment argument then applies. Remove those cells to prove sufficiency. A new cell yields a unit gain exactly if the deficiency is positive and it belongs to every maximizing witness set.

**Algorithm.** At each step choose one issue and a subset of its remaining useful cells minimizing incremental cost per unit of positive rank gain. Previously paid openings are free. Inside one issue every cell belongs to a different model, so its marginal gains add. Discard zero-gain cells, sort the rest by price and try each initial segment. This implements exact greedy choice without enumerating exponentially many subsets.

**Proposition.** The cost of [this algorithm](greedy.py) is at most $H_D=1+1/2+\cdots+1/D$ times the hindsight optimum.

**Proof.** This specializes [Wolsey's submodular covering analysis](https://doi.org/10.1007/BF02579435). Order an optimal certificate's issue subsets $P_1,\ldots,P_l$ arbitrarily, charging each its full standalone cost $C_i$. For a current greedy set $X$ write $U_i=P_1\cup\cdots\cup P_i$, with $U_0$ empty, and define

$$
 r_i(X)=f(X\cup U_i)-f(X\cup U_{i-1}).
$$

The nonnegative integers $r_i$ are nonincreasing as $X$ grows by diminishing returns, start at most $D$, and sum to the unfilled rank. When $r_i>0$, the remaining part of $P_i$ alone gains at least $r_i$ and costs at most $C_i$. The greedy price per rank unit is therefore at most $C_i/r_i$. Charge the step's price per unit to every unit of decrease in each $r_i$. This pays exactly the step's cost. The total charged to $i$ is at most $C_iH_D$, including when several units disappear in a single step. Summing proves the result. $\square$

## 4. Verifying optimality independently of a solver

For nonnegative row prices $\alpha_r$, let $s_{ij}=\sum_{r:(i,j)\in W_r}\alpha_r$. A valid lower bound is

$$
 C_*\ \ge\ \sum_r b_r\alpha_r-
 \sum_j\left[\sum_i(s_{ij}-g_{ij})_+-c_j\right]_+ .
$$

Indeed, subtract the priced coverage surplus from any feasible objective. Minimizing the remaining expression independently at each issue chooses precisely its profitable cells if together they pay for opening. This gives the formula. If an issue is forced closed its bracket is zero. If it is forced open omit the outer positive part. The lesser of the two branch bounds is globally valid.

For a multiplier $t=p/q$ on opening prices, scale the whole objective by $q$ with integer starting prices. The scaled cost is integral, so a lower bound strictly above the candidate cost minus one proves equality. The [checker](cost.py) computes rational lower bounds with integer arithmetic. For the historical breakpoint $13/2$ the stored certificate branches on issue index 295, zero based. Both branch bounds round up to at least 9,877 in doubled cost units.

Every feasible certificate defines an affine cost as a function of $t$. If the same certificate is optimal at both ends of a closed interval it is optimal throughout, by comparing its line against each alternative. At a multiplier greater than the sum of all grade costs, a saving of one integer opening-cost unit dominates all grade costs. Thus the final optimum remains optimal forever. This proves a continuum of prices by a finite list of endpoint tests. The method is instance-specific. Fractional relaxations need not always close after a single split.
