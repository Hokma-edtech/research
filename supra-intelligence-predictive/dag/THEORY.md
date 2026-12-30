# Which answers can a finite set of tools certify?

[Project foundations](../THEORY.md) · [Experimental protocol](PROTOCOL.md)

This note bounds the coverage lost by stopping a search early, quantifies the damage caused by an unobserved source, and certifies a policy from labelled validation tables without assuming the proposed graph is correct. The last theorem characterizes which differences between two graphs can affect selective performance at a fixed budget.

## 1. Joint evidence and overlapping witnesses

Fix the public information of one task, including the available tools. Let $Y$ take values in a finite answer set. Let $S=(S_1,\ldots,S_n)$ be a finite table of potential observations, one per tool. A call to $i$ costs $c_i>0$ and reveals $S_i$ once. Every realized path must cost at most $B$. A policy sees its history $h$ of queried indices and observations and may use independent randomness. It returns a label or abstains.

An underlying directed acyclic graph (DAG) can have hidden gates, shared ancestors and shared disturbances. Summing the world probabilities over identical pairs $(Y,S)$ produces a finite experiment preserving the joint law of everything any policy can observe and its answer score. For fixed policy randomness, the entire transcript is a function of $S$. This proves the reduction. It permits arbitrary dependence among sensor errors. It requires a table consistent with all admissible query orders. For tools that change the state being measured, one would need a response tree indexed by intervention histories.

**Conditional law.** With known law $P$, a world $w=(y,s)$ compatible with $h$ retains weight proportional to $P(w)$. Indeed, the probability of taking the recorded actions on a compatible world is a common factor. This also holds for adaptive stopping. Write $P_h$ for this normalized restriction on histories of positive probability. A labelled task with six binary sensors therefore needs at most $2^7$ masses, even when its latent space is much larger.

**Witnesses.** Return to the latent space if one wants an explanation. A witness for answer $y$ is an event $W$ of latent assignments on which the DAG implies $Y=y$. For witnesses $W_1,\ldots,W_k$ of this answer a valid posterior lower bound is

$$
P_h(Y=y)\ \ge\ \sum_{j=1}^k P_h\left(W_j\setminus\bigcup_{i<j}W_i\right).
$$

The terms form a disjoint partition of their union. This applies after selecting witnesses using the observed history and a fixed prediction rule. It avoids counting shared premises twice. For partial search one can stop after any prefix and keep its bound. If the witnesses exhaust the event, equality holds. This calculation presumes that the implication is valid under the law being used. Section 5 deals with a potentially wrong learned graph.

For example, in $Y=(a\land b)\lor(a\land c)$ the two positive witnesses are $\{a=b=1\}$ and $\{a=c=1\}$. Under independent fair inputs their total probability is $3/8$, although their individual probabilities sum to $1/2$. If a hidden selector instead routes by $d\oplus g$, a sufficient witness for the selected branch includes its selector value. An alternative witness may certify the same output on **both** branches and avoid measuring either selector bit. The full joint calculation includes both routes.

A useful warning about indistinguishability in the presence of dependence is that matching all **one-tool marginals** does not suffice. Two equally likely worlds can generate $(R,R)$ and $(R,1-R)$ for a fair $R$, with different targets. Both tools look fair in both worlds, yet their agreement reveals the target. An obstruction requires equality of the joint observation laws or equality of all accessible conditional kernels.

## 2. A bound from pairs of conflicting worlds

At a history with remaining budget $b$, use only worlds of positive conditional mass $p_w=P_h(w)$ and the unused, individually affordable tools $I$. Define the separating indices for a pair by

$$D_{wv}=\{i\in I:s_i(w)\ne s_i(v)\}.$$

For a continuation policy let $a_w$ be its answer probability in world $w$, $e_w$ the probability of a wrong answer including the requirement that it answers, and $x_{wi}$ its probability of querying tool $i$ there. The only randomness conditional on a world is the policy's. Impose

$$
0\le e_w\le a_w\le1,\quad 0\le x_{wi}\le1,\qquad \sum_{i\in I}c_i x_{wi}\le b.
$$

