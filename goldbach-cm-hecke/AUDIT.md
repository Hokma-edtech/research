# Audit du dossier Goldbach–CM–Hecke

**Préfiltrage et somme signée.** La [preuve de la troncature renforcée](ROUGH.md) conserve le terme principal après exclusion de facteurs premiers impairs jusqu'à un seuil supérieur à toute puissance fixe de $\log N$. Sur les candidats filtrés, [le crible supérieur](BILINEAR.md) borne en valeur absolue les petits diviseurs non triviaux et une bande près de la racine. La borne uniforme reste à établir pour le terme $d=1$ et les diviseurs intermédiaires. Lean vérifie les identités algébriques, les changements de facteurs et le calcul d'erreur sous les hypothèses analytiques explicites.

**Suite de l'audit.** La [note sur Rédei](REDEI.md) relie la condition de conducteur à celle de rang nul. Le [calcul des deux sommes](PARITE.md) isole l'estimation encore ouverte. Les [certificats centraux supplémentaires](certificats/centraux.json) portent la couverture continue des niveaux à $2\le r\le11$.

Le dossier obtient une non-annulation pour un détecteur de décompositions pondérées dans la famille $N_r=2^{2^{r-1}+2}$. La propriété à démontrer pour conclure dans cette famille est
$$
\forall r\ge 2,\quad \exists p,q\text{ premiers},\qquad
p\equiv3\pmod 8,\quad q\equiv5\pmod 8,\quad N_r=p+q .
$$
Les résultats ci-dessous valident une partie de l'argument, bornent la portée de ses filtres et certifient des cas supplémentaires. [Sorties des certificats](RESULTATS.md)

## Certificats de Sturm et portée du transfert

