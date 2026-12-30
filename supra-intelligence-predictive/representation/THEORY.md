# Recovering a correction rule from two unknown directions

[Experiments](README.md) · [Search](refine.py) · [Earlier tracking theorem](../discovery/THEORY.md)

## 1. Claim and experiment

Consider a block of $m$ audited observations from one stationary segment. The public context $X$ is standard Gaussian in fixed dimension $d\ge 2$. For an ordered orthonormal frame $U=(u,v)$ write

$$M_U=uu^\top-vv^\top,\quad F_U(x)=x^\top M_Ux,\quad s_U=2{\bf 1}_{F_U>0}-1.$$

For two distinct unknown masks $a,b$ the ideal correction is $h^*(x)=a$ on $s_U=1$ and $b$ elsewhere. The observed label is $Y=h^*(X)\oplus E$, with bitwise XOR and an independent random mask $E$ satisfying $\Pr(E\ne0)\le q=0.1$. There are $L$ possible masks, here $L=16$. All examples in the block are independent. The columns of $U$ are hidden. A sign flip of either column leaves the rule unchanged. Swapping columns also requires swapping labels, up to a null boundary.

**Block theorem.** Split the block into $k=\lfloor m/2\rfloor$ proposal observations and $n=m-k$ selection observations. Run the randomized search in Section 4, include its scalar contrast in a fixed-size list of $D$ maps constructed on the proposal observations, and minimize empirical mask error on the selection observations over all one-cut rules with two free labels and all constants. For fixed $d,L,D$ and $m\ge4$ the resulting predictor satisfies

$$\mathbb E\,\Pr_X\{\widehat h_m(X)\ne h^*(X)\}=O_{d,L,D}\left(\frac{\log(em)}{m}\right).$$

The inner probability uses a fresh context. The outer expectation includes the training data and proposal randomness. The proof is asymptotic with potentially very large dimension-dependent constants. It assumes exact arithmetic. In the six-dimensional experiment the list contains 70 maps, including the 63 old products. The dimension-general statement allows any fixed list size containing the refined contrast.

**Why extend the dictionary?** Take $U=(e_1,e_2)$. The target depends only on magnitudes and has balanced labels. Each nonempty square-free product has a fair sign independent of all magnitudes. A threshold on the product assigns one entire sign half to one leaf. On that half the ideal label is still balanced, so disagreement is at least $1/4$ overall. Constants and random mixtures chosen from the past obey the same lower bound. This argument is specific to a single split or such a randomized choice. It says nothing about a vote depending on the current context, a deeper tree or a general classifier. The bound concerns ideal mask disagreement, not output-value error.

## 2. Identifiability and spectral initialization

Write $A=(u+v)^\top X/\sqrt{2}$ and $B=(u-v)^\top X/\sqrt{2}$. These are independent standard normals and $F_U(X)=2AB$. In this basis the only nonzero entries of the signed second moment are the two cross terms $\mathbb E|AB|=2/\pi$. Transforming back gives

$$\mathbb E[s_U(X)XX^\top]=\frac{2}{\pi}M_U.$$

For the fixed order $(a,b)$ put $g={\bf 1}_{Y=a}-{\bf 1}_{Y=b}$ and $\theta=\Pr(E=0)-\Pr(E=a\oplus b)\ge1-2q$. Then $\mathbb E[g\mid X]=\theta s_U(X)$ and

$$\mathbb E[g(XX^\top-I)]=\frac{2\theta}{\pi}M_U.$$

The extreme eigenvectors identify the axes. Each correct label has mass at least $(1-q)/2$, and each other label has mass at most $q$. Hoeffding's inequality on differences of indicators bounds the probability of choosing the wrong unordered pair by $2(L-2)\exp[-k(1-3q)^2/8]$. When $L=2$ the pair is always correct. All subsequent concentration claims are imposed for **both** fixed orders at once, before the random order is selected. The reversed order uses the reversed target frame. The event that the implementation skips refinement because all labels in the first half agree has probability at most $L((1+q)/2)^k$.

For a fixed order, the expected squared Frobenius error of the empirical centered moment is at most $(d^2+d)/k$ by independence, $|g|\le1$ and $\mathbb E\|XX^\top-I\|_F^2=d^2+d$. The extreme eigenvalues have gaps at least $2\theta/\pi$. On the event that the perturbation norm is below half this gap, project the perturbed eigenvector equation onto the orthogonal complement of the target axis. The inverse on that complement has norm at most twice the reciprocal gap, bounding the angular sine by twice the perturbation divided by the gap. The exceptional event costs $O_d(1/k)$ by Markov's inequality. Section 3 thus gives $O_d(k^{-1/2})$ expected disagreement for the initial zero-cut proposal. This upper bound alone does not imply optimality.

## 3. Geometry and uniform empirical comparisons

For fixed label order write $\rho(W)=\Pr(s_W(X)\ne s_U(X))$ and let $d_\pm$ be Frobenius frame distance minimized over independent column sign flips. Then

