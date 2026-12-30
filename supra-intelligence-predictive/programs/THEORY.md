# Tracking unknown programs on the audit clock

[Experiments](README.md) · [Implementation](forest.cpp) · [Earlier release analysis](../discovery/THEORY.md)

This note gives a complexity bound that charges for the description of a program each time it changes. It also gives a matching minimax order for a fixed finite language with at least two constant actions. The argument does not require the learner to know the number or dates of changes. The lower bound concerns imperfect labels, even with full trust in each audit.

## 1. Setup

At each round a predictor sees public information $X_t$ and must guess a mask from an alphabet with $L$ elements. A fresh Bernoulli coin $A_t$ with probability $p>0$ reveals the correct mask $Y_t$ **after** prediction. There is no other feedback about the hidden mask. For each law fix segment boundaries and oracle functions before the stream, unknown to the learner. The segment oracle $h_t^*$ satisfies

$$\Pr(Y_t=h_t^*(X_t)\mid\mathcal F_{t-1},X_t)\ge1-q,\qquad 0<q<1/2.$$

Here $\mathcal F_{t-1}$ contains past observations and learner randomization. The coin is independent of current outcomes and history. In the address experiment, predicted masks act on the same checked address, and the value is determined by the chosen address and a common table. The true mask gives the correct address. The oracle is the systematic correction, not the possibly noisy realized label. Policies do not affect future observations. Loss is the average of address and value error. Randomized actions are evaluated by mixing their losses.

Give a finite or countable program language a probability mass function $\pi$. A program $f$ has length $K(f)=-\log\pi(f)$ in nats. Draw a program at the start of each run. Run lengths $R$ are independent, measured in batches of an integer $b\ge1$ completed audits, with

$$\Pr(R=\infty)=\tfrac12,\qquad\Pr(R=r)=\frac1{2r(r+1)}\quad(r=1,2,\ldots).$$

On reaching the end of batch $r$ of a surviving run, start a new program with conditional probability $1/(r+1)^2$. This follows by dividing the mass at $r$ by $\Pr(R\ge r)=(r+1)/(2r)$. The update can only affect subsequent rounds. Weight every program path by its prior times $\exp(-\eta\sum_{s<t} A_s {\bf1}_{f_s(X_s)\ne Y_s})$. Predict with the induced distribution $w_t$ on masks. This is a Gibbs mixture. It need not give calibrated probabilities of correctness.

## 2. Oracle inequality under misspecification

Take any $J$ consecutive deterministic segments, $S=J-1$, and approximating programs $f_1,\ldots,f_J$ fixed before the stream. They need not equal the oracle. Define

$$
D=\sum_{j=1}^J K(f_j)+J\log 2 +2S\log\left(1+\frac{pT}{bS}\right),\qquad
E=\sum_t \Pr\{f_{j(t)}(X_t)\ne h_t^*(X_t)\}.
$$

The last term in $D$ is zero at $S=0$. Set $c=1-(1-q)e^{-\eta}-qe^\eta>0$, for example $q=0.1,\eta=1.5$. If $r_t=1-w_t(h_t^*(X_t))$, then

$$
\boxed{\mathbb E\sum_{t=1}^T r_t\ \le\ B=
\frac{D+\eta(b-1)S+\eta p E}{pc}.} \tag{1}
$$

The bound applies simultaneously as a deterministic inequality on expectations for each fixed comparison, so one may take the infimum on the right. It makes no claim about a comparator fitted in hindsight to the same realized noise.

**Proof.** Subtract the oracle's mask loss inside each update. This common shift leaves all weights unchanged. For a wrong proposed mask the excess is one whenever the oracle is correct and at least minus one otherwise. For an agreeing mask it is zero. For the shifted single-round normalizer $Z'_t$, independence of the audit gives

$$\mathbb E[\log Z'_t\mid\mathcal F_{t-1},X_t]\le\mathbb E[Z'_t-1\mid\mathcal F_{t-1},X_t]\le -pc r_t.$$

For a lower bound on the cumulative log normalizer, fix the realized audit schedule. Group its labels in batches of $b$, allowing a final incomplete batch. In each batch assign the comparator of the segment of the **first audit** in that batch. Consecutive batches with the same segment index form one run. This is a witness path in the partition sum, even though its construction uses the schedule. It need not be predictable. It visits at most $J$ segment indices in increasing order and assigns the wrong segment to at most $(b-1)S$ audited examples. In a batch with one or more internal boundaries, at most $b-1$ labels can be affected. Preceding unaudited predictions do not change its weight.

