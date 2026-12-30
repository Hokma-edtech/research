# Priority review and two sharpened statements

**30 December 2026 · Working mathematical note**  
[Program theorem](programs/THEORY.md) · [Finite evidence theorem](dag/THEORY.md)

## Assessment

Two precise questions look more useful for a paper than a broad claim of a new theory of intelligence.

1. Under a hard bound on the number of changes, what is the leading cost of tracking a noisy bit from intermittent audits? Section 2 derives a sharp asymptotic constant, including the regime of only one change.
2. How far can the evidence gathered by an adaptive decision tree depart from what validation on individual affordable sets would suggest? Section 4 gives the exact worst-case multiplier for binary observations with unequal prices.

These are derivations for the present problem. **Priority is unverified.** The search covered switching codes and expert tracking, noisy classification, rare transitions, sequential change detection, constrained planning, adaptivity gaps and comparison of experiments. It used primary papers and their references. It is a targeted technical review, with no systematic exclusion of prior proofs in neighbouring literatures.

## 1. What is already known about the program theorem?

**A direct antecedent.** [Koolen and de Rooij, *Universal Codes from Switching Strategies*, Theorem 13, equation (15), p. 12](https://arxiv.org/pdf/1311.6536#page=12) explicitly permit a run-length prior with positive mass at infinity. They charge one expert choice per block, the last survival probability and the lengths of the completed blocks. Their Jensen step is the one used in the [project proof, Section 2](programs/THEORY.md). This is a closer match than simply citing a general change-point algorithm. [Adams and MacKay](https://arxiv.org/abs/0710.3742) supply the complementary view of posterior inference over run lengths.

Here is the reduction. For each expert prediction $f(x)$ take the artificial probability model

$$P_f(y\mid x)=\frac{\exp(-\eta {\bf1}_{y\ne f(x)})}{1+(L-1)e^{-\eta}}.$$

The denominator is independent of the expert. On the observed audit sequence, products of these probabilities therefore yield exactly the Gibbs weights. When $b$ audits share one expert choice, use the product for the block, retaining within-block posterior updates. This is a pathwise identity in the supplied inputs, including a partial final block. It requires no assertion that the true data have these artificial probabilities.

The program prior $\pi$ charges $-\log\pi(f)$ in place of a uniform $\log k$. For $r>0$ the choice $\tau(r)=1/[2r(r+1)]$ is log-convex. Its finite masses sum to $1/2$. With $S$ completed blocks of the run-length model and $N$ observed audits, the completed run lengths sum to at most $N/b$. Thus Theorem 13's code calculation, with the elementary nonuniform modification above and padding unused changes, gives the project's cost

$$\sum_j K(f_j)+(S+1)\log 2+2S\log(1+N/(bS)).$$

One more Jensen step replaces $N$ by $pT$ in expectation. The remaining work is to relate this log normalization to mistakes using the margin, account for at most $(b-1)S$ misaligned audits and pay the release delay. The use of a defective prior, the recursion and the code bound alone should be attributed to prior work.

**Other nearby results.**

- [Cesa-Bianchi, Lugosi and Stoltz, *Minimizing Regret with Label Efficient Prediction*](https://doi.org/10.1109/TIT.2005.847729) study a budget on label requests. Here there is independent thinning after prediction. The systematic mask has a strong conditional margin and may switch. A rate for unrestricted adversarial losses under a request cap cannot be read as a lower bound for this smaller class.
- [Wu, Grama and Szpankowski, NeurIPS 2024, Theorems 1–2 and Example 1](https://proceedings.neurips.cc/paper_files/paper/2024/file/cea5ebedc384c5f4b4ef6b6eb29c197f-Paper-Conference.pdf) study mistake bounds for finite classes with noisy labels. In the binary symmetric example, append an erasure symbol with probability $1-p$. The squared Hellinger separation under their convention becomes $p(1-2\sqrt{q(1-q)})$ by summing affinities. The same constant occurs in the project's drift at $\eta=\tfrac12\log((1-q)/q)$. A lower bound for some class of given cardinality need not hold for the particular class of step sequences.
- [Nijssen, ICML 2008](https://icml.cc/Conferences/2008/papers/455.pdf) already averages over decision trees with shared subproblems. The project uses an exponential score over constant leaf masks and attaches a run-length process. Counting the possible truth tables describes capacity. Priority concerns the estimator and the guarantees.

### Closest asymptotic comparison

[Khasminskii and Zeitouni (1996)](https://www.sciencedirect.com/science/article/pii/0304414996000609) analyze optimal filtering of a finite-state Markov chain with rare transitions. [Nair, Ordentlich and Weissman, Theorem 3.1](https://chandra.ie.cuhk.edu.hk/pub/papers/Misc/HMM-isit05.pdf) explicitly give the binary symmetric filtering error equivalent $\lambda\log(1/\lambda)/D(q\|1-q)$ for transition probability $\lambda\downarrow0$. This is a serious antecedent for the logarithmic term **and its constant**. The convention for filtering includes the current observation. Prediction before that observation can have the same first-order behavior in this model because transferring a previous estimate forward costs at most the probability of a transition.

The next calculation uses a deterministic cap on the number of changes, allows arbitrarily small audit probability and needs no spacing assumption. In particular $\lambda=S/T$ in a stationary Markov formula does not prove the result for fixed $S$. A Markov path can exceed that cap with nonvanishing probability. For example, at a fixed switch cap of one, a symmetric chain with switch probability $1/T$ has asymptotic probability $1-2/e$ of exceeding the cap. The detector uses the cumulative-sum method of [Page (1954)](https://doi.org/10.1093/biomet/41.1-2.100). [Moustakides (1986)](https://www.ssp.ece.upatras.gr/moustakides/downloads/journals/seq1986.pdf#page=1) studies optimal stopping for detecting a distributional change. Here the objective charges all prediction errors, including those following false alarms and multiple changes.

## 2. Binary tracking with a hard switch cap

Fix $q\in(0,1/2)$. Let $v_1,\ldots,v_T$ be a deterministic hidden binary path with at most $S\ge1$ switches. Before seeing the current outcome, predict $v_t$. Only on independent audits of probability $p$ is $Y_t$ revealed, **after** prediction. Its flip probability $q_t=\Pr(Y_t\ne v_t\mid\text{complete past})$ is at most $q$. The past here includes earlier unrevealed outcomes. The fresh coin is independent of that past and the current outcome. There is no other signal about the hidden path. Set

$$x=pT/S,\quad a=\log((1-q)/q),\quad D=(1-2q)a.$$

Let $M$ count mistakes against the hidden path. For binary zero-one loss against observed or unobserved $Y_t$ let $G$ be cumulative loss minus the loss of predicting $v_t$. The learner may know $p,T,S,q$. The minimax values, taking the infimum over causal policies and supremum over the stated laws, satisfy as $x\to\infty$

$$
\boxed{\inf_\pi\sup\mathbb E M\sim\frac{S\log x}{pD},
\qquad
\inf_\pi\sup\mathbb E(G)_+\sim\frac{S\log x}{pa}.}
$$

For the address study with only two possible masks and identical values at the two addresses, the joint loss is half the binary loss, so the second equivalent is halved. If the values differ, it is unchanged. These claims concern the binary tracking subproblem without a compulsory release gate. They are not sharp constants for a general program family or for the code in the experiments.

### Upper bound

Put $H=\log x+\sqrt{\log x}$ and $h_0=\sqrt{\log x}$ for large $x$. Start with an arbitrary guess $g$ and score $R=H-h_0$. At each audit replace $R$ by

$$\max(0,R+a(2{\bf1}_{Y_t\ne g}-1)).$$

If this reaches $H$, reverse the guess for the next round and reset the score to zero. Nothing changes on unaudited rounds. The initial score saves a full detection delay when the initial guess is wrong.

Split every stretch of wrong predictions at the true segment boundaries. In any such stretch starting with score $r$, the unreflected increment, including a zero on unaudited rounds, has conditional mean $pa(1-2q_t)$. Reflection can only increase the score. Through the last prediction of the stretch, consider the final score before any triggering reset. It is at most $H+a$. Summing conditional expectations over included rounds therefore bounds the conditional expected sum of $pa(1-2q_t)$ by $H+a-r$. This uses only predictable inclusion of a round and a fixed terminal horizon. It covers a stretch interrupted by a true change.

To count stretches, each segment after the first is charged at most one initial stretch. If the guess starts wrong, charge that stretch. If it starts correct with a score inherited from earlier history, charge its first wrong stretch if it arises before the inherited excursion returns to zero. Once a crossing or a return to zero has cleared that score, a new wrong stretch within the same segment requires a false crossing from a fresh excursion. This convention covers a crossing that coincides with a segment boundary by inspecting the guess at the next segment's first prediction.

For any interval of correct guesses in a true segment the unreflected increments $\xi_t$ satisfy $\mathbb E[e^{\xi_t}\mid\text{past}]\le1$ because $(1-q)e^{-a}+qe^a=1$. The inequality also holds conditional on the current audit occurring. Starting from zero, the chance of a crossing within a fresh excursion is at most $e^{-H}$ by stopping the exponential of the unreflected sum at the first return to zero or crossing, or the segment end. A fresh excursion can be charged to its first **audit**, including its first increment in this probability calculation. Summing over all potential first audits gives at most $pT e^{-H}$ expected false crossings of this kind. The initial inherited excursion when starting correct has crossing probability at most $e^{-h_0}$. When starting wrong, the first stretch instead costs at most $h_0+a$ in drift units.

Consequently with $I_t={\bf1}_{g_t\ne v_t}$,

$$
pa\,\mathbb E\sum_t I_t(1-2q_t)
\le h_0+a+(H+a)\big[S+e^{-h_0}+pT e^{-H}\big]
=(1+o(1))S\log x.
$$

Since $1-2q_t\ge1-2q$, the mistake bound follows. For the positive part, subtract the predictable drift $\sum_t I_t(1-2q_t)$ from $G$. The resulting martingale has second moment at most $\mathbb E M$, since the one-round difference is zero when correct and has magnitude one otherwise. The drift is nonnegative, so the additional cost is at most $\sqrt{\mathbb E M}=o(S\log x/p)$. The argument also covers the convention of scoring the probability mixture by integrating its loss, since a deterministic predictor suffices for this upper bound.

### Lower bound

Use independent flips of probability exactly $q$. Split the first $Sn$ rounds into $S$ blocks of length $n=\lfloor T/S\rfloor$. Each block has exactly one transition, the state before the first block being zero. The ending state alternates deterministically, so there is no extra switch to pay between blocks. Extend the last state to the horizon. A transition on the very first round costs no additional change.

Take fixed $\varepsilon\in(0,1/4)$ and write $z=pn$. In each block reserve the final round and put

$$h=\left\lfloor(1-2\varepsilon)\frac{\log z}{pD}\right\rfloor,\qquad
m=\left\lfloor(n-1)/h\right\rfloor.$$

Place $m$ disjoint windows of length $h$ before that last round. Independently for each block, switch on the final round with probability $\alpha=1/\log z$ (law $P_0$), and otherwise switch at the beginning of a uniformly chosen window (law $P_j$ given window $j$). This is a prior on deterministic admissible paths. All following comparisons can be made conditional on any previous history.

Let $A$ be the expected number of mistakes in the first $mh$ rounds of this block under $P_0$. If $\alpha A\ge h$ the required lower bound already holds. Otherwise let $U_j\in[0,h]$ count predictions of the new state during window $j$. We have $\sum_j\mathbb E_0 U_j=A<h/\alpha$. The log likelihood ratio $L_j$ of $P_j$ to $P_0$ through the end of that window has mean $hpD$ and variance at most $hpa^2$ under $P_j$. The only different data are the audited labels within that window. Learner randomization has the same conditional rule under the two laws. By Chebyshev's inequality,

$$\sup_j P_j\{L_j>(1-\varepsilon)\log z\}=o(1).$$

On the complementary event the likelihood ratio is at most $z^{1-\varepsilon}$. Thus

$$
\frac1m\sum_j\mathbb E_j U_j
\le \frac{z^{1-\varepsilon}}{m}A+o(h)
=o(h),
$$

since $m$ is of order $z/\log z$ and $\alpha=1/\log z$. The early-switch component therefore costs at least $(1-\alpha)(h-o(h))$ mistakes per block. Sum the conditional bounds and use $pn\sim x$. Letting $\varepsilon$ tend to zero proves the first lower equivalent. For this same law $\mathbb E(G)_+\ge\mathbb E G=(1-2q)\mathbb E M$, proving the second. All estimates depend on $p$ through $pn$ or $x$ up to vanishing rounding errors. This allows $p$ to shrink.

**Scope of the sharpening.** The general program proof is adaptive to the unknown number of changes. The sharp binary construction uses a threshold depending on $S$ and $pT$. The [adaptive extension](anytime/THEORY.md) removes those inputs and includes a compulsory comparative release test. Bounded noise relative to the complete past is a sufficient assumption used for the positive-part argument.


## 3. Which parts of the finite evidence results are standard?

| Project claim | Closest comparison and assessment |
|---|---|
| [DAG Theorem 1](dag/THEORY.md), scalarized Bellman recursion and randomization between at most two policies | [Walraven and Spaan, *Column Generation Algorithms for Constrained POMDPs*, equations (8)–(9), Theorems 2–3](https://www.erwinwalraven.nl/publications/column-generation-algorithms-for-constrained-pomdps.pdf) already use an LP over policies, a Lagrangian and sparse randomization. With a single agent and one constraint the two-policy fact is the same basic feasible solution argument. Put the acquired evidence and residual budget in the state, mask unaffordable actions, and use terminal reward $A$ and constraint cost $E-\delta A$. The hard budget needs no second average constraint. |
| Truncation by pairs of conflicting worlds | [Golovin, Krause and Ray](https://arxiv.org/abs/1010.3091) use edges between different equivalence classes for Bayesian test selection. The project's relaxation couples the two paths up to their first divergence and allows errors and abstention. It provides an upper bound on a selective value at a budget, with a computable truncation gap. The established edge-cut guarantee for identification cannot simply be transferred when identical complete reports can correspond to opposite labels. The specific relaxation deserves comparison against stronger formulations before a priority claim. |
| DAG Theorem 2, discrepancy weighted by visitation and value oscillation | A finite-history simulation lemma. Compare the model-mismatch analysis of [Lobel and Parr](https://arxiv.org/abs/2406.16249). The conditioning on the unobserved truth is useful analytically. Telescoping values and bounding expectation differences by total variation are standard. Simultaneous confidence control uses an explicit finite union over rows. |
| Risk validation after policy selection | [Geifman and El-Yaniv](https://arxiv.org/abs/1705.08500) already study high-confidence selective risk control. Simultaneous binomial limits over a finite frozen menu are an application. The limits hold on the validation population and do not identify an unseen change of population. |
| DAG Theorem 3, indistinguishability for the selective score | [Blackwell's comparison of experiments](https://doi.org/10.1525/9780520411586-009) concerns what can be attained across decision problems, allowing changes of decision rule. This project's discrepancy uses the **same** rule in two laws on a common labelled space. The criterion follows from tests supported on individual affordable cylinders and invertibility of a finite score matrix. The exceptional threshold is where that matrix loses the constant direction. |

In particular, for an affordable response vector write $d\in\mathbb R^k$ for the vector of joint mass differences by label. The selective-score differences of the $k$ possible answers on that cylinder are $[(1-\delta)\mathbf1\mathbf1^\top-I]d$. The eigenvalues are $-1$ on contrasts and $k(1-\delta)-1$ on constants. This proves the nontrivial direction of Theorem 3 directly, including why adding the coverage score removes the exceptional case. A relabelling of the sensor symbols can leave information value unchanged while changing the performance of a fixed rule. This distinction precludes claiming a general Blackwell equivalence theorem.

## 4. An exact price of adaptivity for validation

Take the setting of [DAG Section 7](dag/THEORY.md) with binary sensor responses, positive deterministic sensor prices and a hard budget allowing at most $b\ge1$ calls. For two laws $P,Q$ on common potential responses and labels, define

$$
d_{\rm ad}=\sup_{\pi\ {\rm adaptive}}\left|\mathbb E_{P,\pi} f-\mathbb E_{Q,\pi}f\right|,
\qquad
d_{\rm fix}=\sup_{\pi\ {\rm fixed\ set}}\left|\mathbb E_{P,\pi} f-\mathbb E_{Q,\pi}f\right|.
$$

A fixed-set policy chooses an affordable set before observing responses and may make any terminal decision using those responses. Assume the score $f(y,d)$ is zero for abstention. In particular $f={\bf1}_{\rm wrong\ and\ answered}-\delta{\bf1}_{\rm answered}$ has this property. Put $v=\max_{I\ {\rm affordable}}{\rm TV}(P_{Y,S_I},Q_{Y,S_I})$.

**Proposition.** For the selective score with $0\le\delta\le1$,

$$
d_{\rm fix}\le d_{\rm ad}\le\min\{1,2^{b-1}d_{\rm fix}\}
\le\min\{1,2^{b-1}v\}.
$$

The factor $2^{b-1}$ is the best possible uniform constant when prices may differ. In fact for every $v_0\in[0,1]$ there is a finite binary example with $v=d_{\rm fix}=v_0$ and $d_{\rm ad}=\min(1,2^{b-1}v_0)$.

**Upper bound.** Fix a deterministic policy tree. Cut it after $b-1$ calls, keeping earlier terminal nodes. The resulting frontier has at most $2^{b-1}$ nodes. For each node, query the entire set of sensors on its prefix and its one remaining sensor if there is a final call. This set is fixed and affordable. Abstain unless the prefix observations match the node. On a match output the original terminal decision, using the last response if required. The original score is exactly the sum of these fixed-set scores on each world since exactly one prefix matches. The triangle inequality proves the factor. Conditioning on the private random seed gives the same conclusion for randomized trees. The score has range of length one, so each fixed-set difference is at most $v$ and the adaptive discrepancy is at most one.

**Sharpness.** Write $m=2^{b-1}$. Use $b-1$ unit-price address bits encoding an index $J\in\{1,\ldots,m\}$ and $m$ independent fair payload bits $Z_i$, independent of $J$. Give every payload bit price $b$ and set the total budget to $2b-1$. At most one payload can be read. In law $P$ take $Y=Z_J$. In $Q$ independently complement that bit with probability $\lambda$. The sensor laws coincide. Query the address and then $Z_J$, always answering the latter. The absolute selective-score gap is $\lambda$, and the full labelled total variation is exactly $\lambda$.

A fixed set with no payload has zero labelled discrepancy. For one containing $Z_i$, conditional on $J\ne i$ the target remains fair under both laws and independent of the measured bits conditional on $J$. Thus its labelled total variation is at most $\lambda\Pr(J=i)$. Measuring the address and $Z_i$ and answering the latter on $J=i$ attains that difference. Hence $d_{\rm fix}=v=\lambda\max_i\Pr(J=i)$. For $v_0\le1/m$ choose a uniform address and $\lambda=mv_0$. For $v_0>1/m$ take $\lambda=1$ and any address distribution with largest mass $v_0$. This proves the entire envelope, including $b=1$. The argument also covers the exceptional score threshold in Theorem 3 because the two laws agree on sensor marginals.

**Equal prices.** With price one for every sensor, budget $b$, a uniform address and $\lambda=1$, a fixed set reads at most $b$ payloads. Outside their address set the labels are indistinguishable. Thus $v\le b/2^{b-1}$ while $d_{\rm ad}=1$. For equal prices this gives exponential growth up to a factor $b$. It does not assert the sharp finite-$b$ multiplier in that restricted model.

**Small exact checks.** For the unequal-price construction with uniform address and $\lambda=1$, enumeration gives the following table. For each affordable fixed set group sensor rows by their measured responses. In each group take the absolute difference of the counts of targets one and zero under $P$. Sum and divide by the total number of rows. This maximizes the score gap because $Q$ complements the label and leaves report probabilities unchanged. For adaptive evaluation recursively take the maximum of the same stopping imbalance and the sum of the two optimal child imbalances over feasible tests.

| Maximum calls | Sensor rows | Affordable sets | Fixed discrepancy | Adaptive discrepancy |
|---:|---:|---:|---:|---:|
| 1 | 2 | 2 | 1 | 1 |
| 2 | 8 | 6 | 1/2 | 1 |
| 3 | 64 | 20 | 1/4 | 1 |

The address mechanism is familiar from the [original benchmark](THEORY.md) and the broader literature on adaptive testing. Compare [Canonne and Gur](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.CCC.2017.27) on query complexity and [Hellerstein, Kletenik, Liu and Witter](https://arxiv.org/abs/2208.03810) on the cost of evaluating Boolean functions. The quantity here is the worst discrepancy between **two labelled laws at the same budget**, allowing abstention. The proof is short. Its usefulness lies in quantifying why nearly matching each affordable validation table can still permit a large change in the error of an adaptive policy.

## Publication judgment

The strongest candidates for independent review are the hard-cap binary equivalent in Section 2 and the exact discrepancy envelope in Section 4. The former has a very close stochastic filtering analogue. The latter follows from a decision-tree decomposition and may exist in other terminology. A paper centered only on the defective run-length code, constrained Bellman duality, or the error of an independent binary flip would have a weak priority case. None of the above supports a general claim about the accuracy of language models.

