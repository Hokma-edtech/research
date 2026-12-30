# Discovering correction rules from intermittent labels

[Study](README.md) · [Earlier gate bound](../relative-gate/THEORY.md) · [Algorithm](discover.py)

## 1. Rules, costs and information

Time indexes accepted predictions. Each round has a public context $Z_t$ and a base address. A fixed set of bits is checked by the base policy on that round. A correction $h(Z_t)$ specifies a mask on the remaining bits, ordered by confidence. The residual label $Y_t$ is the mask that would make the entire address correct. A fresh independent coin $A_t$ with probability $p>0$ reveals this label and the full loss vector only **after** release. The value for each predicted address comes from a common lookup table. The loss is the mean of the two indicators for an incorrect address and an incorrect value. Two proposals for the same address have identical loss.

Fix $J$ consecutive segments, including any initial stable period. Segment boundaries and generating rules are unknown to the learner. Conditional on the trained baseline and these fixed segment parameters, examples are independent, identically distributed within each segment, independent of the audit coins. The oracle uses the true segment rule $h^*$ from its first round. On each segment assume

$$\Pr(Y=h^*(Z)\mid Z)\ge 1-q,\qquad 0<q<1/2.$$

An oracle correction can still be wrong. Its loss is $\ell_t^*$. Each rule is constant or chooses between two of $L$ masks by thresholding one of $d$ deterministic scalar transforms of the public context. No assumption of independence between transforms is needed. The dictionary must be fixed independently of the block used to fit a rule. In the full experiment the 63 transforms are the nonempty square-free products of six inputs. Discovery selects the transform, threshold and two output masks. A rule outside this class is not covered by the discovery guarantee.

### 2. Expert entry and tracking

Slots have consecutive immutable identifiers. A rule fitted after round $t$ can be used from $t+1$ onward. Rules remain eligible. Initial weights are $\pi$ on the original slots. After the exponential update on audited losses, redistribute fraction $\gamma$ to a distribution $v_{t+1}$ supported on all slots available next round. New slots have zero previous posterior. Their initial mass is exactly $\gamma v_{t+1}(i)$. Take deterministic upper bound $K$ on total slots, lower bound $v_{\min}>0$ on active redistribution masses and positive initial minimum $\pi_{\min}$. Define

$$D=\log(1/\pi_{\min})+S\log(1/(\gamma v_{\min}))+(T-1)\log(1/(1-\gamma)).$$

On any realized stream a feasible path with at most $S$ switches has prior weight at least $e^{-D}$. Indeed, staying retains at least $1-\gamma$, and switching to an eligible slot receives at least $\gamma v_{\min}$. The forward recursion for the path partition sum is an algebraic identity on this stream, even for transitions based on completed audits. The identity does not grant new rules any past predictions.

For the [earlier general tracking bound](../relative-gate/THEORY.md), use $M=K\sum_{s=0}^S {T-1\choose s}(K-1)^s$ fixed slot strings. For the concentration argument only, assign a currently unavailable slot the loss of the frozen predictor. For any fixed string its loss is then determined before each current audit. The same martingale bound applies over all these strings. Restrict the pathwise comparison to feasible paths afterwards. Conditioning on the ultimately selected list of experts would not justify that argument. This extension controls tracking after admission even when the segment model is wrong. The following steps also account for the time before discovery.

## 3. A single audit block

On a block of $m\ge 2$ labelled examples in one segment, minimize empirical mask error over all constants and all splits at observed feature values. For every possible split, both leaf labels are empirical modes. Endpoints use the convention $\le$. Tied feature values cannot be separated. This search attains at most the empirical error of $h^*$ because a nonempty lower set can be represented by its largest observed value, with constants handling the empty cases.

Put $\rho(h)=\Pr(h(Z)\ne h^*(Z))$ for a fresh draw in the same segment. Define

$$\lambda=\tfrac12\log((1-q)/q),\quad c=1-2\sqrt{q(1-q)},\quad N_m=L+dmL^2.$$

**Lemma 1.** The selected rule satisfies

$$\mathbb E\rho(\widehat h_m)\le B_m=\min\left\{1,\frac{\log N_m+\lambda+1}{c(m-1)}\right\}.$$

For a fixed rule, let $X$ denote its zero-one residual error minus that of $h^*$. At a disagreement, $X=1$ with probability at least $1-q$ conditional on the context. Otherwise $X\ge-1$. At an agreement $X=0$. Hence $\mathbb E e^{-\lambda X}\le 1-c\rho(h)\le e^{-c\rho(h)}$.

