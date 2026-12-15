# Troncature renforcée et préfiltrage

On conserve les notations de [la note sur la parité](PARITE.md). Toutes les estimations ci-dessous sont uniformes pour les puissances de deux $N\to\infty$, donc pour $N=N_r$. Elles utilisent le théorème des nombres premiers, Brun–Titchmarsh et Bombieri–Vinogradov. Les preuves analytiques sont données sur papier.

## 1. Audit de la bande autour de la racine

Posons $L=\log N$, $l=\log L$, $0<\varepsilon<\delta/5$ et $D=\sqrt N\exp(-L^\varepsilon)$, où $\delta=1-(1+\log\log2)/\log2$. Pour $D\le X\le \sqrt N$, soit $M_X(b)=\sum_{D<d\le X,\ d\mid b}\mu(d)$.

**Support.** On reprend le §3.1 de [PARITE.md](PARITE.md) avec le seuil auxiliaire $Z=N^{1/(10000l)}$, distinct du seuil de préfiltrage. Notons $\nu(n)$ le nombre de premiers impairs $\le Z$ divisant $n$. Prenons $\alpha=1/\log2$, $h=\lceil\alpha l\rceil$, $k=\lfloor(\alpha-1)l\rfloor$ et $u=\alpha/2$.

- Pour $\nu(b)\ge h$, le moment binomial d'ordre $k$ et Brun–Titchmarsh donnent $O(N/L)\,(l+O(1))^k/(k!\binom hk)$. Tous les modules sont $\le Z^k$ et $N$ est inversible modulo chacun. Stirling donne l'exposant $1+(1-\alpha+\alpha\log\alpha)=1+\delta$.
- Pour $\nu(b)<h$, chaque diviseur dans la bande donne une paire $b=de$ où $\nu(b)=\nu(d)+\nu(e)$, car $b$ est sans carré. L'indicatrice est majorée par $u^{\nu(d)+\nu(e)-h}$ sur cette plage. On garde l'exclusion des $\ell\le Z$ qui divisent $N-de$. Pour $\ell$ impair, la moyenne locale est $1-(3-2u)/\ell+((1-u)^2+1)/\ell^2$, car la congruence $de=N\bmod\ell$ exclut $\ell-1$ couples inversibles. Le produit des moyennes est $L^{-3+2u+o(1)}$, et $u^{-h}=L^{-\alpha\log u+o(1)}$. L'égalité $3-2u+\alpha\log u=1+\delta$ suit de $\alpha\log2=1$.

Dans le second cas, $O(1+L^\varepsilon)$ rectangles dyadiques suffisent, avec aire $O(N)$ et côtés $N^{1/2+o(1)}$. Bonferroni à l'ordre pair $J=2\lfloor50l\rfloor$ emploie des produits $a\le N^{0.01}$. Au terme principal la somme des pertes locales est au plus $2l$ pour $N$ assez grand. Le reste est $(2l)^{J+1}/(J+1)!$. L'erreur par rectangle et par module est $O(a(D_1+E_1)+a^2)$ pour les côtés $D_1,E_1$, en comptant les $a^2$ classes avec des poids de module $\le1$. Globalement elle est $N^{0.52+o(1)}$. Le support sur $\mathcal H_r$ est donc $O(N L^{-1-\delta+\varepsilon+o(1)})$.

**Second moment.** L'expansion du §3.2 de [PARITE.md](PARITE.md) utilise $d=gu,d'=gv,b=guvw$, avec $(u,v)=1$. La majoration de Bonferroni s'applique au carré $M_X(b)^2$. Une fois ce carré développé, on conserve ses coefficients signés. Voici le contrôle des trois plages pour $u$, où $U_1$ est le bord inférieur dyadique, différent du terme principal $U$.