$$\rho(W)\le d_\pm(W,U)/\sqrt{2},\qquad d_\pm(W,U)\le 2\pi d\,\rho(W).$$

Indeed the signs factor into two linear signs in the normalized sum and difference directions. For unit normals at angle $\beta$, Gaussian sign disagreement is $\beta/\pi\le\|n-n'\|/2$ by rotational symmetry. A union bound and Cauchy–Schwarz give the first inequality after aligning column signs. Conversely the moment identity and independence of Gaussian radius and direction yield

$$\|M_W-M_U\|_{\rm op}\le \pi\,\mathbb E[\|X\|^2{\bf 1}_{s_W\ne s_U}]=\pi d\,\rho(W).$$

For the positive axis $w_1$, $(I-M_U)w_1=(M_W-M_U)w_1$. On $u^\perp$ the smallest eigenvalue of $I-M_U$ is at least one, hence the angular sine is bounded by the operator norm above. The negative axis follows from $I+M_U$. A sign-aligned unit vector is at distance at most $\sqrt{2}$ times its angular sine, giving the second inequality.

Let $D_k(W)$ be the empirical error for the two fixed masks at zero cut minus the empirical error of the true rule on the proposal sample. A single difference lies in $[-1,1]$, has mean $\theta\rho(W)$ and variance at most $\rho(W)$. For a constant $C_d$ and $a_k=C_d\log(ek)/k$, with probability at least $1-O_d(k^{-3})$ simultaneously for all frames and both orders,

$$\tfrac12\theta\rho(W)-a_k\le D_k(W)\le2\theta\rho(W)+a_k. \tag{1}$$

To prove this take a deterministic Frobenius net of radius $r=k^{-2}$ on the frame space. Packing disjoint balls in $\mathbb R^{2d}$ gives cardinality $N\le(1+2\sqrt{2}/r)^{2d}$. Set $t=\log(16N)+4\log(ek)$. At every net point Bernstein's inequality bounds the absolute deviation by $\sqrt{2\rho t/k}+4t/(3k)$ except with probability $2e^{-t}$. The square root is at most $\theta\rho/2+t/(\theta k)$. Passing to a neighboring frame only changes the sign on the union of two bands $|n^\top X|\le r\|X\|$ for the two unit sum and difference normals of the net point. The sphere coordinate density is bounded near zero for $d\ge2$, so the population mass is $O_d(r)$. Bernstein's inequality for the band indicators gives empirical mass $O_d(r+t/k)$ simultaneously by the same union bound. These masses bound changes in $\rho$ and $D_k$ respectively. Enlarging $C_d$ proves (1). Uniformity permits repeated use of the proposal data by the optimizer.

## 4. Multiscale search

Start with the spectral frame. At scales $\delta=2^{-s}$ for $s=0,\ldots,\lceil\log_2 k\rceil$, run four sweeps. Each sweep draws $\lceil\log^2(k+1)\rceil$ independent matrices with iid standard normal entries, forms $W+\delta G/\sqrt d$ around the current frame, orthonormalizes the columns by Gram–Schmidt, and retains a frame of minimum empirical error among these candidates and the incumbent. Keeping the old frame on ties is allowed. Maximizing $\sum_i g_i s_W(X_i)$ is equivalent to this minimization since labels outside the pair contribute the same error for all frames.

Suppose $\rho(W)\le2\delta$ at the start of a scale, automatic at the first scale. A signed copy of $U$ is within $4\pi d\delta$ in Frobenius distance. Conditional on the data and all previous draws, each proposal of the first sweep lands within $\delta/64$ of that copy before orthonormalization with probability at least $b_d>0$. Indeed the corresponding ball for $G$ has radius $\sqrt d/64$ and center norm at most $4\pi d\sqrt d$, so the Gaussian density admits a positive lower bound there for fixed dimension.

If the pre-normalization error is $r\le1/64$, the first normalized vector is within $2r$ of its target. Projecting the second vector off the first normalized vector changes it by at most $3r$, giving error at most $4r$ before and $8r$ after normalization. Thus the frame distance is at most $9r$. Section 3 gives disagreement at most $9\delta/(64\sqrt{2})<\delta/8$. The probability of missing this event for the entire first sweep is at most $\exp[-b_d\log^2(k+1)]$.

On (1), finding such a candidate implies that the frame at the end of the scale satisfies

$$\tfrac12\theta\rho_{\rm end}-a_k\le2\theta(\delta/8)+a_k,\qquad
\rho_{\rm end}\le\delta/2+4a_k/\theta.$$

This is at most $\delta$ for $\delta\ge8a_k/\theta$ and initializes the next scale. For sufficiently large $k$ the last scale satisfying this condition is below $16a_k/\theta$ and occurs in the prescribed schedule. Subsequent sweeps cannot increase the empirical error, so the same comparison against the successful candidate of that last scale remains valid at termination. Summing conditional failure probabilities over the first failed scale costs at most $(1+\lceil\log_2 k\rceil)\exp[-b_d\log^2(k+1)]=o_d(k^{-2})$. Charging one on all exceptional events, including the label events in Section 2, gives