For each unordered pair with different targets introduce $z_{wvi}\ge0$ for $i\in D_{wv}$ and require

$$
z_{wvi}\le x_{wi},\quad z_{wvi}\le x_{vi},\qquad
\max(a_w,a_v)\le e_w+e_v+\sum_{i\in D_{wv}} z_{wvi}. \tag{1}
$$

The maximum stands for two linear inequalities. Denote this polytope by $\mathcal R(h,b)$.

**Pair bound.** Every realizable continuation has an extension in $\mathcal R(h,b)$. Couple its two runs using identical private randomness. Until a first differing observation, both runs take identical actions. Set $z_{wvi}$ to the probability that the first difference occurs at $i$. That event requires querying $i$ in both runs. If no difference occurs, the outputs coincide, and answering entails at least one error since the targets differ. Taking expectations gives (1). The pathwise cost cap implies the expected cost constraints. This proves the claim.

Three consequences are immediate.

- A lower bound on optimal forced error is the minimum of $\sum_w p_we_w$ over the relaxation with $a_w=1$ for all $w$.
- A lower bound on expected cost to attain coverage $C_0$ with selective risk at most $\delta$ is obtained by minimizing $\sum_{w,i}p_wc_i x_{wi}$ under $\sum_w p_wa_w\ge C_0$ and $\sum_w p_w(e_w-\delta a_w)\le0$. An infeasible relaxation proves impossibility. Evaluating any feasible policy supplies an upper bound on optimal cost.
- For an exact always-answering policy, each realized path in world $w$ must hit all $D_{wv}$ for conflicting $v$. A cheaper lower bound than solving integral hitting sets is the fractional covering LP $\min\sum_i c_i x_i$ under $\sum_{i\in D_{wv}}x_i\ge1$ for each conflicting $v$, $x_i\ge0$. The path statement holds almost surely by intersecting finitely many probability-one correctness events over worlds.

The relaxation allows some combinations of query probabilities that no common policy realizes. In exchange it has only $O(nM^2)$ variables and constraints for $M$ supported worlds. The number of supported worlds can itself be exponential in the number of sensors.

## 3. Certified truncation for the average selective-risk frontier

Write $A$ for the event of answering and $E$ for answering incorrectly. Set $C=P(A)$, $R=P(E)$. The frontier $F(B,\delta)$ of the project maximizes $C$ under $R\le\delta C$ and the pathwise budget. For $\lambda\ge0$ define the score

$$J_\lambda=(1+\lambda\delta)C-\lambda R.$$

A known-law optimal stopping score at history $h$ is

$$s_\lambda(h)=\max\{0,\ 1+\lambda\delta-\lambda(1-\max_y P_h(Y=y))\}.$$

The two choices are abstention and the most probable answer. Let $V_\lambda$ be the maximum continuation score. At a state $(h,b)$ it is obtained by taking the maximum of $s_\lambda(h)$ and

$$
\sum_o P_h(S_i=o)\,V_\lambda(h\mathbin{\|}(i,o),b-c_i)
$$

over individually feasible $i$, skipping null outcomes. This is backward induction over unused tools. Define $U_\lambda(h,b)$ by maximizing $\sum_w p_w[(1+\lambda\delta)a_w-\lambda e_w]$ over $\mathcal R(h,b)$. By (1),

$$s_\lambda(h)\le V_\lambda(h,b)\le U_\lambda(h,b)\le1+\lambda\delta.$$

**Truncated search.** Expand any portion of the history tree, with all feasible actions and all positive-probability outcomes present at each expanded node. At genuine terminals use the stopping score. At unexpanded boundary nodes use $s_\lambda$ for a lower computation and $U_\lambda$ for an upper computation. Propagate by the same maximum and expectation recursion. Let the resulting root values be $l_\lambda,u_\lambda$. Denote the set of unexpanded boundary histories by $\mathcal H$.

**Theorem 1.** The lower and upper coverage values

$$L=\min_{\lambda\ge0} l_\lambda,\qquad U=\min_{\lambda\ge0}u_\lambda$$

