# Réduction de la somme bilinéaire signée

Soit $N=N_r$, $I=(N/3,2N/3)$, $L=\log N$, $l=\log L$. Les conclusions analytiques sont uniformes dans les puissances de deux. Le [préfiltrage](ROUGH.md) permet de prendre $z=\exp(L^\varepsilon/(1000l))$ pour $\varepsilon\in(0,\delta/5)$. Ci-dessous on fixe ce seuil, $D=\sqrt N\exp(-L^\varepsilon)$, et $P(z)=\prod_{2<\ell\le z}\ell$.

## 1. Passage exact aux diviseurs et aux cofacteurs

Pour un nombre sans carré $b=de$, la multiplication par $\mu(b)$ donne $\mu(d)\mu(b)=\mu(d)^2\mu(e)$. Pour un entier quelconque, cette dernière formule reste vraie avec le facteur $\mathbf1_{(d,e)=1}$ au membre de droite. Un premier commun donne un carré dans $b$ et les deux membres s'annulent. Le poids $2\log(\sqrt b/d)$ devient $\log(e/d)$.

Soit $\mathcal B_z(N;D)$ la somme sur $d\le D,\ de\in I,\ de\equiv5\bmod8$, avec $(de,P(z))=(d,e)=1$, du poids
$$
\mu^2(d)\mu(e)\Lambda(N-de)\log(e/d).
$$
Le passage des premiers aux puissances premières coûte $O_\xi(N^{1/2+\xi}L^3)$ pour tout $\xi>0$. Il y a $O(\sqrt N L)$ puissances premières d'exposant au moins deux, avec poids $\le L$. Pour chacune, il y a au plus $\tau(N-p)\ll_\xi N^\xi$ diviseurs, et $|\log(e/d)|\le L$. Par conséquent,
$$
V_z=-\tfrac12\mathcal B_z(N;D)+o(N),\qquad
\frac{e}{d}>\tfrac13\exp(2L^\varepsilon).
$$
Le second fait découle de $de>N/3$ et de $d\le D$.

## 2. Deux plages négligeables après le préfiltrage

Posons
$$
Q=\log z,\qquad
Y=\exp(Q^2/l),\qquad
H_*=\frac{\sqrt L\,Q}{l},\qquad
D_*=\sqrt N\exp(-H_*).
$$
À partir d'un certain $N$, on a $z<Y<D_*<D$ et $H_*/L^\varepsilon\to\infty$. Les contributions de $1<d\le Y$ et de $D_*<d\le D$ sont chacune $o(N)$, même avec la valeur absolue **sur chaque terme**.

