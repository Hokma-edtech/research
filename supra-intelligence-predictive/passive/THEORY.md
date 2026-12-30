# Passive exact reconstruction from terminal bits

[Experiment](README.md) · [Contraction](collapse.py) · [Chains](peel.py)

## A conditional test for two sibling subtrees

Let $d\ge2$. Each independent input bit occurs once, possibly complemented. The tree is full binary, using AND and OR with different gates along every internal edge. Thus there are no ambiguous runs of identical associative gates. Order within a pair of children is irrelevant. The depth, topology, leaf signs and gates are unknown. The raw bits have full support. Training rows are independent draws. For the ideal root $F$, the only label $Y$ satisfies $\Pr(Y=1\mid X)=a+\lambda F(X)$, with $\lambda>0$ and both possible probabilities in $[0,1]$. Class-dependent noise is allowed.

For a vertex $i$ let $Z_i$ be its correct signed subtree output and put

$$
 D_i=\mathbb E[Y\mid Z_i=1]-\mathbb E[Y\mid Z_i=0],\qquad
 \alpha=\min_i D_i,\qquad
 \beta=\min_i\min_{b=0,1}\Pr(Z_i=b).
$$

Then $\beta>0$ and $D_i$ is $\lambda$ times the product of all sibling pass probabilities on the path to the root. At an AND the sibling must be one and at an OR it must be zero. This is because distinct sibling subtrees along that path are independent of one another and of the vertex. In particular $\alpha>0$. Neither constant is supplied to the algorithm.

For disjoint subtrees $i,j$, write $m_{uv}=\mathbb E[Y\mid Z_i=u,Z_j=v]$. Define

$$
 C_0=\max(|m_{10}-m_{00}|,|m_{01}-m_{00}|),
\quad
 C_1=\max(|m_{11}-m_{01}|,|m_{11}-m_{10}|).
$$

**Lemma.** $C_0$ vanishes for AND siblings, $C_1$ for OR siblings. Every incorrect pair and gate choice has cost at least $\alpha\beta$.

**Proof.** A sibling pair has three input combinations giving the same output at its parent. Suppose the lowest common ancestor is AND with inputs $U,V$ containing $i,j$ respectively. Write $u_b=\Pr(U=1\mid Z_i=b)$, $v_b=\Pr(V=1\mid Z_j=b)$. Then $m_{bc}=t+s u_bv_c$, where $s>0$ is the ancestor's contrast, and $u_1\ge u_0,v_1\ge v_0$. The first component of $C_1$ is $s(u_1-u_0)v_1\ge D_i$ by independence. If $V$ strictly contains $j$, its own top gate must be OR. Its child outside the path from $j$ is one with probability at least $\beta$, hence $v_0\ge\beta$. Consequently $m_{10}-m_{00}\ge\beta D_i$. If instead $U$ strictly contains $i$, interchange the roles. Unless the vertices are siblings one of these strict inclusions holds. Complementing all subtree outputs and the terminal label swaps AND and OR and interchanges the costs, proving the remaining case.

## Exact recovery at finite sample size

Infer each sign from the direction of the marginal conditional-mean difference. From these oriented variables, choose a pair and gate minimizing empirical cost. Create the gate output on the same rows, remove its inputs and repeat. Empty conditional cells use $1/2$. A priority queue needs to recompute scores only for new pairs, so the learner processes $O(d^2)$ pair tables, or $O(nd^2+d^2\log d)$ elementary work with naive row scans. The implementation uses packed binary rows per column.

**Proposition.** Let $M=2d+4{2d-1\choose2}$. With $n$ rows, the probability of any structural error is at most

$$
 2M\exp\{-n\beta^2[1-\exp(-\alpha^2\beta^2/8)]\}.
$$

For a cell of probability $p$, the count is binomial. Hoeffding's inequality conditional on that count, averaged over it, bounds the probability of conditional-mean error at least $e$ by $2(1-p+p\exp(-2e^2))^n$. This includes empty cells. Before any data are sampled, list both raw cells per leaf and the four cells for every incomparable pair of true subtrees. The list has size at most $M$ and all probabilities are at least $\beta^2$. Apply the bound at $e=\alpha\beta/4$ and take a union. On the complementary event each leaf sign is correct. At each subsequent stage a correct partial tree has an available sibling pair, by considering a deepest leaf of the contracted tree. Its cost is below $2e$, whereas every wrong choice has cost greater than $2e$ by the lemma. Induction proves the claim and justifies reuse of the sample. No concentration bound conditional on the chosen tree was assumed.