1. Pour $U_1\ge N^{0.1}$, fixer $g,v,w$. L'intervalle en $u$ est l'intersection de sa boîte, de $D<gu\le X$ et de $guvw<N$. Ses extrémités sont indépendantes du module $a\le N^{0.01}$. Le poids est $\mu(u)\mathbf1_{(u,gv)=1}$ et la congruence impose une classe réduite dès que $(gvw,a)=1$. L'identité de convolution avec $c\mid(gv)^\infty$ du §3.2 est valable premier par premier. Pour $c\le N^{0.01}$, les extrémités après division sont $\asymp U_1/c\ge N^{0.09}$ si l'intervalle est non vide. Le théorème 1.1(b) de [Granville–Shao](https://arxiv.org/pdf/1706.05710) s'applique à $\mu$. Dans sa classe $\mathcal C$, $\Lambda_\mu=-\Lambda$, la restriction aux premiers vaut $-\mathbf1_{\mathcal P}$ et Siegel–Walfisz est classique. On applique le théorème à chacune des deux extrémités. Le terme de référence sur les classes réduites est estimé par la même convolution, cette fois avec $c'\mid a^\infty$, puis le théorème des nombres premiers pour $\mu$ jusqu'à $c'\le\sqrt{U_1/c}$ et Rankin au-delà. Le coût de $\sum_{a\le N^{0.01}}1/\varphi(a)$ est $O(L)$. Pour les grands $c>N^{0.01}$, le reste par $g,v,w$ est $O(U_1 L N^{-0.005+o(1)}+N^{0.01}\sqrt{U_1}N^{o(1)})$. Le second terme provient du $+1$ dans le comptage d'une progression. Les bornes utilisent $\prod_{q\mid gv}(1-q^{-1/2})^{-1}=\exp(O(\sqrt L))$. En sommant sur $O(N/U_1)$ choix et $O(L^3)$ boîtes, la contribution est $O_C(NL^{-C})$ pour tout $C$ fixé.
2. Pour $\exp(l^4)<U_1<N^{0.1}$, compter $w$ avec la borne $N/(guv)$ et la progression modulo $a$. La somme des $O(1)$ sur toute la zone $U_1<N^{0.1}$ est $O(N^{0.61}L^3)$, grâce à $gv\le \sqrt N$. Dans $N/(aguv)$, la somme de $\mu(u)/u$ sur l'intervalle de $u$ avec $(u,gva)=1$ est $O_C(L^{-C})$. Par convolution, les $c\le\sqrt{U_1}$ relèvent du théorème des nombres premiers pour $\mu$, avec sommation partielle. Les autres coûtent $O(U_1^{-1/(2l)}l^{O(1)})$ par le produit eulérien à l'exposant $1-1/l$. Les autres sommes harmoniques et les boîtes coûtent une puissance fixe de $L$.
3. Pour $U_1\le\exp(l^4)$, on regroupe toute la plage avant de majorer la somme principale. La somme des $\lambda_a/a$ pour $(a,guv)=1$ est comprise entre 0 et $O(l^2/L)$, par Bonferroni et Mertens, avec $\prod_{q\mid guv}(1-1/q)^{-1}=O(l)$. Les trois sommes harmoniques portent sur $u\le2\exp(l^4)$, $v\le u\exp(L^\varepsilon)$ et $D/(2\exp(l^4))<g\le\sqrt N$. Leur produit est $L^{2\varepsilon+o(1)}$.

Pour les deux produits eulériens utilisés dans la convolution, on peut séparer les premiers $\le L$ des $O(L/l)$ premiers plus grands qui divisent un entier $\le N^3$. Cela donne les bornes du §3.2 avec constantes indépendantes des variables. Le second moment est donc $O(NL^{-1+2\varepsilon+o(1)})$ uniformément en $X$.

**Intégration.** Cauchy–Schwarz donne $O(N L^{-1-\delta/2+3\varepsilon/2+o(1)})$ pour $\sum_{p\in\mathcal H_r}|M_X(b)|$. On a $W(b)-W_\varepsilon(b)=\int_D^{\sqrt b}M_X(b)\,dX/X$, pour $N$ assez grand. Après passage en valeur absolue on peut remplacer la borne supérieure variable par $\sqrt N$, puis intervertir somme et intégrale. La longueur logarithmique vaut $L^\varepsilon$. Le poids $\log p\le L$ donne
$$
\sum_{p\in\mathcal H_r}\log p\,|W(b)-W_\varepsilon(b)|
\ll NL^{-\delta/2+5\varepsilon/2+o(1)}.
$$
Pour $\varepsilon=0{,}01$, l'exposant d'économie avant le $o(1)$ est $0{,}018035666\ldots$. La conclusion reste valable après restriction à tout sous-ensemble de candidats ou multiplication par un signe.

## 2. Préfiltrage et terme principal

Le seuil peut varier dans toute la plage
$$
2\le z\le\exp\!\left(\frac{L^\varepsilon}{1000l}\right).
$$
On écrit $P(z)=\prod_{2<\ell\le z}\ell$. Posons $H=L^{30}$ et développons $\mu^2(b)$ en somme sur $h^2\mid b$. Dans le filtre exact on peut imposer $(hd,2P(z))=1$ avant toute approximation. En coupant $h$ à $H$, la queue absolue est $O(NL^3\sum_{h>H}\tau(h^2)/h^2)$, donc $o(N)$, comme au §2 de [PARITE.md](PARITE.md).

**Poids signés et modules.** Pour $h\le H,\ d\le D$, remplacer l'indicatrice de $(b,P(z))=1$ par la somme de Bonferroni à l'ordre pair $J=2\lfloor50l\rfloor$. Son erreur absolue est majorée par la somme des indicatrices $k\mid b$, pour $k\mid P(z)$ à exactement $J+1$ facteurs. Estimer ce reste après avoir pris la valeur absolue des poids en $h,d$. Le module CRT vaut $8k[h^2,d]$, avec une seule classe réduite. Pour $h$ fixé, la partie $k$ est déterminée par ses facteurs $\le z$. Chaque module provient d'au plus $\tau(h^2)$ valeurs de $d$. Même à l'ordre $J+1$, $\log k\le(0.101+o(1))L^\varepsilon$, ce qui place les modules sous $\sqrt N/L^C$ pour tout $C$ fixé. On applique Bombieri–Vinogradov à la somme de $\log p$ et on traite le poids logarithmique en $p$ par sommation partielle. La multiplicité totale $\sum_{h\le H}\tau(h^2)\ll H^{3/2}$ est absorbée par l'économie arbitraire en $L$.

Au terme principal, le reste de Bonferroni coûte $O(N L^2 S_z^{J+1}/(J+1)!)$, avec $S_z=\sum_{2<\ell\le z}1/(\ell-1)\le(\varepsilon+o(1))l$ au seuil maximal. Le facteur $L^2$ paie le poids de $d$ et la somme en $(h,d)$ de $1/\varphi([h^2,d])$. L'économie est $O(NL^{-100})$ dans cette plage. Pour $z=L^B$ avec $B$ fixe, $S_z=O_B(1+\log l)$ donne toute puissance de $L^{-1}$. On rétablit ainsi le produit exact des facteurs $\le z$. Au terme principal, rétablir la somme en $h$ au-delà de $H$ coûte $o(N)$ par $\sum_{d\le D}1/\varphi([h^2,d])\ll L\tau(h)/(h\varphi(h))$ pour $h,d$ sans carré. Tous ces restes sont uniformes.

**Facteurs et convolution.** Pour $2<\ell\le z$, la densité est $1-1/(\ell-1)$. Pour $\ell>z$, les facteurs sont $K_\ell=1-1/(\ell(\ell-1))$ et $\rho(\ell)=(\ell-1)/(\ell(\ell-1)-1)$ pour le multiplicateur si $\ell\mid d$. On multiplie les densités indépendantes pour obtenir $K_z$. Soit $j_z$ le coefficient de la série $J_z(s)=\zeta(1+s)\sum_{(d,2P(z))=1}\mu(d)\rho(d)d^{-s}$. Ses facteurs aux $\ell\le z$ sont les $(1-\ell^{-1-s})^{-1}$, y compris $\ell=2$. Au-delà, les facteurs sont
$$
\frac{1-\rho(\ell)\ell^{-s}}{1-\ell^{-1-s}},\qquad
\rho(\ell)-1/\ell=O(\ell^{-3}).
$$
Les identités locales, pour $\ell>2$, sont
$$
\frac{1-1/(\ell-1)}{1-1/\ell}
=K_\ell\frac{1-\rho(\ell)}{1-1/\ell}
=\frac{\ell(\ell-2)}{(\ell-1)^2}.
$$
Le facteur 2 donne donc $K_zJ_z(0)=\mathfrak S$.

On a $\sum_n|j_z(n)|\ll\log(2z)$. Pour tout $0<\theta\le1/4$ fixé, les facteurs $\ell\le z$ donnent aussi $\sum_n |j_z(n)| n^\theta\le \exp(O_\theta(z^\theta))$. Au seuil exponentiel, choisir $\theta=\min(1/4,1/\log(2z))$ et utiliser la borne plus forte $\sum_n|j_z(n)|n^\theta\ll\log(2z)$. En effet, $\sum_{\ell\le z}(\ell^\theta-1)/\ell=O(1)$, par $\ell^\theta-1\ll\theta\log\ell$ et Mertens. Les coefficients des facteurs $\ell>z$ sont absolument sommables avec ce poids, uniformément.

Dans le terme principal, écrire $d=mn$ par convolution avec $\mu(m)/m$. Les $n>\sqrt D$ coûtent $O(L^2\log(2z)D^{-\theta/2})=o(1)$ avant intégration. Pour $n\le\sqrt D$, utiliser $\sum_{m\le D/n}\mu(m)/m=O_C(L^{-C})$ et $\sum_{m\le D/n}\mu(m)\log m/m=-1+O_C(L^{-C})$. On obtient $J_z(0)+o(1)$ pour la somme pondérée, uniformément. Le facteur $1/4$ du modulo 8 et la longueur $N/3$ de l'intervalle donnent
$$
U_z=\frac{\mathfrak S}{12}N+o(N).
$$

## 3. Conservation

Un complément premier dans l'intervalle est $>z$. Le sélecteur exact donne donc le même poids total avec ou sans filtre. La troncature est absolue au §1, ce qui donne $U_z+V_z=U+V+o(N)$, en notant $U,V$ les termes de [PARITE.md](PARITE.md). Comme $U_z=U+o(N)$, on obtient $V_z=V+o(N)$. Le [crible de la somme bilinéaire](BILINEAR.md) utilise cette conservation pour retirer deux plages supplémentaires de diviseurs.
