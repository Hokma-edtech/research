# The cost of waiting for evidence before changing predictors

[Overview and experiments](README.md) · [Sharp minimax bounds](MINIMAX.md)

## 1. Protocol and objective

Fix a horizon $T$, audit probability $0<p\le 1$, and $K\ge 2$ experts including a frozen predictor $f$. At round $t$ the vector $\ell_t\in[0,1]^K$ gives all potential expert losses. Experts may use earlier audits. The policy chooses mixing weights from prior information, then the losses are generated, then a fresh independent coin $A_t\sim\mathrm{Bernoulli}(p)$ decides whether the full loss vector can be replayed. The analyst may see all losses for evaluation. The learner receives the vector only on audits. The audit coin is independent of the history and the current potential losses. This assumption rules out choosing audits from the observed current error without a correction.

Write $b_t=\langle w_t,\ell_t\rangle$ for the background tracker's mixture loss and $d_t=\ell_t(f)-b_t$ for the paired gap. Positive gaps favor switching. We evaluate mixed losses, equivalently integrating over a random expert draw when that draw does not affect the potential losses or future states. A gate releases the frozen predictor through the alarm round $\tau$ and the tracker from the following round. If there is no alarm set $\tau=\infty$. Hence

$$g_t=b_t+H_t d_t,\qquad H_t=\mathbf 1\{\tau\ge t\}.$$

The inclusion indicator is predictable. For a path $j=(j_1,\ldots,j_T)$ with at most $S$ expert changes, set $L_j=\sum_t\ell_t(j_t)$. Compare against the best such path in hindsight on the same realized expert states. The comparator cannot retrain an expert on a different set of audits. The regret is

$$R_T=\sum_{t=1}^T g_t-\min_j L_j.$$

We bound the expectation of its positive part. A tracker can outperform a restricted comparator, so a signed regret need not approach zero from below. The guarantee concerns accepted cases under a fixed acceptance mechanism. It does not price rejected cases or measure the cost of executing a tool.

## 2. An obstruction for absolute alarms

Consider any policy required to remain frozen through its first alarm. Suppose the chance of an alarm by $T$ is at most $\alpha$ whenever the frozen route error conditional on the past is at most $r_0$. Take iid frozen route errors of probability $r\in(0,r_0)$, a perfect challenger, and a fresh independent fair binary lookup table at each round. Joint loss is half the sum of the route and answer error indicators. Conditional on an incorrect route, two different table entries disagree with probability one half. Thus the mean frozen loss is $3r/4$. Since $H_t$ depends only on previous rounds, current frozen loss is independent of it. Post-alarm loss is nonnegative, and the comparator has zero loss. Therefore

$$\mathbb E R_T \ge \frac{3r}{4}\sum_t\Pr(\tau\ge t)\ge \frac{3r}{4}(1-\alpha)T.$$

At $r=.04$, $r_0=.05$, $\alpha=.05$, the lower bound is $0.0285T$, even with no comparator switches. This obstruction concerns the obligation to keep the frozen output until an absolute alarm. More expert training in the background alone cannot remove it.

**Realization in the earlier 17-expert protocol.** In the synthetic stress law all nine true bits are one. Five feature vectors are $0.1 e_1$, three are $3e_1$ and the last is $3e_1$ with probability .96 or $4e_2$ otherwise. Here $e_i$ are coordinate vectors and the interaction feature vanishes. For the model fitted with seed 17 the five weak rows are checked, the confidence product passes .90, and only the rare row is misclassified. The ridge model's initial scores are zero, ties predict one, and the updated Gram matrix stays diagonal with nonnegative right side. It remains perfect regardless of audits. The code checks these properties. This is a deliberately changed input law, outside the original Gaussian test population.

## 3. A comparative alarm

For $0<u<1$ define

$$W_t(u)=\prod_{s=1}^t(1+u A_s d_s),\qquad W_0(u)=1.$$