Each possible empirical threshold is specified by a coordinate and one sample index. Fix this index, the coordinate and the two leaf labels. Condition only on that single anchor example. The remaining $m-1$ examples are independent of the resulting fixed rule. For the candidate to beat or tie $h^*$, their excess sum must be at most one because the anchor contributes at least minus one. Markov's inequality bounds the probability of this event together with $\rho(h)\ge r$ by $\exp(\lambda-c(m-1)r)$. Constants can use an arbitrary anchor. A union bound over $N_m$ choices followed by integration of the truncated tail yields the claim. Thresholds fitted at midpoints of two observations would require a different anchor count.

## 4. Cost before and after discovery

Use block sizes $m=m_0 2^k\le T$ with fixed $m_0\ge2$. For each size, partition the global sequence of completed audits into consecutive disjoint blocks of size $m$. Fit a rule on each completed block, including those that unknowingly straddle a change. The number of scales is $H$ and at most $\sum_m\lfloor T/m\rfloor<2T/m_0$ slots are added. The algorithm never receives segment boundaries.

**Lemma 2.** There is an eligible comparison path $j$ with at most $JH$ switches and expected cumulative disagreement with the oracle bounded by

$$C=\frac{J}{p}\left(2m_0+\sum_m 2m B_m\right).$$

To construct it for analysis, count $n$ audits strictly before the current round in its segment. Keep the previous incumbent, initially frozen, while $n<2m_0$. For $2m\le n<4m$ select the expert from the **first** globally aligned block of length $m$ lying wholly inside this segment. At most $m-1$ audits are skipped to reach the first aligned start. The next $m$ audits suffice, so the expert has already entered. No switch occurs merely because a new segment begins. There is at most one new selection per scale per segment.

Let $r_{j,t}$ indicate disagreement with the oracle address. The path uses fixed boundaries for analysis and earlier audit times, so $p\mathbb E\sum r_{j,t}=\mathbb E\sum A_t r_{j,t}$. Conditional on the audit schedule, every selected pure block has independent training data and is disjoint from each subsequent evaluation. On the audit clock the initial window costs at most $2m_0$ errors, and the window for scale $m$ contains at most $2m$ audited evaluations with expected disagreement at most $B_m$ each. Summing proves the bound. No independence across overlapping scales is required. A final incomplete window only reduces the count.

## 5. Fast bound through the release gate

For this part every expert on the path and in the learner's pool predicts a mask using only past observations and current $Z_t$, then applies it to the **same** checked base address. Thus address disagreement with the oracle depends only on the mask. The conditional probability that the oracle is correct given the past and $Z_t$ is at least $1-q$. This assumption suffices without conditioning on the entire address feature vector. An expert choosing different query positions, such as the ridge model in the earlier study, is excluded from this fast result.

Let $r_{i,t}$ indicate that expert $i$ disagrees with the oracle address. Set $r_{b,t}=\sum_i w_t(i)r_{i,t}$ for the background mixture. Write $b_t$ for its mixed loss and $f_t$ for frozen loss. Take learning rate $\eta>0$, and let the comparative alarm mixture assign mass $a>0$ to the factor $1+uA_t(f_t-b_t)$ with $0<u<1$. Activate the background after the mixture crosses $1/\alpha_r$, or earlier if an additional monitor fires. Assume the following constants are positive:

$$c_\eta=1-(1-q)e^{-\eta/2}-qe^\eta,\qquad
k_u=(1-q)\log(1+u/2)+q\log(1-u).$$

This holds for $q=.10$, $\eta=1.5$ and $u=.5$. Let $x=\log(1/(a\alpha_r))$. We bound regret for the released policy against the oracle, which knows all true rules from their first rounds.

**Theorem.** With $S=\min(T-1,JH)$, define

$$B=\frac{D/p+\eta C}{c_\eta},\qquad
F=\frac{(x+\log(1+u))/p+[u/(1-u)]B}{k_u}.$$

If $g_t$ denotes the released mixture loss, then

$$\mathbb E\left[\left(\sum_{t=1}^T(g_t-\ell_t^*)\right)_+\right]\le\min\{T,B+F\}.$$

**Background proof.** Shift losses by the oracle loss, which cancels in the normalized weights. Put $\Delta_{i,t}=\ell_t(i)-\ell_t^*$. When an expert disagrees and the oracle is correct, its excess is at least $1/2$. Otherwise excess is at least $-1$. On agreement it is identically zero. Conditional on the past and the context,

$$\mathbb E[e^{-\eta\Delta_{i,t}}]\le1-c_\eta r_{i,t}.$$