obey $L\le F(B,\delta)\le U$. The lower value is achievable by randomizing at the start between at most two deterministic policies that stop at the boundary. Under further expansion $L$ increases weakly and $U$ decreases weakly. Both equal $F$ on the full tree. Moreover, at a minimizer $\lambda_*$ for the lower computation, choose a prefix policy $\sigma$ maximizing the upper recursion at that **same** multiplier. Then

$$
0\le F-L\le U-L\le
\sum_{h\in\mathcal H} P_\sigma(\text{reach }h)
\left[U_{\lambda_*}(h,b_h)-s_{\lambda_*}(h)\right]. \tag{2}
$$

Here $b_h$ denotes budget remaining at $h$. Thus (2) below $\varepsilon$ gives an additive coverage guarantee at the required risk. If $U>0$, $L/U$ is also a certified lower bound on the achieved fraction of optimal coverage.

**Proof.** Index the finitely many deterministic truncated policies by $j$. A randomized policy is a mixture of these policies by fixing its entire random seed first. The achievable pairs are therefore their convex hull. The linear program on mixture weights maximizes $\sum_j t_j C_j$ under $t_j\ge0$, $\sum_jt_j=1$ and $\sum_j t_j(R_j-\delta C_j)\le0$. Abstention makes it feasible. Dualizing the last constraint gives the minimum over $\lambda\ge0$ of $\max_j J_{\lambda,j}=l_\lambda$ by finite linear programming duality. An extreme feasible weight vector has at most two positive entries, since at most two independent affine constraints bind on its support. A maximizing policy for one multiplier alone need not satisfy the risk constraint. The mixture is essential in general. The same duality on the full tree gives $F=\min_\lambda V_\lambda(\varnothing,B)$. Induction gives $l_\lambda\le V_\lambda(\varnothing,B)\le u_\lambda$. The minima exist because all three functions are maxima of finitely many affine functions, bounded below by zero, using finiteness of the boundary polytopes' vertices.

For upper monotonicity, fix a first query $i$ and feasible child relaxations. In each world set $x_{wi}=1$, use its child's variables for the remaining tools and set unavailable entries to zero. Same-child conflicting pairs inherit their child's constraints. For different-child conflicting pairs assign $z_{wvi}=1$ and other first-difference entries zero. The budget and all pair bounds hold. The parent's relaxed value is therefore at least the averaged child values for each query, and it also dominates stopping. This proves upper monotonicity. Lower monotonicity follows by allowing more policies. Exactness at full expansion follows from backward induction.

Finally run prefix $\sigma$ and replace its boundary rewards by stopping rewards. Its score cannot exceed $l_{\lambda_*}$, so $u_{\lambda_*}-l_{\lambda_*}$ is bounded above by the right side of (2). Use $U\le u_{\lambda_*}$ and $L=l_{\lambda_*}$ to finish. ∎

This is an a posteriori search guarantee. In unfavorable problems it may require full expansion. In particular, a tiny probability of reaching the boundary is helpful only after accounting for its score gap, which depends on $\lambda_*$. An upper LP at every boundary can be computationally expensive. The constant $1+\lambda\delta$ is a cheaper valid upper reward throughout a search if used consistently at every unexpanded node.

**Worked example.** Return to $Y=(a\land b)\lor(a\land c)$ with fair independent bits, exact measurements, prices $(2,1,1)$ and budget 3. The exact frontier is

$$
F(3,\delta)=
\begin{cases}
3/[4(1-2\delta)] & 0\le\delta<1/8,\\
1 & \delta\ge1/8 .
\end{cases}
$$

To see this, refine each policy to exhaust all affordable measurements, retaining the option of ignoring them. If it asks $a$ first, the other measurement is $b$ or $c$, leaving the answer fair with probability $1/4$ and determined otherwise. If it asks $b$ first, then on $b=0$ either affordable second choice leaves $Y$ fair with conditional probability $1/2$. On $b=1$ the best choice is $a$, determining $Y$. The case of $c$ first is symmetric. Every fully refined history is deterministic or fair, so at most $3/4$ of the mass is deterministic. Thus $R\ge (C-3/4)_+/2$. Asking $a$ then $b$ when needed and answering on a suitable random fraction of the fair histories attains equality for all $C\in[3/4,1]$. In particular, the minimum forced error is $1/8$. At $\delta=0.1$ the average-risk frontier is $15/16$, whereas a pointwise posterior certificate covers only $3/4$. The latter claim follows by listing possible shorter histories too. Their positive conditional errors are at least $1/4$.

