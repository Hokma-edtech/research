# Mathematical foundation

## 1. Evidence budget and predictive identifiability

Let W be a latent world sampled from a distribution P, x a target task, and
Y = f_x(W) in a finite answer set. An experiment a has cost c(a)>0 and
observation kernel K_a(.|W). A sequential policy selects a_t measurably with
respect to its history H_t, possibly with independent randomization. At a
stopping time tau it predicts a value or abstains. Assume a finite horizon and
finitely many candidate experiments for the elementary dynamic programme.

For a policy and budget B define forced error R = P(Ŷ != Y), coverage
C = P(Ŷ != abstain), selective risk r = P(Ŷ != Y | Ŷ != abstain) when C>0,
and realized cost sum_t c(a_t) <= B almost surely. For selective prediction
R is not used to hide abstentions: report C and r separately.

Define the **predictive identifiability frontier**

    F_P(B, delta) = sup_pi P_pi(answered)

over policies satisfying the budget and P_pi(wrong, answered) <=
delta P_pi(answered). This definition accommodates abstention; zero coverage is
allowed. The frontier is nondecreasing in B and delta by nested feasible sets.
It is distribution-, task-, and experiment-dependent: not a universal intelligence score.

For a known prior and kernel, let p_h(y)=P(Y=y|H=h).
The conditional Bayes error is e(h)=1-max_y p_h(y). Under ordinary 0-1 loss,
the optimal forced prediction is MAP. For policies with hard budget, the
optimal forced error satisfies the finite Bellman recursion

    V(h,b) = min { e(h), min_{a:c(a)<=b} E[V(H',b-c(a)) | h,a] }.

If there are no affordable experiments the inner minimum is omitted.
A pointwise delta-certificate is stricter than the average selective-risk
constraint defining the frontier: only answer if justified lower probability
L(h,y) >= 1-delta. The recursion for maximum pointwise-certified coverage then
has terminal reward 1{max_y p_h(y)>=1-delta}, replacing min by max and taking
expected reward. These are standard decision-theoretic identities, not novelty claims.

**Identifiability obstruction.** If two latent worlds have different answers
but identical observation laws for every admissible action, every transcript
has identical law in those worlds under any policy. With equal prior on the
two worlds, any forced decision has error 1/2, and any positive-coverage
selective decision has error 1/2. This follows by induction on history, including
the policy's own randomness, then conditioning on the transcript. Extra compute
cannot create distinguishing evidence. When no informative tool is available,
abstention or an explicitly conditional answer is warranted.

## 2. An adaptive vs nonadaptive evidence separation

Model: full binary tree of depth d, root at depth 0, with
2^(d+1)-1 independent fair hidden bits B_v. Each internal bit points to
its left (0) or right (1) child. Each leaf bit is an answer. The target Y is
the bit of the leaf L reached by following pointers from the root. Topology
is public; an oracle reveals one chosen bit per unit-cost query, initially
without noise. This is a pointer/address-style task, analogous to multi-hop
information gathering; it is not a model of the entire web.

**Theorem 1 (exact adaptive certificate and passive lower bound).**
(i) A deterministic adaptive algorithm returns the true Y for every world with
d+1 queries. (ii) Every nonadaptive policy choosing at most B nodes before
observing their bits has forced prediction accuracy at most

    1/2 + (1/2) min(1, B/2^d).

In particular, to reach accuracy 1-epsilon with epsilon<1/2, any nonadaptive
policy needs B >= (1-2 epsilon) 2^d. (iii) For any nonadaptive policy with
zero conditional error and positive coverage, coverage <= min(1,B/2^d).

*Proof.* (i) Starting at the root, query successive internal nodes to locate
the leaf, then query the leaf. (ii) Condition on the random query set S chosen
independently of the hidden world (this handles randomized policies).
The selected leaf L is uniform on the 2^d leaves, independent of the set S.
On the event L not in S, conditional even on all internal bits and all queried
leaf bits, the selected unknown leaf bit remains fair. Therefore the best
forced predictor on that event has success at most 1/2. On L in S, success is
at most 1. Since P(L in S | S) = number of queried leaves / 2^d <= B/2^d,
averaging proves the assertion. Rearrangement gives the cost lower bound.
(iii) On L not in S, any answered decision errs with conditional probability
1/2 even when conditioning on the enlarged observation described above.
Zero overall wrong-and-answered probability thus implies that the decision
answers only on L in S, up to null sets. This yields the coverage bound. QED.

Theorem 1 is a simple explicit separation of adaptive and nonadaptive prediction,
not a claim to have discovered decision-tree complexity. It also does not bound all
other adaptive policies (e.g., a full planner could implement the same witness).

For one-step EPIG, at the initial state, each internal-bit observation leaves
the marginal label Bernoulli(1/2), hence its one-step gain is zero. Observing
any leaf has positive gain: the conditional answer probabilities become
1/2 ± 2^(-d-1). Consequently, for d>=1, exact one-step EPIG initially chooses
a leaf, whereas the deterministic witness follows the root. This proves that
such greedy information gain can begin with an observation irrelevant to the
realized witness. It is not a general quantitative lower bound on adaptive EPIG.

## 3. Noisy witnesses and learned reliability

Assumptions for this section: same independent fair bit prior, true fixed
noise p in [0,1/2), each oracle call reports the chosen bit flipped independently
with probability p, conditional on the latent world, and policies see no future
flip. Unknown p is estimated from independent labelled calibration calls with
the *same* noise process. A query may be repeated. These assumptions are strong
and must not be silently applied to correlated or adversarial sources.

Let n_v^+, n_v^- count one and zero reports at node v, and s_v=n_v^+-n_v^-.
For p in (0,1/2), Bayes' rule gives

    q_v(p) = P(B_v=1|h,p) = logistic(s_v log((1-p)/p)).

The p=0 case is interpreted on feasible histories: a queried node is known,
an unqueried node remains fair. The posterior factorizes across v even under
adaptive sampling: for a fixed realized transcript, its action-selection
factors (including stopping) are independent of the latent bits conditional on
the observed history; the likelihood over bits is a product of per-node factors.
The MAP bit at each v is determined by the sign of s_v, independent of p<1/2;
ties are broken deterministically in favor of 1.

Follow the MAP pointers to a leaf and choose its MAP bit y*. The witness
event E is that every bit on this path equals its MAP value. On E the true
answer equals y*. Under posterior independence, for path C(h),

    P(Y=y* | h,p) >= P(E|h,p)
                  = prod_{v in C(h)} max(q_v(p),1-q_v(p))
                  = L_p(h).

The identity holds at any adapted stopping time. This is a sufficient, not
necessary certificate: other paths may yield the same answer.

**Theorem 2 (finite-sample conservative witness).** Let m independent labelled
calibration reports yield empirical flip rate p_hat. Fix alpha in (0,1), and
take U = min(1/2, p_hat + sqrt(log(1/alpha)/(2m))). If U=1/2 the method may
simply abstain. Otherwise follow the MAP path, calculating L_U(h), and answer
only when L_U(h) >= 1-delta. Then with probability at least 1-alpha over
calibration, the conditional selective Bayesian error for the subsequent
test distribution is at most delta whenever coverage is positive. Unconditionally,

    P(wrong and answered) <= delta P(answered) + alpha.

This permits any adaptive evidence policy satisfying the assumptions, not
just the heuristic used in the benchmark.

*Proof.* Hoeffding's one-sided inequality implies P(p>U)<=alpha.
On the good calibration event, p<=U<1/2. For a fixed s_v and chosen MAP bit,
max(q_v(p),1-q_v(p)) increases as noise decreases, because
log((1-p)/p) increases. Thus L_p(h)>=L_U(h). The statement also holds at p=0
on feasible histories by the limiting form. The path and prediction depend
on signs of the counts, not p, so the same witness can be used throughout.
On every answered transcript, conditional error under the true noise is
at most 1-L_p(h)<=delta. Taking expectations conditional on the fixed good
calibration sample yields selective error <=delta. On a bad calibration sample
the unconditional joint wrong-and-answered probability is at most its
probability, alpha; combining proves the stated inequality. QED.

The bound on the bad calibration event is not a claim that unconditional
selective error is at most delta+alpha: division by coverage is required.

## 4. Implementation and open mathematics

The experimental policy computes the posterior MAP path and repeatedly queries
its least certain bit, with ties broken in favor of shallower nodes. It stops
when the witness product meets the target or the budget is exhausted, and
otherwise abstains for selective metrics. For forced accuracy it also records
a prediction from the marginal if no witness passes. The policy is not claimed
optimal under noise. A full posterior marginal can be computed by the tree recursion

    v_leaf=q_leaf,  v_node=(1-q_node)v_left+q_node v_right.

This recursion also allows exact one-step EPIG scoring without sampling all
worlds. In the noisy conservative system the parameter U is used for the
marginal, so it is a conservative-model score, not a verified calibration
guarantee for that marginal.

Open directions: compositional certificates in general learned graphs;
correlated source errors; finite-sample guarantees accounting for the possibility
that the true answer-relevant structure is outside the hypothesized graph;
query-cost and compute-cost tradeoffs; approximation guarantees beyond the
simple tree.

## 5. The bridge to learned models: certificate transfer

Let A be the event that a system answers at its stopping history H. Let
P_H denote the true conditional law of the answer and Q_H the predictive law
from a learned or compressed state. Suppose its proposed answer y(H) has
a certificate L(H) <= Q_H(Y=y(H)); for example, a symbolic witness with
probability bounded under Q_H. If we have a separately validated, transcript-wise
bound TV(P_H,Q_H) <= eta(H), then

    P_H(Y=y(H)) >= L(H) - eta(H).

Thus the rule L(H)-eta(H)>=1-delta ensures the same pointwise risk guarantee.
No independence is required for this transfer inequality: it follows from
the definition TV(P,Q)=sup_E |P(E)-Q(E)|. With only an average bound
E[1_A TV(P_H,Q_H)]<=epsilon, we instead obtain

    P(wrong, A) <= delta P(A)+epsilon

when L>=1-delta on A. Divide by coverage to obtain selective risk.
Both statements are elementary and depend critically on the validity of the
TV control **after** adaptive evidence selection. A small training loss or a
confident language-model score does not establish this hypothesis.

This gives an explicit research bottleneck: learn low-cost evidence certificates
and bound their model mismatch, rather than treating a generative model's own
confidence as a validity proof. A possible research direction is to construct
and calibrate answer-relevant ambiguous graph families, and to bound posterior
mismatch through testable local errors rather than full-world density estimates.
The general theorem we seek must go beyond this elementary transfer statement.
