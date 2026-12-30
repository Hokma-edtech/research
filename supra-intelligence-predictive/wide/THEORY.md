# When can the screen recover the rule?

[Benchmark](README.md) · [Algorithm](screen.py) · [Design](PROTOCOL.md)

## Model and statistics

Fix a Boolean rule $f$ in sign convention with true support $S\subseteq[d]$, $k=|S|\le K$. Each of $n$ independent rows contains independent fair signs $X_1,\ldots,X_d$ and $Y=f(X_S)E$, with independent noise $\Pr(E=-1)=q<1/2$. For $A\subseteq[d]$ define

$$
\chi_A(X)=\prod_{j\in A}X_j,\quad
m_A=\mathbb E[Y\chi_A(X)]=(1-2q)\widehat f(A),\quad
b_A=\frac1n\sum_{i=1}^n Y_i\chi_A(X_i).
$$

Here $\widehat f$ is the uniform Boolean Fourier coefficient. A coordinate outside $S$ in $A$ forces $m_A=0$ by independence and centering. The full screen adds coordinates of singletons and pairs with $|b_A|\ge\tau$. Having selected $P$, it adds each remaining $j$ with $|b_{B\cup\{j\}}|\ge\tau$ for some $B\subseteq P$. Each batch respects the remaining budget, taking highest scores first. The threshold uses natural logarithms,

$$
M=\binom d2+d\,2^K,\qquad
\tau=\sqrt{\frac{2\log(2M/\alpha)}n},\qquad 0<\alpha<1.
$$

## Proposition 1. Support recovery

Call a set strong if $|m_A|\ge 2\tau$. Start with the union $P_0$ of all strong singletons and pairs. Suppose the remaining true coordinates admit an ordering in which each coordinate $j$ belongs to a strong set formed by $j$ and a subset of $P_0$ and earlier coordinates. Then the full screen returns exactly $S$ with probability at least $1-\alpha$. Even without this chain condition, the probability of selecting any irrelevant coordinate is at most $\alpha$.

**Proof.** Fix the following family before sampling,

$$
\mathcal F=\{A\subseteq[d]:|A|=2\}
\ \cup\ \{B\cup\{j\}: B\subseteq S,\ j\in[d]\setminus B\}.
$$

The empty $B$ covers all singletons. The family has size at most $\binom d2+d2^k\le M$. Hoeffding's inequality for averages of signs and a union bound give

$$
\Pr\left(\exists A\in\mathcal F:\ |b_A-m_A|\ge\tau\right)
\le 2M\exp(-n\tau^2/2)=\alpha.
$$

On the complement every null statistic in this family lies strictly below threshold in magnitude. A first erroneous selection is impossible. Initial tests belong to the family, and until any such error, $P\subseteq S$ so every extension of an unselected coordinate also belongs. This covers adaptive reuse of the rows without conditioning on the selected set. It applies separately to each fixed target, including conditional on a random target independent of the rows.

Every strong statistic passes. The first batch therefore includes $P_0$. At each later incomplete stage, the first missing coordinate in the stipulated order has its witness among the current tests. No batch can overflow since all additions belong to $S$ and $k\le K$. Induction gives exact recovery. $\square$

## Proposition 2. All cell predictions

If support failure has probability at most $\delta$, the probability of support failure **or** any incorrect truth-table entry is bounded by

$$
\delta + 2^k \exp\!\left[-\frac n{2^k}
\left(1-2\sqrt{q(1-q)}\right)\right].
$$

**Proof.** Analyze the table on the fixed true coordinates regardless of selection. For cell $a$, each row contributes $Z_i=\mathbf1\{X_{i,S}=a\}E_i$ to its correct-minus-incorrect count. Count ties and empty cells as potential errors. For $\lambda>0$,

$$
\Pr\left(\sum_i Z_i\le 0\right)
\le \left[1-2^{-k}+2^{-k}\{(1-q)e^{-\lambda}+qe^\lambda\}\right]^n.
$$

Use $\lambda=\frac12\log((1-q)/q)$, taking the limit at $q=0$, then $1-u\le e^{-u}$. Sum over the $2^k$ cells and add support failure. On exact recovery the implemented and fixed tables coincide. This avoids any independence assumption between screening and decoding. $\square$

## A certificate for the selector at 4,096 bits

Let $s$ choose between testing $a=b$ and $c=d'$ in sign convention. The signed output is

$$
f=\tfrac12(ab+cd'+sab-scd').
$$

Both pairs expose the four data coordinates. Either triple then exposes $s$. All four nonzero coefficients have magnitude $0.45$ after 5% noise. At $n=768$, $K=8$, $\alpha=0.05$, the cutoff at dimension 1,024 is $0.212031$, so Proposition 1 applies. At 4,096 it is $0.226780$, just above half the signal.

Retain the same union bound for null statistics only. For any fixed witness of magnitude $w>\tau$, failure implies a deviation of at least $w-\tau$ against its population sign. One-sided Hoeffding bounds this probability by $\exp[-n(w-\tau)^2/2]$. Requiring all four witnesses suffices. The total failure probability for support and the complete table is at most

$$
0.05+4\exp[-768(0.45-\tau)^2/2]
+32\exp[-768(1-2\sqrt{0.05\cdot0.95})/32]
<0.050043.
$$

This guarantee concerns one random training sample for one fixed selector and every clean input simultaneously. The eight scaling runs are separate empirical observations.

## Scope and antecedents

[Mossel, O'Donnell and Servedio (2004)](https://doi.org/10.1016/j.jcss.2004.04.002) study learning functions of a few relevant Boolean variables. Their [Fourier search and recursive restriction argument](https://www.stat.berkeley.edu/~mossel/publications/learning_k.pdf) already uses low-degree coefficients to reveal relevant coordinates. [Abbe, Boix Adserà and Misiakiewicz (2023)](https://proceedings.mlr.press/v195/abbe23a.html) study leap complexity, which tracks how many new variables appear when ordering the target's terms. Our condition allows multiple initial pairs but requires each later witness to expose just one new variable, with a quantitative margin under noise. Their SGD results concern different algorithms and assumptions. These proofs specialize elementary concentration to this particular screen.

A three-way sign product has no singleton or pair signal. A five-bit conjunction has every nonconstant signal on its support of magnitude $0.9/16$ at this noise level, well below the main cutoff. See [the rare-rule experiment](RARE.md). The dense task violates the cap, and training proxies violate independence. None of these failures establishes a general statistical impossibility.
