# Buying evidence about an unlabelled population

[Experiment](README.md) · [Finite calibration](certified.py) · [Known-law calculation](information.py) · [Archived repository check](../drift/README.md)

An episode consists of a public context, a potential table of reports and a binary label. A fixed, adaptive decision tree can inspect only reports whose total cost along its realized path is at most $B$. A deployment policy then answers or abstains. Diagnostic episodes are separate. The target draws each episode independently from $P_w=(1-w)P_A+wP_B$, for an unknown $w\in[0,1]$. **This assumption covers the joint law, including the unobserved target label.** Matching visible frequencies alone does not establish it.

Related work on recovering weights and controlling uncertainty under label shift includes [Lipton, Wang and Smola](https://proceedings.mlr.press/v80/lipton18a.html) and [Podkopaev and Ramdas](https://proceedings.mlr.press/v161/podkopaev21a.html). Here the mixture component is an environment. It can change both the report and the label law.

## 1. Finite calibration with historical labels

Fix two binary probes and twelve deployment policies before calibration. They may be learned using separate data. A probe $\phi$ maps the public context and affordable transcript to zero or one. For interval estimates $[l_j,u_j]$ of its probability in environment $j=A,B,T$, retain exactly the $w\in[0,1]$ satisfying

$$
 (1-w)l_A+wl_B\le u_T,\qquad
 (1-w)u_A+wu_B\ge l_T .
$$

Indeed the image of the two source intervals at fixed $w$ is the interval between the two affine expressions. This is the exact projection for these rectangular bounds. An empty region forces abstention. With no target observation use $[0,1]$.

For policy $i$ and source $j$, let $C_{ij}$ be coverage and $R_{ij}$ risk conditional on answering. Set $G_{ij}=\Pr_j(\text{answered and wrong})-\delta C_{ij}$. Let $c^-,c^+$ bracket coverage and $r^+$ upper bound risk (one when no answers are inspected). Then

$$
 G_{ij}\le g^+_{ij}=\max\{c^-_{ij}(r^+_{ij}-\delta),\,c^+_{ij}(r^+_{ij}-\delta)\}.
$$

This holds also when coverage is zero. Write $c_i^-(w),g_i^+(w)$ for linear interpolation of these bounds across sources. Draw one policy independently at the beginning of each deployment episode with probabilities $\lambda_i$. Maximize $L$ over the simplex subject to, at both endpoints $v$ of the retained interval,

$$
 \sum_i\lambda_i c_i^-(v)\ge L,\qquad
 \sum_i\lambda_i g_i^+(v)+\epsilon\le0 .
$$

Here $\epsilon=0$ for the specified model. An optional sensitivity analysis permits arbitrary label changes on a set of probability at most $\epsilon$, leaving reports and the context fixed. Such a modification preserves coverage and increases wrong-answer probability by at most $\epsilon$. The implementation slightly tightens the second constraint and checks both endpoints again. If infeasible it abstains throughout. Adding independent complete abstention cannot repair a positive score under the model. The sensitivity correction is sufficient and can be conservative.

**Guarantee.** With probability at least 0.95 over calibration and diagnostic samples, every reported positive $L$ is a lower coverage bound and the corresponding risk is at most $\delta$, simultaneously for all five target experiments and each reported diagnostic choice, under the stated respective assumptions.

**Proof.** For each source, conditional on the number answering, errors among answered iid episodes are binomial. Use exact one-sided binomial inversion with tail $0.05/100$ for eight historical probe limits, 72 historical policy limits and 20 target probe limits. A union bound does not require independence across policies or probes. On this event the true weight belongs to the projected interval for each probe. Both constraints extend to the full interval by affinity. The true unnormalized score is bounded above by the second left side. Divide by actual coverage when $L>0$. This proof is simultaneous over policy mixtures and sensitivity radii since no new estimated probability is used. It controls performance on the target population. A particular finite deployment may fluctuate.

### Training the probe

Write $a_h,b_h$ for the two source masses of a transcript prefix $h$, including its public context. Stopping earns $(b_h-a_h)_+$. Querying an affordable sensor earns the sum of its child values, with the price removed from the remaining budget. Take the maximum recursively and add over public contexts. For a fixed tree the sum of positive differences at leaves equals total variation of transcript distributions. Marking exactly those leaves produces a single bit attaining it. Backward induction proves optimality on the supplied masses. In the experiment these are estimates from separate training episodes, so the optimality concerns training separation. Independent validation handles selection. The bit does not generally minimize uncertainty in $w$.

## 2. Sharp cost of estimating the mixture from affordable transcripts

Now assume source **report** laws are known and have common support on a finite space. No labels are queried. Take a finite collection of all admissible deterministic diagnostic trees, including context-dependent actions, and use the entire resulting transcript. Between independent episodes the choice of tree may depend on past observations and independent private randomness. Denote the terminal masses for tree $d$ by $a_{dh},b_{dh}$, omit common zeros and write

$$
 D_{dh}=b_{dh}-a_{dh},\quad m_{dh}(w)=a_{dh}+wD_{dh},\quad
 I_d(w)=\sum_h\frac{D_{dh}^2}{m_{dh}(w)},\qquad
 I_*=\min_{w\in[0,1]}\max_d I_d(w).
$$

$I_d$ is Fisher information in one transcript. The same backward induction with terminal reward $D_h^2/m_h(w)$ computes the pointwise maximum. If $I_*=0$, every affordable transcript has identical laws under both sources and the minimax squared error is exactly $1/4$ by comparing endpoints.

**Theorem.** For $I_*>0$, among real-valued estimators unbiased for every $w$, the minimax mean squared error for $N$ episodes equals $1/(NI_*)$ **for every $N$**. Among all estimators the minimax risk is asymptotic to $1/(NI_*)$. Both upper bounds require at most two trees, mixed with fixed probabilities independently of past episodes. The lower bounds allow adaptation between episodes.

**Proof of attainment.** Each $I_d$ is differentiable and convex. Let $s$ minimize the upper envelope. Among the trees attaining the maximum at $s$, choose a mixture with average derivative $g$ satisfying $(w-s)g\ge0$ for all $w$. At an interior minimum the smallest and largest active derivatives straddle zero by the left and right derivatives of a finite maximum. Mix the corresponding two trees to obtain zero. At zero choose an active nonnegative derivative and at one a nonpositive one. With the chosen tree and leaf observed, set $Z=D_{dh}/m_{dh}(s)$. Direct summation gives

$$
 \mathbb E_w Z=(w-s)I_*,\qquad
 \mathbb E_w Z^2=I_*-(w-s)g\le I_*,
$$

since $I'_d(s)=-\sum_h D_{dh}^3/m_{dh}(s)^2$. Thus $s+\bar Z/I_*$ is unbiased and has variance at most $1/(NI_*)$, with equality at $s$. Clipping to $[0,1]$ only improves squared error and can introduce bias.

**Proof of optimality.** Include the design's independent random seed in the experiment. Conditional on past transcripts and this seed the next tree is fixed. Its likelihood score has conditional mean zero and second moment at most $F(w)=\max_d I_d(w)$. Summing the orthogonal scores gives total information at most $NF(w)$. Differentiating unbiasedness at $s$ yields covariance one between error and total score, including by a one-sided derivative at either endpoint. Common support and the finite tree and horizon permit differentiation of the finite transcript sum after conditioning on the seed. Cauchy–Schwarz gives the claimed finite lower bound.

For arbitrary estimators we can restrict to clipped ones. Use a smooth prior density $f$ supported in an interior interval where $F\le I_*+\xi$, possible by continuity for any $\xi>0$, including when $s$ is an endpoint. A rescaled squared sine on such an interval vanishes at both ends and has finite $J_f=\int (f')^2/f$. Integration by parts gives expectation one for the error times the joint score, the latter equal to the data score plus $f'/f$. Their cross term has mean zero. Cauchy–Schwarz now bounds worst-case risk below by

$$
 \frac1{N(I_*+\xi)+J_f}.
$$

First send $N$ to infinity, then $\xi$ to zero. This is the scalar [van Trees argument](https://www.stat.yale.edu/~pollard/Courses/610.fall2014/Handouts/vanTrees.pdf). The theorem is about **which reports to buy** when a choice of experiments is available. Minimax mixture estimation with one fixed experiment has a substantial history, including [the 1987 JASA article and its discussion of Boes](https://doi.org/10.1080/01621459.1987.10478433). Priority for the design result is unverified.

### Numerical check

The [calculation](information.py) bisects the derivative sign, using an optimizing tree at each midpoint. The two bracketing trees can have slightly different centers $s_i$. For each, use the unbiased estimate $s_i+Z_i/I_i(s_i)$, weighting the two estimates by random tree selection. Its conditional variance is bounded by $\mathbb E_w Z_i^2/I_i(s_i)^2$, affine in $w$. Maximizing the averaged upper bound at the endpoints gives a feasible upper bound on $N$ times worst-case risk. Conversely $1/F(w)$ at any trial point bounds $1/I_*$ from below. The [archived numbers](information.json) agree at 4.9202221 after rounding. These are floating-point checks. When derivatives are nearly zero both bracketing trees can coincide and the mixing weight has no substantive meaning. The known-law result gives no confidence guarantee for plug-in sensor tables. Section 1 uses a separate finite calibration procedure.