The comparative null is $\mathbb E[d_t\mid\mathcal F_{t-1}]\le 0$ every round, where $\mathcal F_{t-1}$ contains the past and any weights fixed before the example. Under this null the conditional expected factor is at most one. Each process and every fixed convex mixture of them is a nonnegative supermartingale. For a mixture with initial value one, stopping it at its first crossing of $1/\alpha_r$ or $T$ proves that the crossing probability is at most $\alpha_r$. The argument also covers $u=1$ with possible zero wealth.

The comparative null differs from the absolute route-risk null. The dual rule triggers at the earlier of the two alarms, each run at level .025 in the experiments. Under **both** nulls the probability of activation is at most .05 by a union bound. Under the absolute null alone the comparative alarm may correctly detect a better alternative. No guarantee of post-switch safety follows.

### Lemma 1. Cost of activation

Let the mixture assign mass $a>0$ to $u=\tanh h$ for $h>0$. Set $x=\log(1/(a\alpha_r))$ and $N_T=\sum_t A_t$. For this alarm or any earlier adapted alarm,

$$\sum_t H_t A_t d_t \le \frac{x+N_T\log\cosh h}{h}+1.$$

**Proof.** By the chord of the concave function $z\mapsto\log(1+uz)$ on $[-1,1]$,

$$\log(1+uz)\ge hz-\log\cosh h.$$

Before the crossing, the individual log wealth is less than $x$. Sum the chord inequality over the audited rounds strictly before the alarm, then add at most one for the alarm round. If there is no alarm the same argument works through $T$. This proves the pathwise inequality. It uses no stochastic assumption on the gaps.

Predictability gives $\mathbb E\sum H_t A_t d_t=p\mathbb E\sum H_t d_t$. Hence

$$\mathbb E\sum H_t d_t\le\frac{x+pT\log\cosh h}{ph}+\frac1p.$$

The left side here is signed. Section 4 handles positive regret without taking a positive part across this expectation.

### Optimizing the boundary

Use natural logarithms. Define

$$I(u)=\frac{1+u}{2}\log(1+u)+\frac{1-u}{2}\log(1-u),\qquad
r(z)=I^{-1}(\min\{z,\log 2\})$$

on $[0,1]$ for $I$, with $0\log 0=0$. Since $I'(u)=\operatorname{atanh}(u)$ and $I(\tanh h)=h\tanh h-\log\cosh h$, the minimizing finite $h$ satisfies $I(\tanh h)=x/(pT)$ when $x<pT\log 2$. This gives the bound $T r(x/(pT))+1/p$. For $x\ge pT\log 2$ use the trivial bound $T$. The implementation gives half the mixture mass to the optimized component and a quarter each to .5 and .9.

## 4. Tracking under replayable random audits

Use a positive initial distribution $\pi$, positive redistribution distribution $v$, share $0<\gamma<1$ and learning rate $\eta>0$. At each round update

$$u_t(i)=\frac{w_t(i)\exp(-\eta A_t\ell_t(i))}{\sum_k w_t(k)\exp(-\eta A_t\ell_t(k))},\qquad
w_{t+1}=(1-\gamma)u_t+\gamma v.$$

Set

$$M=K\sum_{s=0}^S {T-1\choose s}(K-1)^s,\qquad
D=\log\frac{1}{\min_i\pi_i}+S\log\frac{1}{\gamma\min_i v_i}+(T-1)\log\frac1{1-\gamma}.$$

Let $B=\log(M+1)$ and $c_p=\max(p,1-p)$ for $p<1$, with $c_1=0$.

**Theorem 1.** For arbitrary nonanticipating loss vectors under the protocol in Section 1, the optimized comparative gate, including its dual version, satisfies

$$
\mathbb E[(R_T)_+]\le \min\left\{T,
\frac{D}{p\eta}+\frac{\eta T}{8}
+T r\left(\frac{x}{pT}\right)+\frac1p
+\frac{\sqrt{2Tp(1-p)B}+c_p B/3}{p}\right\}.
$$

This bound is unconditional on the two alarm nulls.

