# Sharp binary tracking with a compulsory comparative test

[Algorithm](track.py) · [Experiments](README.md) · [Known-parameter bounds and historical comparison](../PRIOR_ART.md)

## The problem

Fix an unknown $0<q<1/2$. A deterministic sequence $v_{1:T}$ has at most $S$ changes. Predict a bit before observing anything new. Nature produces $Y_t$, with flip probability $q_t=\Pr(Y_t\ne v_t\mid\mathcal F_{t-1})\le q$. The complete past includes unrevealed labels. A fresh independent Bernoulli coin $A_t$ of parameter $0<p\le1$ reveals $Y_t$ after prediction. Predictions do not affect the data. There are no other signals. A forecast $z\in[0,1]$ is mass on one, with integrated zero-one loss $\ell(z,y)=|z-y|$. Let

$$
 M=\sum_{t=1}^T |z_t-v_t|,\qquad
 G=\sum_{t=1}^T(\ell(z_t,Y_t)-\ell(v_t,Y_t)).
$$

A public prediction must remain at zero through the first crossing of a comparative test, then use the background forecast $b_t$. Crossing must have probability at most $\alpha$ over all time under **any** law satisfying
$\mathbb E[A_t(\ell(0,Y_t)-\ell(b_t,Y_t))\mid\mathcal F_{t-1}]\le0$
at each step. Here $\alpha\in(0,1)$ is fixed. This guarantee concerns an advantage over zero. It gives no absolute error certificate.

### Theorem

One procedure, supplied only $\alpha$, attains both minimax equivalents for $S\ge1$, $x=pT/S\to\infty$, $a=\log((1-q)/q)$, $c=1-2q$,

$$
\inf_{\text{admissible}}\sup\mathbb E M\sim\frac{S\log x}{pca},
\qquad
\inf_{\text{admissible}}\sup\mathbb E G_+\sim\frac{S\log x}{pa}.
$$

The suprema range over the paths and noise laws above. The same procedure gives order $\min(T,1/p)$ for each loss when $S=0$, with constants allowed to depend on $q,\alpha$. No spacing condition is imposed. The equivalents hold along every indicated sequence for a fixed $q$, including shrinking $p$. No uniform assertion is made as $q$ approaches an endpoint.

## 1. Background learner