**Arithmetic check.** Exhaustive enumeration on the eight equally likely assignments gives 20 distinct deterministic pairs $(C,R)$. At each state include abstention and each constant answer, then for every feasible query combine all pairs of child policies weighted by the branch probabilities. Taking the feasible vertices and intersections of segments between pairs with $R=\delta C$ agrees with the formula above in rational arithmetic for each $\delta=j/100$, $0\le j\le100$.

**Connection with the protocol.** Its exact certificate planner seeks pointwise coverage under the specified model, a different objective. For that problem replace $s_\lambda$ by $\mathbf1\{\max_y P_h(Y=y)\ge1-\delta\}$, use 1 as the unexpanded upper reward and omit the dual minimization. The same induction and boundary comparison give a gap bounded by the upper policy's probability of hitting an uncertified boundary. Neither way of planning under a fitted law alone establishes a guarantee under a different test law.

## 4. Which omissions can be learned?

**Missing target dependency.** Suppose the actual binary output is $Y'=Y\oplus U$ and every observation and public input is unchanged. If $U$ is an independent Bernoulli variable of parameter $q\le1/2$, each policy has the same coverage and the same cost distribution as before. Its conditional error on every answered transcript and its overall selective error at positive coverage transform by

$$
r'=q+(1-2q)r. \tag{3}
$$

Indeed the two disjoint ways to be wrong are a correct original prediction and a flip, or an incorrect original prediction and no flip. For $q<1/2$ this gives the **exact** shifted frontier, for binary predictions,

$$
F'(B,\delta)=
\begin{cases}
0 & \delta<q,\\
F\!\left(B,\min\left\{1,\dfrac{\delta-q}{1-2q}\right\}\right) & \delta\ge q.
\end{cases}
$$

At $q=1/2$ any positive coverage has risk $1/2$. Hence both independent omission stresses in the protocol, $q=0.30$ and $0.50$, make ten-percent selective risk impossible at positive coverage, even with every sensor available. All unlabelled sensor transcripts have exactly the same law in both graphs. No test on such transcripts can distinguish the omission. The planner needs reliable target feedback, evidence about the omitted variable, or a substantive external restriction on it.

**A small average omission rate need not be small on answered tasks.** Let a public flag $D$ occur with probability $\varepsilon>0$, let $Y=0$ always, and let a policy answer 0 precisely on $D$. Introduce an omitted flip $U=\mathbf1_D$. Coverage stays at $\varepsilon$ and selective error changes from zero to one. More generally, if $P(U=1)\le\varepsilon$ under a coupling that preserves observations, the new risk is at most $\min(1,r+\varepsilon/C)$ at coverage $C>0$ because only flipped targets can add errors. This is sharp as a universal bound. A deterministic rule permits flips concentrated on its correct answered tasks, using independent thinning if necessary. No assumption that nature can see a policy's private random bits is needed for sharpness over deterministic examples.

**Correct marginal accuracies, wrong dependence.** For a fair binary target consider $k$ reports each correct with probability $0.9$ conditional on the target. Under independent flips the conditional error of the unanimous answer on unanimous reports is $1/(1+9^k)$. If one common Bernoulli flip is shared by all reports, every report has the same single-sensor reliability as before but unanimity is certain and its error is $0.1$. The original product-of-likelihoods certificate can be arbitrarily overconfident. A labelled validation procedure that only verifies individual sensors would also miss this dependence.

## 5. A local validation bound under model mismatch

Consider any fitted observation model $Q$ on $(Y,S)$, including a graph with hidden or missing nodes. The following bound uses labelled observations of the target and sensors. It needs no comparisons of the internal nodes of the two graphs. It charges a conditional discrepancy only when a policy can reach the relevant prefix, use that measurement and change its future score because of its outcome.

