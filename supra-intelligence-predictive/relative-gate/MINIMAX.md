# Sharp asymptotic cost of waiting for a comparative alarm

[Definitions and tracking proof](THEORY.md) · [Experiments](README.md)

## 1. Problem class

Consider two predictors and a gap $d_t=\ell_t(f)-\ell_t(c)\in[-1,1]$ between a frozen predictor and a challenger. A policy must use the frozen predictor through the alarm and then use the challenger. Only the audit coin and, if audited, the two losses are observed after each prediction. Private independent randomization is allowed. A policy has level $\alpha$ if it activates by $T$ with probability at most $\alpha$ under every law satisfying $\mathbb E[d_t\mid\mathcal F_{t-1}]\le0$ for every round. For the worst-case evaluation the gap law can be any nonanticipating law respecting the independent Bernoulli audit protocol.

Define the minimax **signed expected waiting cost**

$$V(T,p,\alpha)=\inf_{\tau\text{ of level }\alpha}\ \sup_P
\mathbb E_P\sum_{t=1}^T \mathbf 1\{\tau\ge t\}d_t.$$

This is a constrained first-switch problem. An unrestricted policy that can change immediately without evidence would have another minimax objective. The lower bounds require a class containing examples with no informative side observations. In particular they do not imply minimax optimality on the specific 17-expert simulator.

## 2. Finite-sample sandwich

Let $x=\log(1/\alpha)$ and $u=r(x/(pT))$ with the capped inverse of the binary divergence defined in [the main note](THEORY.md). For any $0<\varepsilon<1$, take $\mu=(1-\varepsilon)u$, let $m=pT I(\mu)$, and let

$$v=T\left[p\left(\frac{1+\mu}{2}\log^2(1+\mu)+
\frac{1-\mu}{2}\log^2(1-\mu)\right)-p^2 I(\mu)^2\right].$$

For any $m<z<x$,

$$
T\mu\left[1-e^{z-x}-\frac{v}{v+(z-m)^2}\right]_+
\le V(T,p,\alpha)
\le \min\{T,Tu+1/p\}.
$$

**Upper bound.** Use the single optimized bet from Lemma 1 with mass one. When $u=1$ never activating already costs at most $T$.

**Lower bound.** Under the null the signs $d_t$ are iid uniform on $\{-1,1\}$. Under the alternative they are iid signs with mean $\mu$. In both worlds let the two losses be $(1+d_t)/2$ and $(1-d_t)/2$, respectively. The audit flags and private random bits have the same law. Even if the alarm occurs early we may generate a complete stream of potential audits since the decision event is measurable in that larger experiment.

The log likelihood ratio of the entire observed stream is

$$Z=\sum_t A_t\log(1+\mu d_t).$$

Under the alternative its mean and variance are precisely $m$ and $v$. For the event $E=\{\tau\le T\}$, split at $z$. On $Z\le z$ the likelihood ratio is at most $e^z$. On $Z>z$ apply the one-sided variance bound (Cantelli's inequality). This gives

$$P_\mu(E)\le e^z P_0(E)+P_\mu(Z>z)
\le e^{z-x}+\frac{v}{v+(z-m)^2}.$$

Since the current sign is independent of whether the policy is still frozen at the start of the round, expected waiting cost equals $\mu\sum_t P_\mu(\tau\ge t)$, at least $T\mu(1-P_\mu(E))$. This proves the lower bound. For fixed $x$ the sandwich can be loose.

## 3. First-order constant and audit scarcity

**Theorem 2.** Along any sequence $T\to\infty$ with $0<p_T\le1$ and $x_T=\log(1/\alpha_T)\to\infty$,

$$\frac{V(T,p_T,\alpha_T)}{T\,r(x_T/(p_T T))}\longrightarrow 1.$$

**Proof.** Suppress subscripts. In the unsaturated case the relative overshoot in the upper bound is $1/(pTu)=I(u)/(xu)\le\log(2)/x$ by convexity. Saturation already gives the upper bound $T=Tu$. For the lower bound fix $\varepsilon>0$ less than one. By convexity $m\le(1-\varepsilon)x$ even at saturation. Also $pT\mu^2\le 2x$ since $I(u)\ge u^2/2$. The logarithms in the variance are bounded in absolute value by $\mu/\varepsilon$ using the mean value theorem, so $v\le 2x/\varepsilon^2$. Take $z=(1-\varepsilon/2)x$. The two penalties in the square bracket are at most $e^{-\varepsilon x/2}$ and $8/(\varepsilon^4 x)$. Thus the lower limit of the ratio is at least $1-\varepsilon$. Send $\varepsilon$ to zero.

Three regimes follow, always with $x_T\to\infty$.

* If $x_T=o(p_T T)$, the expansion $I(u)=u^2/2+O(u^4)$ gives $V\sim\sqrt{2Tx_T/p_T}$.
* If $x_T/(p_T T)\to c\in(0,\log 2)$, then $V/T\to I^{-1}(c)$.
* If $\liminf x_T/(p_T T)\ge\log 2$, then $V/T\to1$.

The sharp constant concerns vanishing false-alarm probabilities. The fixed 5% simulations in the overview test the finite-horizon policy and do not establish that constant empirically.

## 4. Lift to tracking with a frozen start

Define the analogous minimax value $V_{\rm tr}$ for the **expected positive part** of regret against $M$ paths of at most $S$ changes. Require frozen output through the alarm, then allow any predictable mixture over the experts. Require level $\alpha$ whenever the frozen expert is conditionally no worse in expected loss than every individual expert. The loss law is allowed to contain duplicate challengers. We keep the audit-only feedback and use the comparative gate alone.

**Corollary.** If $x\to\infty$ and $D+\log(M+1)=o(x)$ for the priors and shares in Theorem 1, then $V_{\rm tr}\sim T r(x/(pT))$.

For the lower bound duplicate the challenger of Section 2 across all non-frozen experts. The fair-sign world satisfies the tracking null. Under the biased alternative any predictable post-alarm mixture has nonnegative expected excess over always using the challenger. The best path is at least as good as that fixed challenger, and taking a positive part only increases expected regret. The lower bound therefore persists.

For the upper bound the comparative null of the mixture follows from the individual inequalities and predictable weights. Apply Theorem 1 with mass one and optimized learning rate. In the unsaturated case $pT u^2\ge x/\log 2$, since $I(u)\le (\log 2)u^2$. To see the last inequality, expand $I(u)=\sum_{k\ge1} u^{2k}/(2k(2k-1))$ for $u<1$ and use continuity at one. Dividing the extra tracking and sampling terms by $Tu$ gives quantities of order at most $\sqrt{D/x}+\sqrt{\log(M+1)/x}+\log(M+1)/x+1/x$, which vanish. The saturated case follows from the trivial upper bound. This corollary does not require the dual rule to have level $\alpha$ under the comparative null alone.
