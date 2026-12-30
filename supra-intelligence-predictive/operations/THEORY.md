# Identifying finite operations from composite answers

[Experiment](README.md) · [Reconstruction](infer.py) · [Permanent faults](persistent.py)

## 1. What is supplied and what must be inferred

Let $d\ge2$, $X=[d]^2$, $N=d^2$ and $r\ge2$. A common unknown partition of four named inputs into two pairs gives $x,z\in X$. The first coordinate belongs to the left pair, so there are three candidate partitions. Use the listed coordinate order in each pair. Each task has a public pair of operator names $(i,j)$. Only the following output is observable.

$$
F_{ij}(x,z)=H(g_i(x),k_j(z)),\qquad
g_i,k_j:X\longrightarrow [r],\quad H:[r]^2\longrightarrow \{0,1\}.
$$

Every inner operation is surjective, and $H$ has pairwise distinct rows and pairwise distinct columns. All three kinds of operation are unknown. A training edge allows a chosen four-input query returning only the final bit. The bipartite task graph has one vertex per operation and the training tasks as edges. Every vertex must occur. The goal is agreement on **every** input of unseen edges. Permutations of the two latent alphabets, with corresponding changes to $H$, are immaterial.

The architectural promise matters. Without it an arbitrary function on any unseen edge can give exactly the same training data. Even with it, the correct partition need not be unique. For instance, let $d=r=2$, let both inner functions return parity and let the outer function compare equality. All three regroupings have the same output, even on fully observed tables.

## 2. An output-only certificate from partial tables

In each candidate partition view the first training edge as an $N$ by $N$ matrix. A row profile consists of its entries on the columns measured for every row, and conversely for column profiles.

**Proposition 1.** A partition admitting such a factorization has at most $r$ distinct profiles on each side under every choice of common probes. If one candidate has exactly $r$ on each side and all alternatives have more than $r$ on at least one side, that candidate is the true partition under the promise. Its two profile classes are exactly the inner operations on this edge, up to relabelling. The $r^2$ intersections of class representatives give the whole unknown outer operation.

**Proof.** Equal inner outputs imply identical responses to every opposite input. Profile classes therefore coarsen latent classes in the true partition. Saturation forces equality. A cell at two representatives equals the corresponding outer table entry. These arguments apply to any other model satisfying the same upper bound and agreeing on the queried cells. ∎

Once a parent operation is known, select columns of $H$ separating its rows, or columns of its transpose for the opposite orientation. Query each argument of the new operation against one parent representative for each selected column. The vector of outputs determines the unique child state. One can always use at most $r-1$ columns, since until all rows are separated some column strictly refines the current partition. The code searches for a smallest subset. Proceeding along a spanning tree with $v$ vertices therefore identifies every operation in a connected task graph, up to two common relabellings.

With at most $K$ row and $K$ column anchors per candidate on the initial edge, a deterministic upper bound on distinct cells is

$$B=6KN+r^2+(v-2)N(r-1).$$

A failure to certify at this cap leads to abstention. An explicit sufficient margin is that distinct types on the correct sides differ on at least fraction $\gamma$ of opposite arguments, and each wrong partition has $r+1$ rows or $r+1$ columns pairwise separated by at least $\gamma$. For uniformly sampled anchors without replacement, the failure probability with exact labels is at most

$$\left[2{r\choose2}+2{r+1\choose2}\right](1-\gamma)^K.$$

For each required pair the chance of missing every distinguishing position is bounded by $(1-\gamma)^K$. A union bound suffices, also with early stopping by pre-drawing the probe orders. No margin assumption is needed to accept a valid noiseless certificate.

**Query lower bound.** Suppose each vertex outside the root edge occurs on at least one held-out task, as in the experiment. Even give the partition, $H$, the initial two tables and known representative inputs for all $r$ states of every remaining vertex to the learner. There are $r^{(v-2)(N-r)}$ possible assignments of the remaining input values. Two such assignments differing at a vertex are distinguished on a held-out task by an opposite representative, by distinctness of rows or columns. Thus any guaranteed exact learner needs at least $(v-2)(N-r)\log_2 r$ binary queries in the worst case by counting leaves. With balanced states and $r\mid N$, the analogous count per remaining vertex is $(N-r)!/((N/r-1)!)^r$. An initial-edge separation promise need not constrain the remaining operations. For fixed $r,v\ge3$, fixed positive initial margin and fixed target failure probability below one, the linear dependence on $N$ is unavoidable. Indeed under the uniform law on the assignments a randomized algorithm capped at $b$ binary answers succeeds with probability at most $2^b$ divided by the count, by conditioning on its private coins. These comparisons concern query counts. Finding smallest separating sets by brute force can be expensive as $r$ grows.

## 3. Complete characterization on disconnected tasks

Fix a certified partition. Suppose that each connected component has been reconstructed internally as above, or that all its edge tables are available. Pick the alphabets of a reference component, identify its outer table $H$, and choose any one isomorphism from each other component's table into $H$. Define