Let the score of a terminal decision be $f(Y,d)$, which may also depend on the observed history. For selective risk take $f=\mathbf1_E-\delta\mathbf1_A$. Its range has length one. Describe the policy by probabilities $\pi(i\mid h)$ of querying each next tool and probabilities of its terminal decisions. A seed fixed at the start may equivalently be conditioned on the recorded action prefix. Let $\omega_\pi(h)$ be the product of the action probabilities along $h$, with empty product one. For a fixed ordered list of measured indices and their recorded values write

$$
m_P(y,h)=P(Y=y,\ S\text{ matches } h),\qquad
P_{yhi}=P(S_i\in\cdot\mid Y=y,\ S\text{ matches } h).
$$

Thus $P_\pi(Y=y,\text{reach }h)=\omega_\pi(h)m_P(y,h)$. Define $Q_{yhi}$ analogously. Fill any undefined conditional row with an arbitrary fixed distribution and continue the policy even on histories absent from $Q$. These choices may affect the bound, never the actual $Q$ score.

Define $v_Q(y,h)$ by backward evaluation of the policy conditional on $Y=y$, using $Q_{yhi}$ to average each query and the actual terminal score at stops. The policy itself cannot condition its actions on $y$. Write $\operatorname{osc}(g)=\max g-\min g$, and set

$$
d_0=\operatorname{TV}(P_Y,Q_Y),\qquad
d_{yhi}=\operatorname{TV}(P_{yhi},Q_{yhi}),
$$

where total variation is half the sum of absolute probability differences.

**Theorem 2.** The following bound holds for any bounded terminal score and any policy in this finite model.

$$
\begin{aligned}
|\mathbb E_{P,\pi} f-\mathbb E_{Q,\pi} f|
&\le d_0\,\operatorname{osc}_y v_Q(y,\varnothing)\\
&\quad+\sum_{y,h,i}\omega_\pi(h)\pi(i\mid h)m_P(y,h)d_{yhi}\,
\operatorname{osc}_o v_Q(y,h\mathbin{\|}(i,o)).
\end{aligned} \tag{4}
$$

The sum includes all feasible query choices at prefixes with budget left. For the selective score, if the right side is at most $\eta$, then

$$
R_P-\delta C_P\le R_Q-\delta C_Q+\eta.
$$

In particular, $R_Q+\eta\le\delta C_Q$ guarantees selective risk at most $\delta$ whenever actual coverage is positive. A separate application to $\mathbf1_A$ supplies a lower bound on actual coverage. The risk and coverage scores generally have different oscillations.

**Proof.** Subtract the $Q$ backward recursion from the $P$ one at a given $(y,h)$. Terminal terms cancel because they are evaluated at the same label, history and decision. For a query write

$$
P_{yhi} v_P-Q_{yhi}v_Q
=P_{yhi}(v_P-v_Q)+(P_{yhi}-Q_{yhi})v_Q
$$

where functions on the right are evaluated at the child histories. Iterate this identity, first separating the analogous difference of root priors. Each residual $(P_{yhi}-Q_{yhi})v_Q$ receives its actual reach-and-query probability $\omega_\pi(h)m_P(y,h)\pi(i\mid h)$. Centering a bounded function by the midpoint of its extrema bounds its expectation difference by oscillation times total variation. Apply this separately to each residual and the prior term. This proves (4). ∎

**Finite-sample version.** Fix the finite sensor list, alphabets, budget and population before calibration. Obtain $N$ iid labelled **complete** tables $(Y,S)$ from the intended test distribution. The rows may contain arbitrary dependence among sensors. This scheme does not apply directly to logs with selectively missing tools. In particular, the empirical cutoff search in the [protocol](PROTOCOL.md) is not an implementation of this theorem.

For every possible prefix and label record a count $N_{yh}$, including the empty prefix. Estimate the target prior and every row $P_{yhi}$ by relative frequencies. Let $K$ be the total number of scalar probabilities to bound, counting the prior entries, all $m_P(y,h)$ and all entries in the conditional rows. Duplicates may be kept. For $0<\alpha<1$ put

$$
b(k)=\min\left\{1,\sqrt{\frac{\log(2K/\alpha)}{2k}}\right\}\quad(k>0),
\qquad b(0)=1.
$$

In (4) substitute the upper bounds

