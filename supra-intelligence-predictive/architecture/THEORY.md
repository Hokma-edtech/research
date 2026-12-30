# Which parts of a computation tree can its outputs reveal?

[Study](README.md) · [Reconstruction](recover.py) · [Finite checks](test_architecture.py) · [Precedents](RELATED.md)

## 1. Model and query complexity

There are $n\ge2$ named inputs and one output, each in an alphabet of size $q\ge2$. Every input occurs once in a full rooted binary tree. Its shape and the deterministic operations at the nodes are unknown. No intermediate message has more than $q$ possible values. The learner is given a reference input $r$ at which changing any one coordinate over all $q$ values yields all $q$ possible outputs. A query at any input reveals a single final output. The goal is exact functional recovery, including the description of all possible tree shapes up to flips of siblings. Query sets need not stay near the reference.

Put

$$B=1+n(q-2)+\binom n2(q-1)^2,\qquad
 t_2=0,\quad t_3=6,\quad t_q=(q-1)^3\quad(q\ge4).$$

**Theorem 1.** The deterministic worst-case number of queries with a fixed design is exactly

$$Q_{\rm fixed}=B+\binom n3 t_q.$$

With adaptive queries,

$$B\le Q_{\rm adaptive}\le B+2\sum_{j=2}^{n-1}\lceil\log_2(2j-1)\rceil.$$

For $q=2$ both costs equal $B$. For every fixed $q\ge3$, the leading terms are quadratic under adaptation and cubic for a fixed design. These counts concern final-output calls, not time or memory.

## 2. Canonical form and ambiguity

Write $e=F(r)$. On every edge send the output that would be observed with the entire exterior of that subtree at reference. This is a valid renaming. Vary one leaf below that edge. The $q$ distinct final outputs require $q$ distinct messages, saturating the edge. Its exterior evaluation therefore gives a bijection to the output alphabet. Every reference message is now $e$, and both arguments of every local operation have $e$ as an identity, since each child attains all values. Leaves are the observed unary permutations. They need $q-2$ nonreference queries each once $e$ is known, since bijectivity supplies the last entry.

Vary two leaves, using the inverse unary permutations to choose their normalized values. All other branches are neutral. Their output table equals the gate at their lowest common ancestor in the specified argument order. It takes $(q-1)^2$ new calls, as the identity row and column are known.

Color each pair by its table up to transposition. Collapse edges joining equal-colored internal nodes. The resulting tree is determined by pair colors. Indeed, deleting all edges of the root color from the complete graph on the leaves gives exactly the root child blocks. Each internal child is connected by cross edges between its own children, whose color differs from the root. Deleting any other color leaves the graph connected across the root split. Recurse. This is the symbolic ultrametric construction of Böcker and Dress specialized to these colors.

Within a collapsed node choose one representative operation $h$, exchanging children where necessary. If $h$ is nonsymmetric the oriented pair tables give the linear order of its $k$ child blocks. For a symmetric operation child order is immaterial. If $h$ is associative all bracketings agree. The number of compatible shapes at this node is therefore $(2k-3)!!$ in the symmetric case and $\binom{2k-2}{k-1}/k$ in the ordered case. These are the counts of unordered rooted binary hierarchies on named leaves and of binary bracketings in a fixed order, respectively.

Suppose $h$ is nonassociative. Pick three child blocks, vary one representative input per block, and leave the rest at reference. In the ordered case the two possible functions are $h(h(a,b),c)$ and $h(a,h(b,c))$. One discrepancy determines which grouping occurs. In the symmetric case there is a third possibility $h(h(a,c),b)$. The three functions are pairwise distinct since equality of any two would give associativity by symmetry and permutation. Choose one input separating any two surviving functions. At most two calls identify the closest pair. These triples determine the unique binary refinement by the insertion proof below. Consequently the total number of shapes is the **product** of the stated factors over associative components. Nonassociative components contribute one. Gate labels in any fixed compatible hierarchy are forced by pair tables, up to child flips and latent state names.

## 3. Inserting leaves from chosen triples

In a component with $j$ already inserted children, a new child attaches on one of $2j-1$ incoming edges, including a stem above the root. For $m>1$ remaining candidate edges choose an internal vertex with no incident branch containing more than $\lceil m/2\rceil$ candidates. To see existence, walk toward an overweight branch until none exists. Upon traversing an edge the reverse count is at most $m$ minus the previous count plus one for the edge itself. It cannot be overweight. A leaf cannot be the stopping point.

