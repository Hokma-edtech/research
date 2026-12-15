# Du quotient de Rédei à un couple premier

**Résultat.** Les deux familles du dossier ont une intersection explicite. Un poids de diviseurs combiné au signe du 2-rang annule tous les compléments composés, y compris ceux de 4-rang nul. Une [estimation séparée](PARITE.md) traite le poids sans le signe de rang. La minoration de la somme signée reste ouverte.

[Note 02 fournie, PDF](dossier/Goldbach_CM_Redei_Note.pdf) · [Source LaTeX](dossier/Goldbach_CM_Redei_Note.tex) · [Vérifications numériques](RESULTATS.md)

## 1. Une intersection, deux descriptions

On conserve $r\ge2$, $m=2^r$, $k=m/2$, $N=N_r=2^{k+2}$. On identifie chaque décomposition ordonnée à son terme gauche $a$, de classe 3 modulo 8. Son complément $b=N-a$ est de classe 5.

* $\mathcal T_r$ est le support du produit filtré du manuscrit, compté avant réduction de son cardinal modulo deux. On exige que $\tau(a)/2$ et $\tau(b)/2$ soient impairs et que ni $9$ ni $49$ ne divisent l'un des termes.
* $\mathcal R_r$ est l'ensemble des $a=p$ premiers avec $b>1$ sans carré. Son sous-ensemble central, $N/3<p<2N/3$, est noté $\mathcal H_r$.
* $\mathcal P_r$ désigne les couples premiers du secteur.

Alors
$$
\mathcal T_r\cap\mathcal R_r=\mathcal P_r
=\{p\in\mathcal R_r:d_2(B_p)=0\}.
$$

En effet, pour $b=q_1\cdots q_j$ sans carré, $\tau(b)/2=2^{j-1}$. L'imparité impose $j=1$. Réciproquement les deux premiers passent les deux exclusions de carrés. La seconde égalité vient de $d_2(B_p)=j-1$. On a aussi $\mathcal P_r=\{a\in\mathcal T_r:ab\text{ sans carré}\}$, en appliquant l'argument aux deux termes. On retrouve exactement le conducteur $1$ du premier dossier.

**Piège de parité.** Au centre de $N=2^{18}$, il y a 206 couples. Une preuve qui exigerait un nombre impair de couples centraux à chaque niveau échouerait déjà ici. Sur tout le secteur, l'imparité certifiée de $|\mathcal T_r|$ ne contrôle pas séparément $|\mathcal T_r\setminus\mathcal R_r|$.

## 2. Ce que donne le 4-rang

Pour $D=-pb$, $C=\mathrm{Cl}(\mathbf Q(\sqrt D))_{(2)}$, $g$ la classe d'un premier au-dessus de 2 et $B=C/\langle g\rangle$, les hypothèses de genre identifient $C/2C$ à l'hyperplan de somme nulle et l'image de $C[2]$ à celle de la matrice de Rédei $R$.

La colonne d'indice zéro s'annule de deux manières. Par la note, la classe ramifiée vaut $kg$, un double puisque $k$ est pair. Son image dans le quotient de genre est donc nulle. On peut aussi utiliser $p\equiv N\pmod{q_i}$, le carré explicite $N=(2^{2^{r-2}+1})^2$ et la réciprocité quadratique. La somme nulle de la colonne fournit la diagonale.