$$
\begin{aligned}
\overline m(y,h)&=\min\{1,N_{yh}/N+b(N)\},\\
\overline d_0&=\min\{1,\operatorname{TV}(\widehat P_Y,Q_Y)+|\mathcal Y|b(N)/2\},\\
\overline d_{yhi}&=\min\{1,\operatorname{TV}(\widehat P_{yhi},Q_{yhi})+|\mathcal S_i|b(N_{yh})/2\}
\end{aligned}
$$

and set $\overline d_{yhi}=1$ if $N_{yh}=0$. Here $\mathcal Y$ and $\mathcal S_i$ are the respective alphabets. One may also cap the whole right side by the range length of $f$.

With probability at least $1-\alpha$ over calibration, these bounds work **simultaneously** for every policy and every fitted $Q$ on the specified experiment, including ones selected using these calibration data. To prove this, apply the two-sided Hoeffding inequality to each scalar frequency. For a conditional row, condition on its membership indicators among the $N$ complete tables. The selected observations are independent with the stated conditional law. The bound with count $N_{yh}$ holds conditionally and hence unconditionally. A union bound across the $K$ entries gives a single event involving only the population and the calibration data. On that event the triangle inequality yields every displayed TV bound for arbitrary $Q$, and nonnegativity permits all substitutions in (4). The result is a population selective guarantee on successful calibration, not a pointwise guarantee for a given answer.

This version can be vacuous for rare prefixes or large graphs. A finite public task type may be incorporated as a free initial observation, or one may calibrate separately within each prespecified stratum with appropriate error allocation. Continuously varying public covariates like those in the simulation require further assumptions, a finite partition actually used by the policy, or a separate policy-level validation design. The guarantee does not extrapolate to an unobserved change in the calibration law.

## 6. A joint bound on search error and model error

One can combine Theorems 1 and 2 without assuming that optimizing a fitted experiment preserves its risk. Continue on the simultaneous calibration event. Define $G(h)=0$ if no query is affordable. Otherwise use

$$
G(h)=\max\left\{0,\ \max_{i\ \mathrm{feasible}}
\left[\sum_y\overline m(y,h)\overline d_{yhi}
+\sum_{o\in\mathcal S_i} G(h\mathbin{\|}(i,o))\right]\right\},
\qquad
\eta=\min\{1,\overline d_0+G(\varnothing)\}.
$$

The child terms are summed **without** another probability factor because each child already includes its unconditional table mass. All syntactically feasible prefixes must be included, even those assigned zero mass by $Q$. For either $f=\mathbf1_A$ or $f=\mathbf1_E-\delta\mathbf1_A$, every oscillation in (4) is at most one. Replacing these oscillations by one and taking the largest possible action contribution at each node gives precisely the recursion above. More explicitly, remove the prefix probability $\omega_\pi(h)$ from the subtree sum in (4). The residual sum at $h$ is a convex combination of the query expressions with child residuals and zero for stopping, bounded inductively by $G(h)$. Consequently both score discrepancies are at most $\eta$ for **all** policies. When enumeration is expensive, one can upper-bound the subtree contribution by ignoring the choice constraints and summing over all its feasible query prefixes. This may give a useless bound, but cannot underestimate it.

Compute $l_\lambda,u_\lambda$ of Section 3 for the fitted law $Q$. Consider a truncated policy $\pi_-$ maximizing $C_Q$ subject to

$$R_Q-\delta C_Q\le-\eta.$$

If the stricter risk constraint is infeasible, use unconditional abstention and set the lower bound to zero. Otherwise let $C_-=C_Q(\pi_-)$. Then

$$
\boxed{
(C_--\eta)_+\le F_P(B,\delta)\le
\min\left\{1,\ \eta+\inf_{\lambda\ge0}(u_\lambda+\lambda\eta)\right\}.
} \tag{5}
$$

