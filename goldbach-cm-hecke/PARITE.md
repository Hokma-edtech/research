# Parité du 2-rang et diviseurs proches de la racine

La [suite de cet audit](ROUGH.md) traite la troncature renforcée et le préfiltrage. La [réduction bilinéaire](BILINEAR.md) démontre en plus que deux plages de diviseurs contribuent pour $o(N)$.

**Note de travail à relire.** On développe ici une réduction analytique du [sélecteur de rang](REDEI.md). L'argument est donné sur papier et n'est pas certifié par Lean. Il reste une estimation signée, explicitée en (4). Aucune hypothèse d'Elliott–Halberstam n'est utilisée pour calculer le terme sans signe de rang.

## 1. Énoncé et portée

Soit $N=N_r$ tendant vers l'infini. Écrivons $L=\log N$, $l=\log L$ et $I=(N/3,2N/3)$. Toutes les sommes sur $p$ ci-dessous portent sur $\mathcal H_r$, soit $p\in I$ premier, $p\equiv3\bmod8$, $b=N-p$ sans carré. Pour $A$ fixe assez grand, choisissons
$$
D_0=\sqrt N/L^A,\qquad
W_0(b)=\sum_{\substack{d\mid b\\d\le D_0}}\mu(d)\log(\sqrt b/d).
$$

Le centrage reste en $\sqrt b$ même après troncature. Posons
$$
U=\sum_p(\log p)W_0(b),\qquad
V=\sum_p(\log p)(-1)^{d_2(B_p)} W_0(b),\qquad
\mathfrak S=2\prod_{\ell>2}\left(1-\frac1{(\ell-1)^2}\right),
$$
où $\ell$ parcourt les premiers. Les deux estimations à justifier sont
$$
U=\frac{\mathfrak S}{12}N+o(N), \tag{1}
$$
$$
\sum_p \log p\,|W(b)-W_0(b)|=o(N). \tag{2}
$$
Le second point est utile parce que la borne vaut aussi après multiplication par un signe quelconque, même dépendant de $p$. La formule exacte du sélecteur donne alors
$$
\sum_{\substack{p\in\mathcal H_r\\N-p\ \mathrm{premier}}}
\log p\log(N-p)=\frac{\mathfrak S}{12}N+V+o(N). \tag{3}
$$

**L'estimation qui manque.** Pour un $\eta>0$ indépendant de $r$, il suffirait de démontrer, pour tout $r$ assez grand,
$$
V\ \ge\ -(1-\eta)\frac{\mathfrak S}{12}N. \tag{4}
$$
On obtiendrait alors au moins $\eta\mathfrak S N/(24L^2)$ couples centraux pour $N$ assez grand. C'est une cible plus forte que l'existence d'un couple. Les éventuels niveaux précédant un seuil effectif resteraient à traiter. Les deux premiers niveaux n'ont même aucun couple central.