Write $N=\sum A_t$ and let $a\le S$ be the number of runs completed before the last one. Their lengths in full batches sum to at most $N/b$. Assign infinite duration to the last run. If there are no audits take one infinite run with $f_1$. The negative log prior of this witness is at most

$$\sum_j K(f_j)+J\log 2+2\sum_{i=1}^{a}\log(1+R_i)
\le\sum_j K(f_j)+J\log 2+2S\log(1+N/(bS)).$$

For the last inequality pad the sum with zeros and apply concavity. Taking expectation gives at most $D$. The witness's audited excess is at most $(b-1)S+\sum_t A_t {\bf1}_{f_{j(t)}(X_t)\ne h_t^*(X_t)}$, whose expectation is at most $(b-1)S+pE$. Its contribution alone lower bounds the path partition sum. Comparing log bounds proves (1). This step never conditions the one-round drift on future audit times.

### Transfer to the answer released after monitoring

Two masks agreeing on the address give identical losses. A wrong address incurs at least $1/2$ excess when the oracle is correct, and otherwise excess is at least $-1$. Without a gate the expected positive part of cumulative excess joint loss is at most $B$. A modal choice instead of a draw costs at most $2B$ since a wrong mode implies $r_t\ge1/2$.

For the actual release gate use a fixed frozen mask until activation, then the background mixture. Let $f_t^0,b_t$ be their joint losses, respectively. As in the [previous release proof](../discovery/THEORY.md), give mass $a>0$ to the monitored product of factors $1+u A_t(f_t^0-b_t)$, $0<u<1$, in a nonnegative mixture that triggers at $1/\alpha$. Other alarms can activate earlier. Write $k=(1-q)\log(1+u/2)+q\log(1-u)>0$. This holds for $q=.1,u=.5$. If $g_t$ is released loss and $\ell_t^*$ is oracle loss, then

$$\mathbb E\left[\left(\sum_{t=1}^T(g_t-\ell_t^*)\right)_+\right]\le
B+\frac{p^{-1}\log((1+u)/(a\alpha))+uB/(1-u)}{k}.\tag{2}$$

Indeed replacing the background by the oracle in the log increment costs at most $u A_t r_t/(1-u)$ by Lipschitz continuity. The replaced increment has conditional mean at least $pk$ times the frozen disagreement indicator. The sum through activation is bounded above by $\log((1+u)/(a\alpha))$, including one overshoot. Sum the conditional inequalities with the predictable indicator of no earlier alarm and add (1) after activation. The result applies to the mode with $2B$ substituted throughout. This is a regret statement, separate from false-alarm validity under different null hypotheses.

## 3. A matching switching lower bound

Fix a finite program language containing two constant masks, with strictly positive prior masses. Fix $q=.1$, $\eta=1.5$, a constant batch size, and constant gate parameters as above. In the audit-only model, take the minimax expected positive part of cumulative joint excess loss against a true program with at most $S$ changes. Let $0\le S<T$. Then its order, up to constants depending on the fixed choices, is

$$
\boxed{\min\left\{T,\frac{1+S\log(1+pT/S)}{p}\right\}.} \tag{3}
$$

Use the zero-term convention at $S=0$. The upper bound follows from (1)–(2) and the trivial cap $T$. Indeed when $pT\ge S\ge1$, the logarithm absorbs constant per-change costs. When $pT<S$, $S\log(1+pT/S)\ge pT/2$.

**Reduction.** Use uninformative public contexts, two possible true masks and a constant value table, so joint loss is half the address loss. At each round the realized label equals the current oracle mask with probability $1-q$ and the opposite mask with probability $q$, independently. Conditional expected excess is at least $(1-2q)/2$ times the probability of predicting a mask other than the oracle, even for policies using other masks. The expected positive part dominates expected signed excess. Therefore a lower bound on expected mistakes against the hidden systematic mask suffices. An independent fair table would also work if nothing about the true value were revealed outside audits.