**Proof.** The lower policy has $R_P-\delta C_P\le0$ and $C_P\ge C_--\eta$. If the stricter constraint is feasible, the same finite LP duality also gives $C_-=\min_{\lambda\ge0}(l_\lambda-\lambda\eta)$. Conversely any feasible true-law policy satisfies $R_Q-\delta C_Q\le\eta$. Hence $C_P\le C_Q+\eta\le J_{\lambda,Q}+\lambda\eta+\eta\le u_\lambda+\lambda\eta+\eta$ for every $\lambda\ge0$. Taking the supremum over policies and the infimum over multipliers proves (5). ∎

Thus the difference between the two endpoints in (5) bounds the coverage loss of the returned feasible policy against **the true-model optimum** on the calibration event. At zero mismatch it reduces to the search interval of Section 3. This is a sufficient performance certificate. A wide interval should be reported as inconclusive. For a single candidate policy the oscillation-sensitive bound (4) can be much smaller. For example, if a policy ignores all reports from an unreliable tool, that tool contributes zero in (4).

**Policy-level alternative with continuous public information.** Freeze $M$ complete candidate policies independently of a new iid labelled validation set, including their cutoffs. For each candidate and each of $N$ fresh tasks observe its binary answered and wrong-answer indicators, or their conditional expectations evaluated under the true task law. Put $b=\sqrt{\log(2M/\alpha)/(2N)}$. With probability at least $1-\alpha$, simultaneously for every candidate,

$$
R_P-\delta C_P\le\widehat R-\delta\widehat C+b,\qquad
C_P\ge\widehat C-b.
$$

Both scores have range length at most one. One-sided Hoeffding inequalities and a union bound prove the assertion without requiring independence between candidates evaluated on the same task. A candidate can be chosen after this comparison, subject to the displayed upper risk score being nonpositive. This option handles continuously varying covariates but applies to a fixed finite menu and requires iid validation tasks. It must not be retroactively claimed for the circuit split in the protocol.

## 7. Exactly which differences between two graphs are observable?

For small budgets the worst change in a specified score has an exact recursion. This also characterizes when two graph models are indistinguishable for selective prediction. Suppose $P,Q$ are known for now. Let $f(y,d)$ be a terminal score for decision $d$ in the answer set or abstention. Put $\Delta_y(h)=m_P(y,h)-m_Q(y,h)$. Define

$$
D_f(h)=\max\left\{
\max_d\sum_y f(y,d)\Delta_y(h),\
\max_{i\ \mathrm{feasible}}\sum_o D_f(h\mathbin{\|}(i,o))\right\}.
\tag{6}
$$

The second maximum is omitted when the budget is exhausted. Use every syntactically possible response, regardless of its fitted probability.

**Theorem 3.** At the root, (6) equals $\sup_\pi(\mathbb E_{P,\pi}f-\mathbb E_{Q,\pi}f)$. The largest absolute discrepancy is therefore $\max\{D_f(\varnothing),D_{-f}(\varnothing)\}$. For $f=\mathbf1_E-\delta\mathbf1_A$ and $k\ge2$ possible labels, if $\delta\ne1-1/k$ this absolute discrepancy is zero **if and only if**

$$
P(Y,S_I)=Q(Y,S_I)
\quad\text{as joint laws for every } I\text{ with }\sum_{i\in I} c_i\le B.
\tag{7}
$$

At the exceptional value the same equivalence holds if zero discrepancy is required for the coverage score as well.

**Proof.** A deterministic continuation on the cylinder matching $h$ contributes a difference of two unnormalized expectations restricted to that cylinder. A terminal decision contributes exactly the first expression in (6). Querying tool $i$ partitions the cylinder into disjoint children, and the policy is free to optimize each child separately. Induction proves (6) at the root. Randomization cannot improve a linear objective over mixtures. Condition (7) makes every terminal contribution vanish. Conversely for any affordable $I$ and response vector, query exactly those tools and answer label $d$ only on this vector, abstaining elsewhere. Zero discrepancy for this policy implies

$$
\Delta_d(h)=(1-\delta)\sum_y\Delta_y(h)
$$

for every $d$. Summing over $d$ forces the sum on the right to be zero unless $k(1-\delta)=1$. At equality, zero discrepancy in the coverage of the same policy forces that sum to vanish. In either case each joint mass must agree, which proves (7). ∎