Use the multiple-rate Prod rule of [Gaillard, Stoltz and van Erven (2014)](https://proceedings.mlr.press/v35/gaillard14.html) with delayed entry. Include permanent zero with initial weight $1/2$ and rate $1/2$. For $j=1,2,\ldots$ set

$$
H_j=\exp(2\sqrt j-1),\quad m_j=5+\lceil\sqrt j\rceil,\quad
\eta_j=\min(1/2,H_j^{-1/2}).
$$

Level $j$ enters **after** $\lfloor\sqrt{H_j}\rfloor$ audits. It contains constants zero and one, and one detector for each $q'=k/(2m_j)$, $1\le k<m_j$. Give each weight $1/[2j(j+1)(m_j+1)]$. Dormant weights are unchanged. A detector starts at guess zero with score $H_j-\sqrt{H_j}$. On each subsequent audit add $a'=\log((1-q')/q')$ for a mistake against $Y_t$ or subtract $a'$ for a match, then reflect at zero. At $H_j$ or above flip the guess for the next prediction and reset the score to zero. The audit that wakes a detector is excluded from its data.

For active experts $i$ with guesses $g_{it}$, weights $w_i$ and rates $\eta_i$, use

$$
 b_t=\frac{\sum_i w_i\eta_i g_{it}}{\sum_i w_i\eta_i},\qquad
 w_i\gets w_i[1+\eta_i A_t(\ell(b_t,Y_t)-\ell(g_{it},Y_t))].
$$

Weights are positive and sum to one including sleepers by cancellation. After $N$ audits an active level satisfies $\sqrt j<\log(N+1)+1/2$. Hence only $O(1+\log^3(N+1))$ experts are active. Between audits the forecast is unchanged.

For any predictable forecast $z$ write $r_t(z)=|z_t-v_t|$, $d_t=1-2q_t\ge c$ and $R(z)=\mathbb E\sum_t d_t r_t(z)$. A subscript on $R$ restricts its sum to the indicated predictable rounds. The conditional expected loss difference of $b$ and $g_i$ is $d_t(r_t(b)-r_t(g_i))$. The squared loss difference is bounded by $r_t(b)+r_t(g_i)$, by the triangle inequality and losses in $[0,1]$. Apply $\log(1+s)\ge s-s^2$ for $|s|\le1/2$ to the updates of expert $i$ with prior $\pi_i$. Since $w_i\le1$, independence of the audit gives, on its active rounds $I$,

$$
 (1-\eta_i/c)R_I(b)\le
 (1+\eta_i/c)R_I(g_i)+\frac{\log(1/\pi_i)}{p\eta_i}. \tag{1}
$$

## 2. A near-optimal specialist is active in time

Take the least $j$ with $H=H_j\ge L+\sqrt L$, $L=\log x$. Successive ratios tend to one. Thus $H\sim L$ and $j\sim(\log L)^2/4$. Take $k=\lceil2m_jq\rceil$, eventually admissible, so $q'\ge q$ and $a'\to a$. These choices occur only in the proof. Before entry expected loss against the state is at most $\sqrt H/p$, by the mean waiting time for the required audits, also under horizon truncation.

Condition on the entry history. At most $S$ switches remain. For a correct guess the conditional exponential moment on an audit is bounded by $(1-q')e^{-a'}+q'e^{a'}=1$. For a wrong guess the conditional unreflected drift per round is $pa'd_t$. The excursion argument in [Section 2](../PRIOR_ART.md) applies. A wrong stretch starting at score $s$ costs at most $(H+a'-s)/(pa')$ in expected drift-weighted mistakes by summing increments up to its end. Allow one inherited stretch per change. The initial wrong guess costs at most $(\sqrt H+a')/(pa')$. The initial correct excursion triggers falsely with probability at most $e^{-\sqrt H}$. A new excursion from zero can start only on an audit, and its crossing probability while correct, including the starting increment, is at most $e^{-H}$. Thus

$$
 R_I(g_i)\le
 \frac{\sqrt H+a'+(H+a')(S+e^{-\sqrt H}+pT e^{-H})}{pa'}.
$$

Here $pT e^{-H}\le S e^{-\sqrt L}$. The rate $\eta_i\sim L^{-1/2}$ eventually satisfies $\eta_i<c$. Since $\log(1/\pi_i)=O(\log j)$, the overhead in (1) is $o(L/p)$. Including the waiting time yields $R(b)\le(1+o(1))SL/(pa)$.

## 3. Public release

For each $r\ge1$ let $\rho_r=1/[r(r+1)]$, $u_r=1/(r+1)$. Start capital $W_r=1$ after $2^{r-1}$ completed audits. On subsequent rounds, until and including the crossing, multiply by

$$
 1+u_r A_t(\ell(0,Y_t)-\ell(b_t,Y_t)).
$$

Cross when $\sum_r\rho_r W_r\ge1/\alpha$. With $m$ active terms add exactly $1/(m+1)$ for sleepers. Under the comparative null the sum is a nonnegative supermartingale of initial value one by predictable entry and nonnegative summation. Ville's inequality gives the required anytime probability. The crossing audit still belongs to the frozen period.

Let $z$ denote the public forecast. Up to crossing or the horizon, each capital is at most $(1+u_r)/(\alpha\rho_r)$, since immediately before a crossing its weighted contribution is below $1/\alpha$. Apply the log inequality as in (1) to the predictable set of rounds when term $r$ is awake and the public forecast is still frozen. The preceding waiting cost is at most $2^{r-1}/p$. After crossing $z=b$. Hence

$$
 R(z)\le R(b)+\frac{2^{r-1}}p+
 \frac{\log((1+u_r)/(\alpha\rho_r))}{pu_r}
 +\frac{u_r}{c}\big(R(z)+R(b)\big).
$$

Take $r=\max(1,\lfloor\frac12\log_2 L\rfloor)$. Then $u_r\to0$ and the two additive costs are $o(L/p)$. This proves the desired bound on $R(z)$.

Since $\mathbb EM\le R(z)/c$ and the centered loss differences form martingale differences with summed second moments at most $\mathbb EM$, one has $\mathbb E G_+\le R(z)+\sqrt{\mathbb EM}$. The latter square-root cost is negligible. The [block lower bound](../PRIOR_ART.md) holds even without a gate and with known parameters. It applies to fractional predictions by counting predicted mass in each window. These two bounds prove the equivalents.

For no switches choose the correct constant at any fixed level with $\eta_j<c/2$, then a fixed bettor with $u_r<c/2$. Both waiting costs and both overheads are $O_{q,\alpha}(1/p)$ and the constant has zero state loss. The trivial bound $T$ also holds. A uniform initial state with no flips costs half a mistake per round through the first audit, in expectation $(1-(1-p)^T)/(2p)$, proving matching order for both losses.

The proof uses real arithmetic. The implementation uses floating point. Earlier Markov filtering and switching results are discussed in the [priority review](../PRIOR_ART.md). A first-order constant for general changing programs or a priority claim would require additional work.