Use one existing representative from each downward branch and the new child. The closest pair tells whether the attachment is in the left branch, the right branch or the remaining branch. Thus at most $\lceil\log_2(2j-1)\rceil$ comparisons suffice. For a nonsymmetric gate insert in block order, so the new leaf is always on the right at its insertion edge. For all components combined, the sum of $k-1$ over their degrees $k$ equals $n-1$. The comparison bound summed up to $k-1$ has nondecreasing increments, so pooling the sizes gives the bound in Theorem 1. The structural insertion technique has a direct antecedent in ordinal tree search.

## 4. Lower bounds that allow arbitrary probes

**Pairs and rays.** Fix the reference at zero. For $q\ge3$ choose unit zero and use a common operation sending any two nonunits to a constant $s\ne0$. Every pair can be made siblings. Modify their gate in one nonunit cell to a different nonunit value. All inputs outside that specific two-coordinate point are unchanged, since a further active leaf masks the modification. Hence every pair point must be queried even on the default function. For $q=2$ use OR, replacing a chosen sibling gate with XOR. Only that pair point changes.

For $q\ge3$ all nonreference rays must be queried at least $q-2$ times each, since two omitted nonreference unary entries can be transposed invisibly in the default function. To force the extra one, choose two possible units zero and one and $s=2$. Output $s$ whenever at least two coordinates are active. On each ray assign distinct outputs from the other $q-2$ symbols for the first $q-2$ distinct requests. If one ray is completed or the reference requested, settle on zero as the unit and complete all permutations. Before either event the two choices remain indistinguishable. This is a consistent adversary. Pair necessity continues to apply to any completed default representation. For $q=2$, on the OR path the pair replies alone are all one and also fit complemented parity with reference output one. One more call is needed. This proves the adaptive lower bound $B$.

**Triples, fixed design.** Make a chosen set of three inputs a subtree. Compare the two associations of a common unital operation there. Outside this subtree take the first nonzero value with all outside inputs first. A disagreement survives only if all other inputs are at reference. On four symbols take unit zero and use the following nonzero subtable,

$$
\begin{pmatrix}
1&3&3\\
1&2&3\\
3&3&3
\end{pmatrix}.
$$

The two bracketings disagree exactly at $(1,2,1)$. New nonzero symbols in a larger alphabet always produce 3 when paired with any nonzero symbol. The disagreement stays unique. Independent input permutations fixing zero move it to any desired triple point. These encodings are unknown when fixing the design. Every such point is compulsory for $q\ge4$.

For $q=3$ the subtables

$$
\begin{pmatrix}2&2\\1&2\end{pmatrix},\qquad
\begin{pmatrix}2&1\\1&0\end{pmatrix}
$$

have associator disagreements on $\{111,121\}$ and $\{112,211\}$ respectively, at Hamming distances one and two. Input permutations and independent swaps of nonzero symbols generate every nonantipodal pair in the three-cube. Any three omitted points contain such a pair. At least six triple queries are necessary. These requirements add to the unary and pair requirements. For $q\ge3$ higher-order queries do not break the default unary ambiguity. For $q=2$ the adaptive lower bound already suffices.

**Fixed upper bound.** Use the reference, $q-2$ points per ray and every pair. For $q\ge4$ include all triples. For $q=2$ both unital operations at a fixed unit are associative. For $q=3$ omit the two antipodal triple assignments that choose the smallest nonreference raw value on each axis or the largest on each. Normalizing preserves antipodality. The [exhaustive check](test_architecture.py) considers all $3^4=81$ tables with unit zero. The counts at discrepancy sizes $0,2,3,4,5,6,7,8$ are respectively $11,14,8,18,12,12,4,2$. No two-point discrepancy is antipodal. Thus any two different bracketings can still be distinguished. This also covers any two symmetric candidates by permuting variables. The enumeration is reproduced by filling the free $2\times2$ subtable with all four-tuples over $\{0,1,2\}$, forming the eight comparisons $h(h(a,b),c)\ne h(a,h(b,c))$ for $a,b,c\in\{1,2\}$, and checking their count and positions. The unobserved triple points are never required by [the fixed design](recover.py). This proves Theorem 1.