Écrivons $V_d F(q)=F(q^d)$ et $\delta=\Delta\bmod 2$. Pour le filtre $\{3,7\}$, les formules de Hecke du manuscrit donnent
$$
F_{3,\{3,7\}}=(1+V_{49})(\delta^3+V_9\delta^3+V_{27}\delta),\qquad
F_{5,\{3,7\}}=(1+V_{49})(\delta^5+V_9\delta^5).
$$
Les dilatations ci-dessus, avec homogénéisation des poids par $E_4\equiv1\pmod2$, placent leur produit $G$ en poids $96$ au niveau $3^3 7^2=1323$. À ce niveau impair, $T_2$ se réduit à $U_2$ modulo deux. L'indice $[\mathrm{SL}_2(\mathbf{Z}):\Gamma_0(1323)]$ vaut $2016$, d'où la borne $96\cdot2016/12=16\,128$. [Nicolas–Serre, nilpotence](https://arxiv.org/abs/1204.1036) · [Nicolas–Serre, algèbre de Hecke](https://arxiv.org/abs/1204.1039) · [Sturm, article original](https://link.springer.com/chapter/10.1007/BFb0072985)

Les deux programmes C++ du dossier ont été recompilés et exécutés sous Ubuntu. Leurs sorties concordent ligne pour ligne avec les fichiers fournis.

| Filtre | Identité examinée | Quadruplets examinés par le programme | Coefficients différents |
| --- | --- | ---: | ---: |
| $\{3,7\}$ | $U_2^{36}G=U_2^8G$ | 112 015 106 | 0 sur 16 128 |
| $\{3,5\}$ | $U_2^{38}G=U_2^8G$ | 802 689 273 | 4 639 sur 43 200 |

L'identité du premier filtre donne une période de 28 à partir de l'exposant $s=8$. Pour $r\ge4$, $s=2^{r-1}+2$ est congru à $6$, $10$ ou $18$ modulo 28. Les représentants $34$, $10$ et $18$ ont coefficient 1. Le cas $r=3$ utilise le coefficient à $2^6$. Le second calcul réfute l'identité de période 30 proposée pour la série entière avec le filtre $\{3,5\}$.

Les contrôles reproduisent également les six lignes du tableau du manuscrit calculées par crible en Python. La définition de $G$ compte la parité des représentations de deux formes quadratiques. Le nombre brut de feuilles de l'arbre ne donne donc pas un minorant du nombre de couples premiers.

## Seconde preuve par récurrence de l'automate

À chaque place $\ell=3,7$, on considère les quadruplets primitifs modulo $\ell^2$ à multiplication par une unité scalaire près. Leur produit cartésien comporte $1080\cdot137200=148\,176\,000$ états. La fonction $\varphi$ vaut 1 si chacune des deux normes partielles est non nulle modulo 9 et modulo 49. Les branches linéaires du manuscrit ont un déterminant de valeur absolue 4 et préservent la primitivité locale. Elles commutent avec la multiplication par une unité scalaire.

Notons $T$ la somme, dans $\mathbf F_2$, des deux précompositions par les branches linéaires. La fonction initiale $\varphi$ est invariante sous les changements de signe des coordonnées. Changer le signe de $x$ ou de $w$ permute les branches à des signes près, tandis que changer celui de $y$ ou de $z$ change seulement des signes dans les sorties. Ainsi $T$ préserve cette invariance et permet de calculer la parité de l'arbre dont les branches prennent des valeurs absolues.

Le [second certificat C++](certificats/transfert.cpp) vérifie sur tous les états l'identité $P(T)\varphi=0$ pour un polynôme monique de degré 104 dont les exposants figurent dans le code. Chaque état est calculé avec un représentant local canonique, sans quotient supplémentaire par les signes. Posons $c_j=(T^j\varphi)(1,1,1,1)$. En appliquant $T^j$ à l'identité et en évaluant à la racine, on obtient une récurrence d'ordre 104 pour $c_j$ et, par linéarité, pour $c_{j+28}+c_j$.

Le calcul trouve zéro composante non nulle de $P(T)\varphi$, puis vérifie $c_{j+28}=c_j$ pour $5\le j<109$. La récurrence propage ces égalités à tout $j\ge5$. Comme $c_{s-3}$ est la parité du filtre en $2^s$, cette seconde preuve retrouve la période à partir de $s=8$ et confirme les quatre coefficients à $s=6,10,18,34$. Elle utilise le doublement quadratique et un calcul fini exact, indépendamment du niveau modulaire et de la borne de Sturm.

## Conducteur égal à 1 et précision du seuil

Pour une décomposition $a+b=N_r$ avec $a=p u^2$, $b=q v^2$, posons $D=-pq$ et $f=uv$. L'ordre du premier au-dessus de 2 dans le corps de classes de Hilbert fournit les décompositions pondérées. La formule de relèvement du manuscrit lit ensuite le conducteur à partir de l'ordre dans les groupes de classes d'anneau. Arithmétiquement, $ab=|D| f^2$, et un témoin premier correspond exactement à $f=1$. [Cox, nombres de classes et multiplication complexe](https://onlinelibrary.wiley.com/doi/book/10.1002/9781118400722)

Après le filtre $\{3,7\}$, $f$ est impair et premier à 21. Si $f>1$, alors $f\ge5$. Puisque $4ab\le (a+b)^2$, tout témoin avec $100|D|>N_r^2$ a donc $f=1$.

Le dossier donne déjà le témoin composé $1024=179+5\cdot13^2$. On peut en outre atteindre presque le seuil avec le plus petit conducteur résiduel admissible. Pour $r=5$,
$$
2^{18}=5099\cdot5^2+134669,\qquad
f=5,\qquad |D|=686\,677\,231.
$$
Les deux nombres 5099 et 134669 sont premiers par division d'essai. Les termes 127475 et 134669 survivent au filtre. On a exactement $N_r^2-100|D|=(134669-127475)^2=51\,753\,636$, et $100|D|/N_r^2>999/1000$. Abaisser le seuil à $0{,}999\,N_r^2/100$ ferait ainsi accepter un témoin composé dans la famille du manuscrit.

L'étape suffisante restant à établir est l'existence, **pour chaque $r$**, d'un témoin de conducteur 1. Une cible précise est un théorème de non-annulation après restriction à $100|D|>N_r^2$. Une autre est une minoration du nombre de témoins, uniforme en la borne fixe du filtre au sens du §6 du manuscrit. Pour cette seconde voie, il faudra aussi traiter les indices antérieurs au seuil de validité du minorant. Même si cette famille est couverte, une extension à tous les entiers pairs constitue une étape distincte.

## Preuves Lean et certificats de primalité

[QuadraticTree.lean](lean/QuadraticTree.lean) vérifie l'injectivité des deux branches et la reconstruction du parent quand $8\mid M$. [Periodicity.lean](lean/Periodicity.lean) vérifie les deux passages des données finies à la non-annulation sur la famille, dont la propagation de la période par la récurrence d'ordre 104. Les identités et valeurs finies vérifiées en C++ apparaissent comme hypothèses explicites dans les énoncés Lean. [Conductor.lean](lean/Conductor.lean) vérifie le critère de discriminant, l'équivalence entre conjugaison fixe modulo $c$ et coordonnée non scalaire divisible par $c$ dans la base intégrale, ainsi que l'arithmétique des deux témoins composés. Le passage par les groupes de classes et le théorème de Sturm relève de la preuve mathématique du manuscrit.

Le [vérificateur de primalité](certificats/verifier.py) contrôle une décomposition dans le secteur demandé pour chaque $2\le r\le8$. Au-delà de la division d'essai, il vérifie récursivement les conditions de Pocklington sur les facteurs connus de $n-1$, jusqu'à ce que leur produit $F$ vérifie $F^2>n$. Un diviseur premier de $n$ a alors nécessairement la forme $1\pmod F$, ce qui exclut un diviseur premier inférieur ou égal à $\sqrt n$. Pour $r=8$, le certificat vérifie
$$
2^{130}=247547+1361129467683753853853498429727072598277 .
$$