La flèche $x\mapsto 2\pi(x)\bmod 4B$ est surjective sur $2B/4B$, de noyau $C[2]+2C+\mathbf Zg$. Pour le voir, si $2x=4a+ng$, la primitivité de $g$ impose $n=2h$, donc $x-2a-hg\in C[2]$. La réciproque est immédiate. Après suppression de la coordonnée zéro de l'hyperplan, le noyau en coordonnées de genre est engendré par les colonnes du bloc $M$ et par $e'$. Ainsi
$$
d_2(B)=j-1,\qquad d_4(B)=j-\operatorname{rg}_{\mathbf F_2}[M\mid e'].
$$
Aucun facteur direct cyclique n'est présumé. Les exemples $1024=347+677$ et $1024=443+7\cdot83$ ont tous deux $d_4(B)=0$, mais les 2-rangs sont respectivement 0 et 1.

## 3. Un poids qui isole exactement le rang zéro

Écrivons $[x]_+=\max(x,0)$ et $\mu$ pour la fonction de Möbius. Pour $b>1$ sans carré, posons
$$
W(b)=\sum_{d\mid b}\mu(d)[\log(\sqrt b/d)]_+,\qquad
\sigma(b)=(-1)^{d_2(B_p)}=-\mu(b).
$$
On a l'identité exacte
$$
\boxed{\ (1+\sigma(b))\,W(b)=\log b\,\mathbf 1_{b\ \mathrm{premier}}.\ }
$$

**Preuve.** Échanger $d$ et $b/d$ dans $\mu(b)W(b)$ est permis car $\mu(b/d)=\mu(b)\mu(d)$. Soustraire et utiliser $[x]_+-[-x]_+=x$ donne
$$
(1-\mu(b))W(b)=\sum_{d\mid b}\mu(d)(\tfrac12\log b-\log d).
$$
Le terme constant disparaît. Dans le second, le coefficient de $\log q_i$ est $\sum_{d\mid b/q_i}\mu(d)$, donc 1 si $j=1$ et 0 sinon. Pour $j$ impair supérieur à un, $W$ s'annule déjà. Pour $j$ pair, c'est le facteur $1+\sigma$ qui s'annule. Il n'y a aucune hypothèse de positivité sur $W$.

La somme sur les candidats, pondérée par $\log p$, est exactement $\sum_{p\in\mathcal P_r}\log p\log(N-p)$, restreinte au même intervalle. Une valeur strictement positive suffit, même lorsque le nombre de couples est pair. [Calcul indépendant sur des fractions exactes](certificats/selection.py) en remplaçant $W$ par $\exp(2W)=\prod_{d\mid b,\,d^2<b}(b/d^2)^{\mu(d)}$.

## 4. Frontière de la vérification formelle

| Fichier | Énoncés vérifiés par Lean 4.36 |
| --- | --- |
| [RedeiArithmetic](lean/RedeiArithmetic.lean) | Normes, carré explicite, congruences, impossibilité des deux traces, ordre exact sous les deux implications idéales, résidu carré non nul. |
| [ResidualGroup](lean/ResidualGroup.lean) | Relèvement de la 2-torsion, identification des fibres, variations des rangs, trivialité sous borne d'exposant. |
| [RedeiBlock](lean/RedeiBlock.lean) | Projection de l'hyperplan, cardinal des espaces, réduction du bloc et de l'image augmentée, rangs des matrices d'exemple. |
| [RedeiGenus](lean/RedeiGenus.lean) | Vecteurs fixés par le caractère de Frobenius, relation du produit total et représentant unique après omission d'un radical au choix. |
| [ResidualInterface](lean/ResidualInterface.lean) | Deux voies pour annuler la colonne, formules de rang, équivalence entre quotient trivial et $j=1$. |
| [RankSelector](lean/RankSelector.lean) | L'identité des différences finies pour tout groupe additif, puis l'existence de deux premiers dans le secteur si les deux sommes combinées sont non nulles. |

Dans le dernier fichier, prendre une entrée par facteur, de poids $\log p\log q_i$. La différence finie calcule $2\log p\,W(b)$. L'hypothèse sur la fonction de coupure est $c(x)-c(-x)=x$. L'implication finale accepte toute liste de candidats satisfaisant les conditions de primalité, produit, distinction et congruences.

Les identifications de genre, la factorisation idéale, le passage aux corps de classes et les estimations analytiques ne sont pas reconstruits dans Lean. Les données requises sont exposées dans les signatures. Le badge de compilation ne valide pas la non-annulation de la somme combinée pour tout $r$. Pour les conventions de genre, voir [Stevenhagen, §2](https://arxiv.org/abs/1806.06250) et [Wang, §2.2](https://arxiv.org/abs/1508.06552).