**Stationary and short blocks.** In a block of length $n$ draw one hidden fair mask independently of the past. Before its first audit the expected mistake probability is at least $1/2$. The expected cost is at least $(1-(1-p)^n)/(2p)$, hence of order at least $\min(n,1/p)$. This proves the stationary lower bound and handles bounded $pn$ in the construction below.

**One unknown change.** For $pn$ large start in state zero. With probability $1/2$ never change during this block (law $P_0$). Otherwise choose uniformly one of $m=\lfloor n/h\rfloor$ disjoint length-$h$ windows and change to one at its beginning for the rest of the block (law $P_j$ for window $j$). Set

$$\kappa=\frac{(1-2q)^2}{q(1-q)},\qquad
h=\left\lfloor\frac{\log(pn)}{4\kappa p}\right\rfloor.$$

For sufficiently large $pn$, $h\ge1$ and $m\ge\exp(\kappa ph)$ uniformly in $p$. This follows from $n/h\ge4\kappa pn/\log(pn)$ and $\exp(\kappa ph)\le(pn)^{1/4}$. Condition on any previous blocks. Over the history through window $j$ the second moment under $P_0$ of the likelihood ratio of $P_j$ is $(1+p\kappa)^h\le e^{\kappa ph}$. Indeed an unaudited observation has identical mass under both laws, and a revealed Bernoulli label has chi-square divergence $\kappa$. Other randomness can be coupled identically. There is no extra feedback.

Let $U_j$ count predictions of one in that window, and $A$ be the expected number of mistakes in the whole block under $P_0$. By Cauchy–Schwarz, $U_j^2\le hU_j$ and $\sum_j \mathbb E_0 U_j\le A$,

$$
\frac1m\sum_j\mathbb E_j U_j
\le \sqrt{e^{\kappa ph}\,h A/m}.
$$

If $A\ge h/4$, the unchanged half of the prior already costs $h/8$. Otherwise the last display is at most $h/2$, and the changed half costs at least $h/4$. This proves a lower bound of order $\log(1+pn)/p$ for the one-change block. For smaller $pn$ the fair constant construction gives the same order with a smaller universal constant for fixed $q$.

**Concatenation.** For $S\ge1$ take $M=\lfloor (S+1)/2\rfloor$ independent blocks of length $n=\lfloor T/M\rfloor$ and extend the last label through any remainder using the same noise. There are at most $2M-1\le S$ changes, including resets between blocks. Summing the conditional lower bounds yields order $S\log(1+pT/S)/p$, since $M\ge S/2$ and $n\ge T/(2M)$. The stationary example remains admissible. Taking the larger lower bound proves (3), since a worst fixed sequence costs at least the prior average. The lower bound would not hold with a free observation of each true answer.

## 4. Expressivity and what can be identified

For $d$ public Boolean tests take a stop decision with probability $1/2$ while a test remains, otherwise stop surely. A split chooses a uniform unused test on its current branch. Each leaf chooses a uniform mask. This prior admits every function of the $d$ tests, since a full tree implements any truth table. At $d=6$, $L=16$ the number of **different functions** is $16^{64}$. There are more syntactic trees. A tree with $s$ leaves has description length at most

$$s\log L+(s-1)\log(2d)+s\log 2.$$

Thus small programs can be much cheaper than an unrestricted table. No distribution-free argument can remove the cost of a large truth table. Under the uniform law on $M=2^d$ contexts draw an independent fair mask for each context. With noiseless labels each occurrence before the first audit at that context costs at least $1/2$ in expectation. Summing gives at least $M[1-(1-p/M)^T]/(2p)$ expected mask mistakes. This is of order $\min(T,M/p)$.

On the observed support, a conditional majority strictly above one half determines the ideal function uniquely. The minimal *set of relevant coordinates* is identifiable under full support. A coordinate is necessary exactly when two rows differing only in that coordinate have different ideal masks. All other coordinates can be removed one at a time without changing the function. If the smallest context mass is $\mu>0$, the empirical mode at each row from $m$ iid audited pairs recovers the whole table except with probability at most

$$2^d\exp\{-m\mu[1-2\sqrt{q(1-q)}]\}.$$

Indeed conditional on $k$ occurrences a failure requires at least half the labels to be wrong. A Bernoulli Chernoff bound gives $(2\sqrt{q(1-q)})^k$. Average over the binomial count, including zero, then use a union bound. This particular guarantee is for row modes. The MAP tree below trades small-sample errors for shorter descriptions.