## 5. Passive data and noise

**Theorem 2.** For $q\ge3$, independent uniform inputs, noiseless labels, and $0<\delta\le1/8$, the minimax passive sample size for exact functional recovery with probability at least $1-\delta$ is

$$\Theta\big(q^n[\log(nq)+\log(1/\delta)]\big).$$

**Proof.** Seeing every point of the fixed design suffices. Each is missed with probability at most $\exp(-N/q^n)$ after $N$ observations. A union bound proves the upper estimate since the design has polynomial size.

Pair the leaves into $\lfloor n/2\rfloor$ disjoint sibling pairs plus any leftover singleton. Within each pair, fill each nonunit cell independently with one or two, equiprobably. Merge the blocks using a gate with unit zero returning one on any two nonunits. All $M=\lfloor n/2\rfloor(q-1)^2$ hidden bits then affect just one input each, namely the corresponding pair point. Put $D=q^n$. If $U$ bits have not been observed, even the best estimator has conditional success at most $2^{-U}$. The mean $\mu=\mathbb EU=M(1-1/D)^N$, and the missing indicators have nonpositive covariances since $(1-2/D)^N\le(1-1/D)^{2N}$. Cauchy–Schwarz gives $\Pr(U>0)\ge\mu/(1+\mu)$. Average error at most $\delta$ requires $\mu\le2\delta/(1-2\delta)$. Taking logs proves the lower bound. The claim concerns exact equality everywhere. Predicting accurately in mean can be far easier.

**Independent output errors.** If each answer is wrong with probability at most $\eta<1/2$ independently, use a plurality over an odd number $R$ of repetitions per distinct probe. The chance of any wrong aggregate on a noiseless path of at most $L$ queries is bounded by $L\Pr(\mathrm{Binomial}(R,\eta)>R/2)$, using the first error along the path. Persistent faults can violate this guarantee.

**No unconditional membership test.** Altering a single output at distance four or more from the reference preserves every queried value. The altered map cannot be in the class, by uniqueness of functional reconstruction. A successful internal check cannot validate the modelling assumption on arbitrary black boxes.

### Symmetric noise in the passive experiment

The passive order extends to independent substitutions with probability $\eta<(q-1)/q$, each replacement uniform among the other $q-1$ symbols. Put $h=(\sqrt{1-\eta}-\sqrt{\eta/(q-1)})^2$. With the hypotheses and notation of Theorem 2, the sharp order is now

$$
 \Theta\!\left(\frac{q^n}{h}[\log(nq)+\log(1/\delta)]\right).
$$

**Upper bound.** Estimate every fixed-design value by plurality. For a given wrong symbol, a tie or reversal of counts implies a tie or reversal of the corresponding likelihoods. With $k$ observations of this point the event has probability at most $(1-h)^k$, the affinity of the two laws. Indeed on that event the geometric mean of the likelihoods dominates the true likelihood. The empty sample has affinity one. Averaging the binomial count gives $(1-h/D)^N$. Multiply by $(q-1)Q_{\rm fixed}$ to cover all choices.

**Lower bound.** The noiseless lower bound suffices for $h\ge1/2$ by simulation. For $h<1/2$ use the same $M$ independent bits as above. Condition on the sample inputs, and let $k_j$ be the count of the input exposing bit $j$. In equal-prior binary testing the total variation is at most the square root of one minus squared affinity by Cauchy–Schwarz. The minimum bit error $e_j$ is therefore at least $(1-h)^{2k_j}/4\ge\exp(-4hk_j)/4$. The posterior factors into independent components with independent data groups under the prior conditional on the inputs. The best conditional probability of recovering all bits, averaged over the labels, is $\prod_j(1-e_j)$. Markov's inequality gives $\sum_j k_j\le 2NM/D$ with probability at least $1/2$. On this event Jensen's inequality implies $\sum_j e_j\ge(M/4)\exp(-8hN/D)$. Thus

$$
 \delta\ge\tfrac12\left[1-\exp\left\{-\tfrac M4\exp(-8hN/D)\right\}\right].
$$

Since $M\ge4$ and $0<\delta\le1/8$, rearrangement proves the lower order. This is a theoretical result for exact passive recovery. The experiments with noisy four-state trees use repeated active probes instead.