This identifies equivalence for performance measured with labelled outcomes. A policy does not get to see the correct label at prediction time. Different causal topologies may lie in the same equivalence class. For example take $n$ independent fair unit-price bits as reports. In one graph let the answer be their parity, in the other its complement. Every strict subtable leaves a fair bit unmeasured, so (7) holds for $B<n$. At $B=n$ the two full joint laws have disjoint support. A policy returning the parity is then always correct in one graph and always wrong in the other.

For order-independent scores, (6) can cache states by measured subset and responses. The number of possible states is at most

$$
\sum_{I:\ \sum_{i\in I}c_i\le B}\prod_{i\in I}|\mathcal S_i|.
$$

For $n$ binary sensors and a fixed maximum of $b$ calls this is $O_b(n^b)$, excluding the cost of computing joint marginals. The six binary sensors priced $(1,1,1,2,2,2)$ at budget four give $27+114+12=153$ states, by counting zero, one and two expensive sensors respectively. This cost claim presumes access to the required marginals and does not make inference in an arbitrary DAG efficient.

**Small-instance check.** For two binary sensors of unit price there are 3, 21 and 291 deterministic policy trees at budgets 0, 1 and 2, respectively, counting two labels and abstention as the terminal choices. Direct enumeration agreed with (6) in rational arithmetic for 16 pairs of probability tables at each budget for the selective score at $\delta=0.1$. To reproduce the table sequence, use Python's Random with seed 1234, increasing budget order and a single random stream. For each law draw eight integer weights with randint(0,30) in lexicographic order of $(S_1,S_2,Y)$, then divide by their sum. For every policy compute the difference in expected terminal scores using these two laws. Compare the maximum of those differences with (6).

**Calibrated version of (6).** On the simultaneous validation event in Section 5 each $m_P(y,h)$ lies in $[\max(0,N_{yh}/N-b(N)),\overline m(y,h)]$. In the terminal expression of (6) use the upper endpoint for positive coefficients $f(y,d)$ and the lower for negative coefficients, leaving the subtracted $Q$ masses unchanged. Induction gives an upper bound on $D_f(\varnothing)$ even though different endpoint choices may be mutually incompatible. Apply this to both signs of the selective and coverage scores. The largest of these four bounds, capped by the common range length one, can replace $\eta$ in (5) or be intersected with the earlier bound by taking the smaller one. Both are valid on the same event. This potentially avoids charging discrepancies that cannot change a decision within the budget.

## 8. Relation to prior work and scope

- [Deshpande, Hellerstein and Kletenik](https://arxiv.org/abs/1303.0726) treat stochastic Boolean evaluation with priced tests and approximation algorithms under distributional and formula conditions. The finite joint table here allows correlated and imperfect reports.
- [Golovin, Krause and Ray](https://proceedings.neurips.cc/paper_files/paper/2010/hash/1e6e0a04d20f50967c64dac2d639a577-Abstract.html) develop edge cutting for Bayesian active learning with noisy observations. The pair relaxation uses conflicting worlds too. An expected-cost identification guarantee does not automatically give a hard-budget selective guarantee, especially when opposite labels can have identical complete reports.
- [Smith and Simmons](https://publications.ri.cmu.edu/heuristic-search-value-iteration-for-pomdps) develop anytime bounds for partially observable planning. [Nilim and El Ghaoui](https://people.eecs.berkeley.edu/~elghaoui/Pubs/RobMDP_OR2005.pdf) study robust dynamic programming under transition uncertainty. These are precedents for search bounds and transition-level robustness.
- [Lobel and Parr](https://arxiv.org/abs/2406.16249) analyze bounds on value errors under model mismatch. The telescoping argument in (4) is a finite-history simulation lemma with a label-conditioned state and a selective terminal score.
- [Geifman and El-Yaniv](https://arxiv.org/abs/1705.08500) study selective classification with high-probability risk control. The distinction between coverage, selective risk and pointwise posterior confidence is material here.

The combination of the pair constraints, boundary guarantee and calibrated policy comparison is proposed for examination. Priority is unverified. The protocol exercises finite exact planning and omission stresses. Equations (2), (4), (5) and (6) are analytical results, with no claim that these bounds improve empirical runtime or that the protocol has certified deployment risk.