This sufficient bound can be very loose on the experiments. It deteriorates when a deep branch rarely influences the output. With unrestricted gates, parity of at least three independent fair bits has constant conditional means on any one or two inputs. The initial statistics then cannot identify a useful pair.

## Alternating chains have an exponential exact-recovery threshold

Restrict to fair inputs, a chain with one leaf at each successive gate until the final pair, unknown order and signs, and an independent flip probability $0\le q<1/2$. Set $\lambda=1-2q$. No chain order, root gate or noise parameter is given.

**Theorem.** For $d\ge3$ and $0<\delta\le1/8$, the minimax sample size for exact recovery with failure probability at most $\delta$ is of order

$$
 2^d (1-2q)^{-2}\log(1/\delta)
$$

with universal constants. The lower bound concerns even the unsigned tree shape with named leaves, up to child order.

**Upper bound.** At each stage with $k\ge3$ leaves, estimate the error of every forced prediction $g$ given a proposed literal event $X_i=b$. Use the smallest conditional error among the $4k$ triples. Infer OR for $g=1$ and AND for $g=0$, orient the literal to equal $g$ on that event and continue on the rows where it did not occur. Fit the last pair by minimizing disagreements among its eight signed gate functions.

For an OR root the current clean subformula is $Z_1\lor(Z_2\land R)$ in its true oriented order. The true event $Z_1=1$ forces one. Every other triple has clean error at least $1/8$. Indeed $R$ is a fair literal or starts with OR, so $1/2\le\Pr(R=1)\le3/4$ by alternation and fair leaves. Conditioning on $Z_1=0$ gives success probability in $[1/4,3/8]$. Conditioning on $Z_2=0$ gives $1/2$, and on $Z_2=1$ gives at most $7/8$ and at least $1/2$. For a variable inside $R$, events $Z_1=1$ and $(Z_1,Z_2)=(0,0)$ still force opposite answers. The wrong prediction on the true event is always wrong. Duality gives the AND case. With noise the resulting gap is at least $\lambda/8$.

Use the **true** residual rows at each stage, on which the preceding $d-k$ leaves passed. Each candidate cell has unconditional probability $2^{k-d-1}$. The preceding concentration inequality with $e=\lambda/16$ controls all its errors. At the final stage any different gate function disagrees on at least a quarter of the four equally likely rows, and the same tolerance suffices. Thus the failure probability is at most

$$
 16 e^{-4H}+\sum_{k=3}^d 8k e^{-2^{k-1}H},
 \qquad H=n2^{-d}(1-e^{-\lambda^2/128}).
$$

For $H\ge1$ this is at most $[16+\sum_{k\ge3}8k e^{4-2^{k-1}}]e^{-4H}$. Concavity gives $1-e^{-\lambda^2/128}\ge(1-e^{-1/128})\lambda^2$. This proves the upper order. The induction uses only true prefixes, even though the prefixes selected by the algorithm are data dependent.

**Lower bound.** Take the final three leaves to implement $X\land(Y\lor Z)$ versus $Y\land(X\lor Z)$. Use identical alternating ancestors above them with one extra fair leaf per gate. The two terminal functions differ with probability $r=2^{1-d}$, since all $d-3$ outer leaves must pass and the triple disagrees on one quarter of inputs. The affinity (sum of geometric means of corresponding probabilities) of the two one-row laws is $A=1-r(1-2\sqrt{q(1-q)})$. For $n$ rows it is $A^n$ by independence. The equal-prior testing error is at least $(1-\sqrt{1-A^{2n}})/2\ge A^{2n}/4$ by Cauchy–Schwarz on square-root densities. Since $1-2\sqrt{q(1-q)}=1-\sqrt{1-\lambda^2}\le\lambda^2$ and $r\le1/4$, we get $-\log A\le 4r\lambda^2/3$. Hence $n\ge3\log(1/(4\delta))/(8r\lambda^2)$ is necessary. The two shapes differ in the bottom pair. Exact prediction on all inputs must distinguish them too. Small average predictive error can be much easier than recovering the whole structure.