$$G=\{(u,v)\in\mathfrak S_r^2:H(u a,v b)=H(a,b)\ \text{for every }a,b\}.$$

Each projection of $G$ is injective, because an automorphism fixing all rows must fix every distinct column, and conversely.

**Theorem 2.** For $c$ components the remaining family of explanations, with the reference alphabets fixed, is precisely one independent element of $G$ per non-reference component. Within-component missing edges are uniquely determined. For a cross-component edge its possible complete output matrices are precisely the $|G|$ distinct tables induced by

$$H(a,v b),\qquad (u,v)\in G,$$

where $a,b$ are the two learned inner states in the chosen coordinates. All missing tasks are identifiable if and only if the graph is connected or $G$ is trivial.

**Proof.** On a training edge the exact row and column classes are recovered by surjectivity and distinctness. Relative to a fixed explanation any other explanation in the same outer coordinates therefore induces a permutation on each vertex's states. Agreement on edge $(i,j)$ says exactly that the associated pair $(u_i,v_j)$ lies in $G$. By injectivity of each projection, the pair must be the same on incident edges. Connectedness propagates this equality. Conversely applying any one automorphism throughout a component changes no training observation. Fixing both reference alphabets removes the global renaming.

On a cross edge, apply the inverse automorphism of its left component to both arguments to obtain the displayed formula, with relative automorphism ranging over $G$. Different column permutations give different tables by surjectivity and distinctness. Every cross edge is missing. This proves both directions. The same characterization holds after partial noiseless probes when their certificates force these classes. ∎

**Sharp minimax forced error.** Under uniform task inputs and balanced inner operations, put $p_{ab}=|G|^{-1}\sum_{(u,v)\in G}H(a,v b)$. For a single cross edge and unknown alignment the best worst-case mean error is

$$\frac{1}{r^2}\sum_{a,b}\min(p_{ab},1-p_{ab}).$$

The uniform prior on the relative automorphism gives a lower bound equal to this expression. The pointwise majority rule with fixed tie breaking is constant on column orbits. Since $b$ is uniform, the change of variables $b\mapsto v b$ makes the rule's error the same at every relative alignment. Consequently it attains the lower bound. For the incidence matrix of the eight-cycle the column action is transitive and each row has two ones, so the forced error equals $1/2$. Even a randomized selective policy with positive coverage has worst-case selective error at least $1/2$ here, because averaging over the unobserved alignment makes every cross-edge label fair while leaving coverage unchanged.

**Exact cost of one bridge.** With two components and fixed local coordinates, a query on one bridging edge can ask any question $(a,b)$ about an alignment by probing representatives. With $U$ the surviving alignments write $U_y(a,b)$ for those predicting $y$. Set $D(U)=0$ for $|U|=1$. Otherwise

$$D(U)=1+\min_{a,b:\ U_0,U_1\ne\varnothing}\max_{y\in\{0,1\}}D(U_y(a,b)).$$

Distinct candidate tables ensure a separating cell. Induction on $|U|$ proves the recurrence by conditioning on the first query. It computes an optimal deterministic worst-case depth. The number of leaves gives $D(U)\ge\lceil\log_2 |U|\rceil$. For the eight-cycle, specifying one row image and which of two incident columns receives a fixed neighbor determines the whole automorphism. All eight choices extend around the cycle. Three binary questions suffice. The first two test the images of two adjacent columns for incidence with one chosen row. The resulting two-bit pattern leaves exactly two of the eight possibilities, since the row sees a consecutive pair of columns. One more separating question suffices. Thus $D(G)=3$. With $c$ components, $(c-1)D(G)$ queries on a star suffice, while at least $\lceil(c-1)\log_2|G|\rceil$ are necessary to determine all missing tables. The bounds coincide for this cycle.

## 4. Two noise models with different remedies

### Independent repeated measurements

A query returns the true bit flipped independently at probability $q<1/2$. For the first encounter with any cell, request fresh answers until the difference between the vote counts has absolute value

$$h=\left\lceil \log(B/\alpha)/\log((1-q)/q)\right\rceil,$$

and cache the majority. In the experiment a cap of 31 calls per cell leads to abstention if neither boundary is reached. The noiseless case uses one answer. For the true answer's signed lead $L_n$, the process $[q/(1-q)]^{L_n}$ is a nonnegative unit-mean martingale. At a wrong boundary its value is $[(1-q)/q]^h$. Stopping at the first boundary or cap bounds a wrong decision by $(q/(1-q))^h$. The bound holds conditional on the previously visited cells and the adaptive choice of the next cell. Union over at most $B$ distinct cells gives

$$\Pr(\text{the procedure answers and any held-out prediction is wrong})\le\alpha.$$

This is a joint failure probability for the entire completion, assuming the structural model. It does not give $1-\alpha$ conditional correctness among completed worlds. Divide by completion probability for such a bound. If the same fault persists on a cell, repeating it cannot drive its error below $q$.

### Independent faults across distinct cells, constant within each cell