$$\mathbb E\rho_0=O_{d,L}(\log(ek)/k)$$

for the returned zero-cut rule with the proposed labels. A dimension-uniform search guarantee would require another argument. In the worst case the bound on $b_d$ is too small to predict useful finite-sample behavior. The search evaluates $O(\log^3(ek))$ frames, each costing $O(kd)$ arithmetic operations. This excludes feature construction, sorting, tracking and prediction.

## 5. Fitting the cut and both labels on new data

Condition on the proposals including their random draws. Let $h_0$ be the preceding zero-cut rule with disagreement $\rho_0$, and let $h$ be any fixed candidate with disagreement $\rho$. Use the constants

$$\lambda=\tfrac12\log((1-q)/q),\quad c=1-2\sqrt{q(1-q)},\quad C=c+e^\lambda-1.$$

Write $e_h={\bf 1}_{h(X)\ne Y}$. Where $h_0=h^*$ and $h\ne h^*$, the conditional expectation of $\exp[-\lambda(e_h-e_{h_0})]$ is at most $(1-q)e^{-\lambda}+q e^\lambda=1-c$. Where all three agree it is one. On the remaining set it is at most $e^\lambda$. Therefore

$$\mathbb E\exp[-\lambda(e_h-e_{h_0})]\le1-c\rho+C\rho_0.$$

The selection sample is independent of the proposals. Its winning rule has no larger empirical error than $h_0$ since the zero cut can be matched on these observations by the largest observed value on its lower side or a constant. Ties in feature values stay together. Each empirical cut is determined by one feature and one observation. Fix these indices and both leaf labels, conditioning on that anchor observation only. The rule is fixed for the other $n-1$ independent observations. To beat or tie $h_0$ their excess error sum must be at most one. Markov's inequality, then a union bound over $N_n=L+DnL^2$ choices including constants, give

$$\Pr(\rho(\widehat h_m)\ge r\mid\text{proposals})\le
\min\{1,N_n\exp[\lambda+(n-1)(C\rho_0-cr)]\}.$$

Integrating this tail yields the bound

$$\mathbb E[\rho(\widehat h_m)\mid\text{proposals}]
\le (C/c)\rho_0+\frac{\log N_n+\lambda+1}{c(n-1)}.$$

Here $\rho(h)$ denotes mask disagreement with the ideal rule. Taking expectations proves the block theorem. This argument also applies if a proposal is exact with $\rho_0=0$, as for a constant or a split on an included product. In this case the proof can use that fixed exact comparator even though the search does not know its labels.

## 6. Consequence for the released online policy

Use the model and loss of [the discovery theorem, Sections 1–5](../discovery/THEORY.md). Fix $J$ stationary segments and independent Bernoulli audits of probability $p>0$, observed after release. All policies correct the same base address using a mask determined by the history, their randomness and the current public context. The table value is fixed for a given address on each round. The oracle knows the true mask rule from the start of each segment. Its own residual noise remains. The joint loss $\ell$ averages address and value error. The released loss $g_t$ averages over the actual policy weights.

Allow segments as in Section 1 and constant or exactly represented product rules satisfying the same noise bound. Fit one new slot per completed globally aligned block of $m=32\cdot2^j$ audits. All fits become eligible on the following prediction. Search randomness is independent of the examples and audit schedule. The latest block of 32 also supplies the evolving short-memory slot. The rules in blocks straddling a change need no accuracy guarantee.

Write $B_m$ for a uniform upper bound on the expected disagreement on a pure block given by Section 5. In the comparison path of the earlier Lemma 2, at segment ages of $2m$ through $4m-1$ completed audits the first aligned pure block of size $m$ has already entered. Hence the expected cumulative path disagreement is at most

$$\frac{J}{p}\left(64+\sum_{m\le T}2m B_m\right)=O_{d,L,D}(J\log^2(eT)/p),$$

where only the stated dyadic sizes are summed. There are $O(J\log(eT))$ switches and $O(T)$ slots. With the earlier fixed-share schedule based on $J$ or a comparable upper bound, the negative log path prior is $O(J\log^2(eT))$. For the implemented rate $\eta=1.5$ and comparative factor $u=0.5$, both $1-(1-q)e^{-\eta/2}-qe^\eta$ and $(1-q)\log(1+u/2)+q\log(1-u)$ are positive at $q=0.1$. Keep fixed positive mass on this factor and fixed alarm levels. The earlier release theorem therefore gives

$$\mathbb E\left[\left(\sum_{t=1}^T(g_t-\ell_t^*)\right)_+\right]
=O_{d,L,D}\left(\frac{J\log^2(eT)}p\right).$$

In particular this is sublinear when $J\log^2(eT)=o(pT)$. It is a bound on the positive part of cumulative excess joint loss on accepted rounds. It neither certifies individual answers nor bounds error on all inputs. The argument excludes the independent-context placebo, a general linear rule missing from the original dictionary, the handwritten digit study and unmodeled LLM tasks. It offers no claim of superiority over another learner or of priority in the literature.