For the shifted normalizer $Z'_t=\sum_i w_t(i)e^{-\eta A_t\Delta_{i,t}}$, independence of the audit and $\log z\le z-1$ give $\mathbb E\log Z'_t\le-p c_\eta\mathbb E r_{b,t}$. The path expansion of Section 2 lower bounds the sum of log normalizers by $-D-\eta\sum_t A_t\Delta_{j_t,t}$ for the path of Lemma 2. Since $\Delta_{j_t,t}\le r_{j,t}$, taking expectations yields $\mathbb E\sum r_{b,t}\le B$.

**Release proof.** Let $H_t$ indicate no earlier activation. The function $d\mapsto\log(1+ud)$ is Lipschitz with constant $u/(1-u)$ on $[-1,1]$. Replacing $b_t$ by $\ell_t^*$ costs at most this constant times $r_{b,t}$. By the same correct-oracle event as above,

$$\mathbb E[\log(1+u A_t(f_t-b_t))\mid\mathrm{past},Z_t]
\ge p\left(k_u r_{f,t}-\frac{u}{1-u}r_{b,t}\right).$$

Through the activation round the sum of the individual log factors is at most $x+\log(1+u)$, including possible overshoot. Multiply by the predictable inclusion indicators and sum to get $\mathbb E\sum H_t r_{f,t}\le F$. Cumulative positive excess is bounded by total released disagreement, itself at most $\sum_t(H_t r_{f,t}+r_{b,t})$. This proves the theorem.

**Hindsight extension.** For each fixed slot string, the conditional exponential bound also gives $\mathbb E\exp(\eta\sum_t(\ell_t^*-\ell_t(j_t)))\le1$ by iteration, using the frozen prediction for unavailable slots. Summing over the $M$ strings and adding a constant one yields an expected maximum positive comparator advantage of at most $\log(M+1)/\eta$. Add this term to $B+F$ to bound expected positive regret against the best eligible hindsight path with at most $S$ switches.

**Rate.** With fixed dictionary size, label count, margin, initial pool, confidence levels and block minimum, use $\gamma=\min(1/2,(S+1)/T)$ and redistribution masses bounded below by an inverse polynomial in T. Then $D$, $\log(M+1)$ and $pC$ are $O(J\log^2(eT))$. For example $m B_m=O(\log(em))$ and there are logarithmically many scales. The expected cumulative positive regret is therefore

$$O\left(\frac{J\log^2(eT)}{p}\right).$$

It is sublinear if $J\log^2(eT)=o(pT)$. An upper bound on J may replace J in tuning. No extra information about change times is needed. At finite horizons the constants can make the numerical bound exceed T before truncation. The theorem is conditional on the class and margin assumptions. It cannot justify discovering an arbitrary missing mechanism.

## 6. What the class restriction buys

**Separation in the sign experiment.** Suppose that independent continuous symmetric coordinates are sampled anew each round. The correct mask takes two distinct values according to the sign of a product of $r$ distinct coordinates, possibly perturbed by an independent residual error via bitwise XOR. A threshold rule whose scalar input uses fewer than $r$ coordinates is independent of that sign conditional on the past. At least one independent fair sign remains unobserved by that rule. Even conditioning on the original residual error, the two required masks remain distinct and equiprobable. Each such predictor therefore has address error at least one half in the shifted segment. A mixture whose weights are fixed before seeing the current context inherits the bound by linearity. With independent fair table entries and address selection independent of the table, joint expected loss is at least $3/8$ on that segment. This applies to the shared-pairs control for $r\ge3$. It need not apply to a deeper tree, context-dependent gating, or the expert with a separate query plan.

**Additional adaptive slot.** One can add an expert which always uses the latest completed block of 32 audits, predicting the zero correction before the first block. This expert's identity is fixed even as its parameters change. Because its mask is predictable from the past and current public context, the fast proof continues to hold. Its addition does not alter the upper bound on the number of slots used in the code, which already budgets 17 initial slots. In the combined study this slot replaces the ridge expert.

**Checking the margin in simulation.** The initial residual on an accepted address is independent of the fresh context and its regime. The simulator applies the context correction to exactly the unchecked bits. Hence the residual after the correction equals the true mask with probability one minus the original address error, conditional on the context and fixed trained model. The analytic theorem assumes this probability bound. For the three original fitted models an independent check on 10,000 accepted addresses each gives simultaneous one-sided upper confidence limits below .05 on the original error, using binomial inversion with failure probability .01/3 per fit. This is a statistical check for the synthetic law. It cannot validate a conditional margin with arbitrary context dependence. The placebo and oblique cases are excluded from the realizable-class claim.