A unique causal graph does not follow. Testing two bits in either order can implement exactly the same function. If two features are always equal, even the necessary feature is not identified outside the observed support.

**Beyond a fixed Boolean alphabet.** For a theoretical extension put positive summable mass on every finite threshold tree over rational cuts of real coordinates. The inequality (1) continues to hold for the ideal countable sum, by nonnegativity. Every Borel finite-valued rule under a fixed probability on $\mathbb R^d$ is approximable in disagreement by such trees. In detail, sets approximable in measure by the algebra of finite Boolean combinations of rational half-spaces of the form $x_i\le r$ (allowing every finite combination) are closed under complements and countable unions by truncating the union in measure. Thus this approximating class contains the Borel sigma algebra. Approximate each label region, resolve overlaps in fixed order, and bound errors by the sum of symmetric differences. For a fixed finite collection of segment laws, take a fixed approximation of error $\epsilon$ per law, then let $T$ grow with $J\log(e+pT/J)=o(pT)$ and finally send $\epsilon$ to zero. The expected average positive regret vanishes under the stated margin. This is an existence argument. The program here computes the finite six-test case only.

## 5. Exact finite recursion and resource cost

A cell $C$ specifies values of some of the $d$ tests. The remaining $r$ can still be queried. For a given run start let $n_{C,j}$ be the number of audited examples reaching $C$ with mask $j$, and $n_C$ their total. Write

$$V_C=L^{-1}\sum_{j=1}^L \exp[-\eta(n_C-n_{C,j})].$$

At $r=0$ set $Z_C=V_C$. Otherwise

$$Z_C=\tfrac12 V_C+\frac1{2r}\sum_{i\ \mathrm{free}} Z_{C,i=0}Z_{C,i=1}.$$

This holds by conditioning on the first operation. Each observation enters exactly one branch of a split and subtree priors are independent. The posterior choices of stop and split are the corresponding terms divided by $Z_C$. If stopped, use the normalized summands of $V_C$. Pass the remaining mass along each split to the child consistent with the current input, adding contributions reaching the same cell. Unvisited cells predict uniformly. An audit updates compatible cells from the most specific to the root. Run weights are multiplied by the ratio of new to previous root normalizers, normalized, then redistributed by the hazard at a batch boundary. These operations prove the recursion by induction. The C++ code computes log masses and normalized flows in floating point. Replacing sums by maxima **with the same prior factors** gives the highest-weight individual program on one specified block, a distinct diagnostic.

There are $3^d$ cells and $2^d$ compatible cells per input. With $a$ previous audits, the full implementation holds $1+\lfloor a/b\rfloor$ active starts. Excluding one-time index construction, a forecast or update costs $O((1+a/b)(d+L)2^d)$, with $O((1+a/b)(d+L)3^d+4^d)$ storage including the input-to-cell cache. Creating a new start also initializes $3^d$ cells. The recurrence avoids enumeration of programs but scales exponentially in the number of questions and quadratically in horizon for fixed positive audit rate. The six-question experiment does not solve large-scale inference.

## 6. Antecedents and status

- [Nijssen, ICML 2008](https://icml.cc/Conferences/2008/papers/455.pdf) derives an exact Bayes classifier over decision trees using weighted rules and shared itemsets. Summation over many trees and reuse of common subproblems are established ideas.
- [Adams and MacKay, 2007](https://arxiv.org/abs/0710.3742) give a Bayesian online recursion over run lengths. [Koolen and de Rooij, 2008](https://arxiv.org/abs/0802.2015) study efficient mixtures over expert sequences. [György, Linder and Lugosi](https://www.szit.bme.hu/~gya/publications/GyLiLu12.pdf) develop tracking for large expert classes.
- [Cesa-Bianchi, Lugosi and Stoltz](https://stoltz.perso.math.cnrs.fr/Publications/CBLS-LabelEff.pdf) study regret with limited label requests. Their budgeted setting and the present independent post-decision audits impose different information constraints.

The specific claims to check for priority are the description-length inequality on the random audit clock with a defective run-length distribution, its gated version and the matching order (3) in this observation model. The arguments above are self-contained. No priority or publication claim is made.