La difficulté se voit en développant la somme signée. Avec $p$ premier dans $I$, la condition $b$ sans carré peut être omise dans cette seule expression puisque $\mu(b)$ s'annule sinon.
$$
V=-\sum_{d\le D_0}\mu(d)
\sum_{\substack{p\in I,\ p\equiv3\bmod8\\p\equiv N\bmod d}}
\mu(N-p)\log p\log(\sqrt{N-p}/d).
$$
Une hypothèse suffisante plus forte que (4) serait
$$
\sum_{\substack{d\le D_0\\d\ \mathrm{impair}}}
\max_{y\in I}\left|
\sum_{\substack{p\in I,\ p\le y\\p\equiv3\bmod8,\ p\equiv N\bmod d}}
\mu(N-p)\log p\right|=o(N/L).
$$
Cela donnerait $V=o(N)$ par sommation partielle. La distribution ordinaire des premiers en progressions ne traite pas le facteur $\mu(N-p)$. Cette distinction rejoint [Huang et Li, §§1–3](https://arxiv.org/abs/2005.03811). La réduction porte ici sur une progression et un signe de genre précis. Aucune revendication de priorité bibliographique n'est faite.

## 2. Calcul de la partie sans signe de rang

Cette étape adapte le calcul des petits diviseurs de [Huang et Li, lemmes 1 à 3](https://arxiv.org/pdf/2005.03811) à la classe $3\bmod8$. On détaille les troncatures pour garder une marge sous la racine.

Développons $\mu^2(b)=\sum_{h^2\mid b}\mu(h)$ et coupons à $H=L^{30}$. La queue en valeur absolue est au plus
$$
O\left(L^2\sum_{h>H}\sum_{m\le N/h^2}\tau(h^2m)\right)
\ll NL^3\sum_{h>H}\tau(h^2)/h^2=o(N).
$$
Ici $\tau(h^2)\ll h^{1/2}$ suffit. Pour $h\le H$, seuls $h,d$ impairs interviennent, et $p$ appartient à une classe réduite modulo $8[h^2,d]$, où les crochets désignent le PPCM. Le module est au plus $8H^2D_0$. Pour chaque $h$ fixé, un même PPCM provient d'au plus $\tau(h^2)$ valeurs de $d$ puisque $d/(h^2,d)$ est fixé. Par Bombieri–Vinogradov pour les premiers pondérés par $\log p$, avec maximum sur la borne supérieure, la somme des erreurs est $o(N)$ en choisissant d'abord une économie de $L^{100}$ puis $A$ suffisamment grand. La variation et le supremum du poids restant coûtent $O(L)$. Le facteur 8 fournit $1/\varphi(8)=1/4$.

Dans le terme principal on peut rétablir la somme infinie en $h$. En effet, pour $d,h$ sans carré,
$$
\sum_{\substack{d\le D_0\\ d\text{ sans carré}}}
\frac1{\varphi([h^2,d])}\ll
\frac{\tau(h)L}{h\varphi(h)}
$$
en séparant les facteurs de $d$ qui divisent $h$. On utilise $\sum_{j\le x}1/\varphi(j)\ll\log(2x)$ et $h/\varphi(h)\ll\log(2h)$. La queue, même multipliée par $NL$, est $o(N)$.

Les facteurs locaux sont
$$
K=\prod_{\ell>2}\left(1-\frac1{\ell(\ell-1)}\right),\qquad
\rho(\ell)=\frac{\ell-1}{\ell(\ell-1)-1}
$$
avec $\rho$ multiplicative sur les impairs sans carré. On obtient ainsi
$$
U=\frac14\int_I K\sum_{\substack{d\le D_0\\2\nmid d}}
\mu(d)\rho(d)\log(\sqrt{N-t}/d)\,dt+o(N).
$$
Pour vérifier la constante, la série de Dirichlet de $\mu(d)\rho(d)$ sur les impairs vaut $\zeta(1+s)^{-1}J(s)$, avec
$$
J(s)=(1-2^{-1-s})^{-1}
\prod_{\ell>2}\frac{1-\rho(\ell)\ell^{-s}}{1-\ell^{-1-s}}.
$$
Les coefficients de $J$ sont absolument sommables avec une petite puissance positive, car $\rho(\ell)=1/\ell+O(\ell^{-3})$. Par convolution et le théorème des nombres premiers avec reste classique appliqué à $\sum_{n\le x}\mu(n)/n$ et $\sum_{n\le x}\mu(n)\log(n)/n$, la somme intérieure, facteur $K$ inclus, vaut $KJ(0)+o(1)$ uniformément en $t$. En détail, les deux sommes de Möbius valent respectivement $O_C(\log^{-C}x)$ et $-1+O_C(\log^{-C}x)$ pour tout $C$ fixé. On coupe l'indice de convolution de $J$ à $\sqrt{D_0}$, le reste étant négligeable par convergence absolue pondérée. Enfin
$$
KJ(0)=2\prod_{\ell>2}\frac{\ell(\ell-2)}{(\ell-1)^2}=\mathfrak S .
$$
Cela prouve (1), car la longueur de $I$ est $N/3$.

## 3. L'intervalle autour de la racine

On donne les détails du passage de $D_0$ à la coupure exacte. La somme des valeurs absolues des termes individuels en $d$ perdrait ici des facteurs $\log\log N$. Il faut conserver les signes de Möbius **à l'intérieur** de la somme de diviseurs.

Pour $D_0\le X\le\sqrt N$, écrivons
$$
M_X(b)=\sum_{\substack{d\mid b\\D_0<d\le X}}\mu(d).
$$
Les bornes ci-dessous sont uniformes en $X$, les constantes pouvant dépendre de $A$. On va obtenir
$$
\sum_{p\in\mathcal H_r}|M_X(N-p)|\ll N/L^{1.02}. \tag{5}
$$
En effet, $W(b)-W_0(b)=\int_{D_0}^{\sqrt b}M_X(b)\,dX/X$ pour $N$ assez grand. Le facteur $\log p\le L$ et la longueur logarithmique au plus $Al$ donnent alors (2).

### 3.1. Support

Soit $z=N^{1/(10000l)}$ et $\nu(n)$ le nombre de premiers impairs $\le z$ divisant $n$. On utilise l'inclusion-exclusion de Bonferroni, coupée à l'entier **pair** $J$ immédiatement inférieur ou égal à $100l$. Tous les produits de premiers intervenant ont taille au plus $T=N^{0.01}$. Si les pertes locales $u_\ell$ sont dans $[0,1]$ et de somme au plus $2l$, la différence entre le produit $\prod(1-u_\ell)$ et son majorant tronqué est au plus $(2l)^{J+1}/(J+1)!\ll L^{-100}$. La même inégalité ponctuelle s'applique à des facteurs compris entre 0 et 1 en les interprétant comme des probabilités indépendantes.

**Beaucoup de petits facteurs.** Posons $h=\lceil1.4l\rceil$, $k=\lfloor0.4l\rfloor$. Si $\nu(b)\ge h$, on compte au moins $\binom hk$ produits de $k$ premiers divisant $b$. Pour chacun de ces produits $a$, la classe $p\equiv N\bmod a$ est inversible et $a\le z^k$. Brun–Titchmarsh puis la formule de Mertens donnent
$$
\#\{p:\nu(b)\ge h\}
\ll \frac{N}{L}\frac{(l+O(1))^k}{k!\binom hk}
=\frac{N}{L}L^{-(1.4\log(1.4)-0.4)+o(1)}.
$$
Le gain dans l'exposant dépasse $0.071$ à la limite.

**Peu de petits facteurs.** En cas de diviseur dans la bande, écrire $b=de$ avec $D_0<d\le\sqrt N$, $N/3<de<2N/3$. Comme $b$ est sans carré, $\nu(b)=\nu(d)+\nu(e)$. Pour $u=0.7$ et $\nu(b)<h$, le poids $u^{\nu(d)+\nu(e)-h}$ majore 1. On couvre les couples par $O_A(l)$ rectangles dyadiques de côtés $D,E$ avec $DE\asymp N$, $D,E=N^{1/2+o(1)}$. Dans chacun on majore la condition de primalité en excluant les diviseurs premiers impairs $\ell\le z$ de $N-de$.

La moyenne locale du poids, avant le facteur $u^{-h}$, est
$$
\left(1-\frac{1-u}{\ell}\right)^2-\frac{\ell-1}{\ell^2}
=1-\frac{1.6}{\ell}+\frac{1.09}{\ell^2}.
$$
Les $\ell-1$ couples interdits ont leurs deux composantes non nulles puisque $N$ est une puissance de deux. Le produit des moyennes vaut $O((\log z)^{-1.6})$. La troncature précédente s'applique à la perte locale, soit un moins le poids local incluant l'exclusion. Pour un module $a\le T$ l'erreur de comptage des résidus dans un rectangle est au plus $O(a(D+E)+a^2)$ en sommant sur les $a^2$ classes possibles. Même sommée sur tous les modules et rectangles et multipliée par $u^{-h}$, elle est $O(N^{0.53})$ pour $N$ assez grand. On obtient
$$
\ll N L^{-1.6-1.4\log(0.7)+o(1)}.
$$
Ainsi le support de $M_X$ parmi nos $p$ a taille $O(N/L^{1.06})$. Ce gain utilise la condition sans carré dans le second cas.

### 3.2. Second moment

On vise $O(Nl^C/L)$ pour une constante fixe $C$. On peut cette fois supprimer la condition sans carré et celle modulo huit, **avant** de développer le carré. Soit $\lambda_a=\mu(a)$ pour $a$ sans carré, à facteurs premiers impairs $\le z$, avec $\omega(a)\le J$, et zéro sinon. On a
$$
\sum_{p\in\mathcal H_r} M_X(b)^2
\le \sum_{1\le b<N} M_X(b)^2\sum_{a\mid N-b}\lambda_a .
$$
La majorante est partout positive ou nulle et vaut 1 sur les premiers de $I$. Écrire les deux diviseurs sous la forme $gu,gv$, avec $(u,v)=1$, puis $b=guvw$. Le poids de Möbius est $\mu^2(g)\mu(u)\mu(v)$ avec $(g,uv)=1$. Pour un $a$ donné, $guvw\equiv N\bmod a$ impose que les quatre variables soient inversibles modulo $a$.

Découpons $g,u,v$ en intervalles dyadiques de tailles $G,U_1,V_1$. Il y a $O(L^3)$ boîtes. Les conditions $D_0<gu,gv\le X$ et $guvw<N$ ne font que raccourcir l'intervalle de $u$ une fois les autres variables fixées.

**Outil de coprimalité.** Pour ôter $(u,H_1)=1$ d'une somme de Möbius, on utilise
$$
\mu(u)\mathbf1_{(u,H_1)=1}
=\sum_{\substack{c\mid u\\ c\mid H_1^\infty}}\mu(u/c),
$$
où $c\mid H_1^\infty$ signifie que tous ses facteurs premiers divisent $H_1$. Pour $1\le H_1\le N^3$,
$$
\sum_{c\mid H_1^\infty} c^{-1}\ll l,\qquad
\sum_{c\mid H_1^\infty} c^{-1/2}\le\exp(O(\sqrt L)),\qquad
\sum_{c\mid H_1^\infty}c^{-1+1/l}\ll l^{O(1)}.
$$
Ces bornes suivent des produits eulériens en séparant les premiers $\le L$ et les $O(L/l)$ facteurs plus grands. Pour la dernière borne, $\ell^{1/l}\le e$ pour $\ell\le L$.

**Cas $U_1\ge N^{0.1}$.** Fixer $g,v,w$. Pour chaque $a$ admissible, $u$ est dans une classe réduite modulo $a$. On applique la convolution avec $H_1=gv$. Pour $c\le N^{0.01}$, on somme d'abord sur $u/c$ en progression, puis en valeur absolue sur $a\le T$. Pour tout $K$ fixé, le résultat est
$$
\ll_K (U_1/c)L^{-K}.
$$
En effet $U_1/c\ge N^{0.09}$ et $T=N^{0.01}$ est très inférieur au niveau de Bombieri–Vinogradov pour $\mu$. Le théorème 1.1(b) de [Granville et Shao](https://doi.org/10.1017/fms.2018.14) s'applique à $\mu$, dont la restriction aux premiers est $-1$ sur les premiers. Le terme moyen sur les classes inversibles est négligeable par la convolution précédente avec $H_1=a$ et le théorème des nombres premiers pour $\mu$ en coupant à la racine. Les extrémités sont fixes pour $g,v,w,c$ et indépendantes de $a$. Si l'intervalle est non vide, les deux bornes sont d'ordre $U_1/c$.

Pour $c>N^{0.01}$, sommer trivialement $O(U_1/(ca)+1)$ pour $c\le2U_1$. Le produit à l'exposant $1/2$ borne ce reste par
$$
\ll U_1 L N^{-0.005+o(1)}+T\sqrt{U_1} N^{o(1)}.
$$
Le terme $+1$ du comptage des progressions est inclus. Il reste $O(N/U_1)$ choix de $g,v,w$ dans la boîte, car $w<N/(guv)$. En prenant par exemple $K=12$, la somme des boîtes de ce cas est $o(N/L)$.

**Cas $U_1<N^{0.1}$.** La variable $w$ est libre, hormis sa borne supérieure et sa progression. Pour $(a,guv)=1$, son décompte est $N/(aguv)+O(1)$. Les erreurs coûtent au total $O(N^{0.61}L^3)$ puisque $guv\le2N^{0.6}$.

Si $U_1>\exp(l^4)$, fixons $g,v,a$ dans le terme principal. La somme de $\mu(u)/u$ sur l'intervalle autorisé, avec $(u,gva)=1$, est $O_K(L^{-K})$ pour tout $K$. En effet, dans la convolution, les $c\le\sqrt{U_1}$ donnent cette borne par le reste classique $O(\exp(-c_0\sqrt{\log U_1}))$ du théorème des nombres premiers pour Möbius et sommation partielle. La queue harmonique est
$$
\ll U_1^{-1/(2l)} l^{O(1)}.
$$
On peut donc payer les sommes harmoniques restantes en $g,v,a$ et toutes les boîtes.

Enfin, si $U_1\le\exp(l^4)$, sommer d'abord sur $a$. Par Bonferroni et Mertens,
$$
0\le\sum_{(a,guv)=1}\lambda_a/a
\le\prod_{\substack{2<\ell\le z\\\ell\nmid guv}}(1-1/\ell)+O(L^{-100})
\ll l^2/L .
$$
Les plages vérifient alors $u\le2\exp(l^4)$, $v\le uL^A$ et
$D_0/(2\exp(l^4))<g\le\sqrt N$. La somme harmonique sur ces trois variables est $O_A(l^{12})$. Cela achève la majoration du second moment.

### 3.3. Conclusion et limite

Cauchy–Schwarz donne $O(Nl^{C/2}/L^{1.03})$ à partir du support et du second moment, d'où (5) puis (2). La bande proche de $\sqrt b$ peut donc être retirée même dans le terme signé à cette précision.

L'usage de Bombieri–Vinogradov au §3.2 concerne la fonction $\mu$ d'une **variable de diviseur libre** après majoration du carré. Il ne s'applique pas au produit de la condition « $p$ premier » et de $\mu(N-p)$ dans (4). Remplacer ce produit par sa moyenne conjecturée serait précisément supposer le gain recherché. Cette note ne prouve donc ni (4), ni Goldbach sur la famille infinie.