**Proof.** Assign path prior $\pi$ at the first round and transition probabilities $(1-\gamma)\mathbf 1\{i=j\}+\gamma v_j$. Every eligible path has prior at least $e^{-D}$. Summation of exponential path weights over their last states gives the displayed update by induction. Lower-bound the partition function by the contribution of one path. Upper-bound its log by summing the conditional log normalizers, each at most $-\eta A_t b_t+\eta^2 A_t/8$ by Hoeffding's lemma. This is an algebraic inequality for realized losses. For every eligible path simultaneously,

$$\sum_t A_t(b_t-\ell_t(j_t))\le D/\eta+\eta N_T/8.$$

Add Lemma 1 to obtain a nonnegative common upper bound $U$ on every audited regret. For each fixed path write

$$Z_j=\sum_t(p-A_t)(g_t-\ell_t(j_t)).$$

Even when the eventual best path depends on audits, for **each fixed** path the increments have conditional mean zero, absolute value at most $c_p$ and conditional variance at most $p(1-p)$. This follows by conditioning first on all current potential losses and then averaging the fresh audit coin. Consequently

$$p(R_T)_+\le U+\max(0,\max_j Z_j).$$

For $p<1$, the exponential series and $k!\ge 2\,3^{k-2}$ for $k\ge2$ give the conditional log moment bound $\lambda^2p(1-p)/(2(1-\lambda c_p/3))$ for $0<\lambda<3/c_p$. Iterate, sum exponential moments over the $M$ paths and the added zero, and apply Jensen. With $V=Tp(1-p)$ the expected maximum is at most

$$\inf_{0<\lambda<3/c_p}\left[ B/\lambda+\frac{\lambda V}{2(1-\lambda c_p/3)}\right]
=\sqrt{2VB}+c_p B/3.$$

For $p=1$ the correction vanishes identically. Taking expectations of $U$ uses $\mathbb E N_T=pT$. Substitution of the optimized boundary gives the theorem in the unsaturated case. In the saturated case the minimum is $T$, valid directly. This also proves the result for the earlier of the comparative and absolute alarms.

**Corollary.** For a sequence of horizons, take $\eta=\sqrt{8D/(pT)}$. If

$$D+\log(M+1)+x=o(pT),$$

then $\mathbb E[(R_T)_+]/T\to 0$. Indeed the tracking terms combine to $\sqrt{DT/(2p)}$, and $I(u)\ge u^2/2$ by its second derivative. All other terms divided by $T$ vanish. In particular $\limsup\mathbb E[R_T]/T\le0$. The expected audit fraction may itself vanish. For fixed $K$, fixed positive priors and $S=o(T)$, setting $\gamma=\min(1/2,(S+1)/T)$ gives both $D$ and $\log(M+1)$ of order at most $(S+1)\log(eKT/(S+1))$ by the binomial bound. With fixed $S$ and confidence, $p=T^{-1/2}$ suffices. The simulations use $p=1/4$. A fixed positive redistribution rate alone does not give this corollary.

The result controls excess relative to a restricted family, even if every member makes frequent errors. The initial theorem for the absolute-only trigger remains subject to Section 2.

## 5. Why the signed limit is a different question

The exact assertion $\mathbb E[R_T]/T\to0$ for **every** environment with a fixed comparison class is too strong. Here is a sequence of deterministic loss vectors in the abstract protocol. Let T be divisible by three and take two experts, with losses (0,1), (1,0), (0,1) on the successive thirds. Use the comparative algorithm tuned for one switch, fixed p, fixed significance level and fixed positive priors. The optimal path with at most one switch loses exactly $T/3$ by direct inspection. The optimal two-switch path loses zero.

Apply the same proof to the implemented algorithm against two-switch paths. Only the path count and log prior bound in the proof change. The original one-switch learning rate still has order $\sqrt{\log(T)/T}$, and both log path bounds remain $O(\log T)$. Thus the algorithm's expected total loss is $o(T)$. Against the one-switch comparator its expected signed regret divided by T tends to $-1/3$. This improvement over the comparator explains the positive-part formulation. In contrast, the worst-case expected signed regret divided by T does tend to zero under the corollary's conditions, since the all-zero loss sequence gives a lower bound of zero on the supremum.