**Crible pour $e$ à $d$ fixé.** Pour $d\le\sqrt N$ admissible, l'intervalle en $e$ a longueur $E=N/(3d)\asymp N/d$. On omet les contraintes de parité et de coprimalité avec $d$ pour majorer le nombre de $e$ admissibles avec $N-de$ premier. Pour les $\ell\le z$ impairs, on exclut $e=0$ et $e=N/d$ modulo $\ell$. Les deux racines sont distinctes, car $\ell\nmid dN$. Pour $z<\ell\le y=N^{1/1000}$, on exclut la seconde racine si $\ell\nmid d$, et aucune classe si $\ell\mid d$. Un premier $N-de>N/3$ survit à ces exclusions. Pour chaque module sans carré $a$ composé de premiers de crible, le décompte vaut $E\,g(a)+O(2^{\omega(a)})$, où $g(a)=\prod_{\ell\mid a}\nu_\ell/\ell$ et $0\le\nu_\ell\le2$ est le nombre de racines. Le lemme fondamental du crible supérieur s'applique au niveau $E^{2/5}$ et avec $y$ ci-dessus. Sa condition de dimension au plus deux suit de $g(\ell)\le 2/\ell$ et du produit de Mertens, avec constante absolue. Le rapport $\log(E^{2/5})/\log y$ est au moins $199$ pour $N$ assez grand. Les restes de dénombrement totalisent $O(E^{2/5}\log(2E))$, en utilisant $2^{\omega(a)}\le\tau(a)$. Le produit de crible est
$$
\ll \frac{1}{LQ}\prod_{\ell\mid d,\ \ell>z}(1-1/\ell)^{-1}\ll\frac{1}{LQ}.
$$
Le produit correctif est $O(1)$ uniformément car $\sum_{\ell\mid d,\ \ell>z}1/\ell\le L/(z\log z)$. Pour le crible à dimension majorée, voir [Ford, Sieve Methods, lemme fondamental](https://ford126.web.illinois.edu/sieve2023.pdf).

**Somme en $d$.** Sur chaque boîte $[A,2A)$ avec $A\ge z/2$, le nombre de $d$ impairs admissibles est $O(A/Q)$. On le majore par crible de dimension un jusqu'à $z^{1/1000}$ et niveau $A^{2/5}$, ce qui donne le produit $O(1/Q)$, avec un reste $O(A^{2/5})$. Il n'y a aucun $d>1$ admissible $\le z$. Les restes du crible en $e$ après sommation sur tous les $d\le\sqrt N$ coûtent $O(N^{7/10}L^3)$ avec les poids logarithmiques. Le passage des puissances premières relève du §1.

Pour $d\le Y$, la somme harmonique admissible est $O((1+\log Y)/Q)$, et $\Lambda(N-de)\log(e/d)\le L^2$ sur les premiers. Le produit des deux cribles donne $O(N(1+\log Y)/Q^2)=O(N/l)$ pour $1<d\le Y$.

Pour $D_*<d\le D$, la longueur logarithmique en $d$ est $\le H_*$, et $\log(e/d)\le 2H_*$. Le même calcul donne
$$
O\!\left(\frac{N H_*(1+H_*)}{L Q^2}\right)=O(N/l^2).
$$
Cette dernière estimation vaut aussi pour la variation de $U_z$ quand on remplace $D$ par $D_*$, car les poids des diviseurs y ont les mêmes majorantes. La propriété $\log(e/d)>2H_*-\log3$ est donc disponible pour tous les termes gardés.

## 3. Les deux contributions à estimer

On isole
$$
T_1(N)=\sum_{\substack{b\in I,\ b\equiv5\bmod8\$b,P(z))=1}}
\mu(b)\Lambda(N-b),
\qquad
T_2(N)=\mathcal B_z(N;Y<d\le D_*).
$$
Pour \(d=1$, $\log b=L+O(1)$. La même majoration de crible en $e=b$ donne $\sum|\mu(b)|\Lambda(N-b)\ll N/Q$, à une erreur négligeable près sur les puissances premières. On obtient ainsi, pour le nombre pondéré de couples de premiers centraux,
$$
\sum_{\substack{p+q=N,\ p,q\in I\\ p,q\ \mathrm{premiers},\ p\equiv3\bmod8}}
\log p\,\log q
= \frac{\mathfrak S}{12}N-\frac12\big(LT_1(N)+T_2(N)\big)+o(N).
$$
Il suffit de majorer $LT_1+T_2$ par $(1-\eta)\mathfrak S N/6$ uniformément sur $N_r$ pour un $\eta>0$ fixe. On peut viser une borne unilatérale sur chaque terme avec une somme de constantes strictement inférieure à $\mathfrak S/6$. Chercher $T_1=o(N/L)$ et $T_2=o(N)$ serait suffisant. Le crible donne actuellement $|T_1|\ll N/Q$, où $Q=o(L)$.

## 4. Ce que couvrent les méthodes examinées

- Dans le découpage de Huang–Li, le passage aux diviseurs complémentaires fait intervenir une distribution en progressions tordue par $\mu(N-n)$. Ici le terme sans signe est conservé avec un préfiltrage et deux plages de diviseurs sont contrôlées en valeur absolue. La corrélation individuelle du terme $d=1$ garde les arguments $b$ et $N-b$. [Huang–Li, §§1–3](https://arxiv.org/abs/2005.03811)
- Pour $T_1$, un résultat sur les premiers translatés à décalage fixé concerne $p+h$, avec $h$ indépendant de la taille de sommation. Ici le coefficient de $p$ est $-1$ et le décalage $N_r$ grandit avec cette taille. Il faudrait une borne spécifique pour des formes de pentes opposées sur $I$, à une précision $o(N/L)$ pour obtenir l'annulation souhaitée. Les théorèmes en moyenne sur les décalages laissent ouverte la possibilité que tous les $N_r$ soient exceptionnels. [Lichtman, moyennes sur les décalages](https://academic.oup.com/qjmath/article/73/2/729/6446139) · [Hughes, théorèmes 3 et 12, prépublication](https://arxiv.org/abs/2612.15815)
- Pour $T_2$, l'identité de Vaughan ou de Heath–Brown appliquée à $\Lambda(N-de)$ introduit par exemple une factorisation $uv=N-de$ dans les morceaux bilinéaires. Avec $d,u$ fixés, la condition $de\equiv N\bmod u$ contraint $e$, mais le coefficient de $v=(N-de)/u$ conserve la dépendance en $e$. Les sommes de Möbius en progression du §1 de [ROUGH.md](ROUGH.md) traitent une variable libre après dénombrement. Elles ne fournissent pas, seules, la dispersion avec ce poids. Les estimations de Kloosterman dans les théorèmes de distribution à grands modules exigent des structures de poids précises. Il reste à démontrer qu'elles contrôlent les morceaux du poids $\mu(e)$, avec l'intervalle, le préfiltre et le décalage de $T_2$. [Lichtman, dispersion et grands modules](https://arxiv.org/abs/2309.08522)

La structure $N=2^s$ intervient dans les classes réduites, les facteurs de crible uniformes et les congruences de secteur. Ces applications valent pour chaque $s$ assez grand. Aucun gain supplémentaire tiré de la lacunarité de $2^{r-1}+2$ n'est utilisé. Les régions $d=1$ et $Y<d\le D_*$ constituent les deux contributions de la somme signée encore à borner.