Here a fault is drawn once for each training edge and input and reused forever. The following guarantee concerns the separate [persistent-fault procedure](persistent.py), not repeated voting. Assume $d=16,r=4$, all six inner tables balanced, the outer relation an eight-cycle up to independent permutations, and independent fault probability $q=.03$ across distinct cells. In each wrong partition suppose five fixed rows (or columns) have pairwise normalized Hamming distances at least $.44$ on the noiseless root edge. The learner does not require the witnesses. We check the sufficient condition separately using the simulated truth.

1. For each cut query 128 random columns in full and 128 random rows in full, uniformly without replacement on each side. Reuse all cells already obtained. Declare rows close if their observed disagreement rate on the sampled columns is at most $.225$. Do likewise for columns. Keep a cut only if both relations are equivalence relations with exactly four classes. Require a single surviving cut.
2. For each of the 16 pairs of recovered classes, use the first four input representatives on each side, giving 16 different full inputs. Decode the outer bit by majority.
3. For each remaining vertex on the spanning path and each of its 256 arguments, compare its answers against eight different representatives per parent state. Decode by nearest Hamming distance to the four length-32 response words. There are at most $256^2+4\cdot256\cdot32=98\,304$ physical cells across the five tasks, including the root.

**Theorem 3.** Under these assumptions the probability of abstention or of any error in the complete set of held-out tasks is less than $0.000326$.

**Proof.** Let $I(t,p)=t\log(t/p)+(1-t)\log((1-t)/(1-p))$. If two true rows differ on fraction $s$ of the opposite arguments, their observed disagreements have mean $\mu_s=2q(1-q)+(1-2q)^2s$. The exponential tail on the applicable side of threshold $t=.225$ is bounded by $\exp[-128I(t,\mu_s)]$. Indeed for a real exponent $\lambda$, first average over the independent faults at each sampled column. The resulting moment generating function is the average product of 128 distinct positive factors $1+p_j(e^\lambda-1)$ over uniform subsets, with $p_j$ the disagreement probability at column $j$. This is at most the 128th power of the arithmetic mean. One proof holds the sum fixed and averages any unequal pair of factors. Terms containing both increase, those containing only one have unchanged total and all other terms are unchanged. Iterating with the largest and smallest factors converges to equality of all factors. Chernoff optimization now gives the asserted tail. All probes can be viewed as reading one pre-drawn fault table independently of the anchor permutations.

For the true cut, pairs from one class have $s=0$ and those from different classes have $s\ge .5$. There are $N(N-1)$ comparisons on the two sides together. The two wrong cuts require only 20 comparisons on their witnesses. If all the witness pairs are separated, a four-class equivalence relation cannot contain those five mutually non-close elements. Thus the probability of any failure in step 1 is at most

$$N(N-1)e^{-128\min\{I(t,\mu_0),I(t,\mu_{.5})\}}+20e^{-128I(t,\mu_{.44})}.$$

To bound later errors, define the hypothetical representatives using the *true* profile classes ordered by first occurrence. These fixed sets agree with the chosen sets whenever earlier steps succeed. Taking an unconditional union bound over their errors avoids conditioning on previous successes, which could bias reused root cells. Each outer majority has 16 distinct inputs. For each child argument and each competing state, the two codewords disagree on at least 16 positions by the cycle structure. An erroneous choice requires faults on at least half these positions. Thus steps 2 and 3 add at most

$$[16+4N(4-1)]e^{-16I(1/2,q)}.$$

The total is $0.00032569794157$ rounded. This proves the claim. The constant is sensitive to the stated noise, balance and separation conditions. Correlation across distinct cells can invalidate the argument.

## 5. Related work and scope

- Functional decomposition through equivalence of rows or columns is classical. See [Murgai, Brayton and Sangiovanni-Vincentelli](https://www.cecs.uci.edu/~papers/compendium94-03/papers/1994/dac94/pdffiles/26_1.pdf) on decomposition and encoding, and [Al-Askaar and Perkowski](https://pdxscholar.library.pdx.edu/ece_fac/645/) on classifiers over multi-valued functions.
- [Chen, Suh and Goldsmith](https://arxiv.org/abs/1504.01369) and [Abbe et al.](https://arxiv.org/abs/1706.08561) study recovery and synchronization from pairwise observations. Here the alignment group is inferred from a recovered binary relation and determines which missing compositions are identifiable.
- [Xu et al.](https://arxiv.org/abs/1310.0512) study exact joint row and column clustering of partially observed noisy binary matrices. Section 4 uses structured probes, compares several input pairings and propagates the recovered classes across tasks.
- [Wiedemer et al.](https://arxiv.org/abs/2307.05596) study assumptions for compositional generalization. [Pruthi et al.](https://arxiv.org/html/2611.13498) emphasize module coverage and equality of end-to-end functions across splits. The experiments check that distinct tasks on each primary world have distinct complete truth tables.

The candidate contribution is the combined output-only certificate, exact orbit ambiguity and active bridge cost under these finite architectural assumptions, plus the numerical permanent-fault guarantee. No literature priority or unrestricted operator discovery is claimed.
