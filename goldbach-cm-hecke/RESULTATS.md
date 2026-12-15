# Résultats des certificats Goldbach–CM–Hecke

## Calcul des poids préfiltrés

Le [programme de calcul](certificats/bilineaire.py) effectue la factorisation, les tests de primalité, le crible en facteurs et les comptes en arithmétique entière. Il évalue le seuil de troncature en décimal à deux précisions et les poids logarithmiques en flottants. Les contrôles numériques comparent le sélecteur exact, l'identité bilinéaire après déduction de la contribution des puissances premières, et la borne absolue de troncature. Les valeurs par intervalle dyadique figurent dans la sortie.

Pour $N=2^{18}$, avec $\varepsilon=0{,}01$ et $\lfloor D\rfloor=183$, les 206 couples centraux survivent à tous les seuils ci-dessous.

| Seuil $z$ | Candidats | $U_z/N$ | $V_z/N$ | $\mathcal B_z/N$ | Terme $d=1$ divisé par $N$ | Erreur absolue de troncature / $N$ |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 1 396 | 0,112977589 | −0,004205613 | 0,008480035 | 0,029613519 | 0,005165617 |
| 3 | 838 | 0,110432308 | −0,001547938 | 0,003164686 | 0,014839086 | 0,002638010 |
| 7 | 564 | 0,104526862 | 0,004252840 | −0,008436870 | 0,000073415 | 0,001527209 |
| 13 | 470 | 0,099561166 | 0,009546305 | −0,019023802 | −0,002017039 | 0,000961417 |
| 31 | 377 | 0,090241676 | 0,018495677 | −0,036922544 | −0,022618898 | 0,000776358 |

La constante $\mathfrak S/12$ vaut environ 0,110027 avec le produit arrêté à 100 000. La variation de $V_z/N$, et en particulier le changement de signe du terme $d=1$, concernent cet exemple fini. Les [estimations analytiques](ROUGH.md) portent sur $N\to\infty$.

## Rédei et Hecke

**4 359 discriminants admissibles, zéro écart** entre les 2-rangs et 4-rangs de $C$ et de $B$ prédits par la note et les calculs par classes ambiguës et coniques. Au total, 12 928 témoins entiers et 44 108 obstructions locales ont été contrôlés. Pour les trois premiers niveaux, les rangs ont aussi été recalculés par énumération de 7 136 formes réduites et duplication des classes.

| Niveau | $N$ | Filtre Hecke $\{3,7\}$ | Rédei, secteur entier | Intersection = couples premiers | Dont au centre |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 16 | 2 | 2 | 2 | 0 |
| 3 | 64 | 3 | 4 | 3 | 0 |
| 4 | 1 024 | 15 | 36 | 11 | 3 |
| 5 | 262 144 | 919 | 4 317 | 645 | 206 |

Les identités portent sur les **ensembles** de couples, contrôlés terme à terme par le [sélecteur rationnel](certificats/selection.py). Il vérifie aussi le poids de rang en fractions exactes. Le [calcul des rangs](certificats/redei.py) compare la matrice aux classes ramifiées et vérifie pour chaque discriminant l'ordre exact de la classe au-dessus de 2 et sa puissance à mi-ordre.

Pour $N=2^{18}$, en limitant cette fois $p$ par $N/3<p<2N/3$, on reproduit le tableau de la note.

| $d_2(B)$ | $d_4(B)=0$ | $d_4(B)=1$ | $d_4(B)=2$ | Total |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 206 | 0 | 0 | 206 |
| 1 | 290 | 281 | 0 | 571 |
| 2 | 186 | 253 | 13 | 452 |
| 3 | 64 | 83 | 8 | 155 |
| 4 | 3 | 9 | 0 | 12 |
| Total | 749 | 626 | 21 | 1 396 |

Parmi les 749 quotients de 4-rang nul, 543 sont non triviaux. Pour $N=1024$, le calcul direct donne $h(-347\cdot677)=336$ et $h(-443\cdot581)=160$.

## Certificats centraux supplémentaires

**Huit couples centraux pour $4\le r\le11$**, avec $N/3<p<2N/3$, $p\equiv3$ et $q\equiv5\pmod8$. Les nouveaux niveaux 9, 10 et 11 correspondent à $2^{258}$, $2^{514}$ et $2^{1026}$. Avec les cas 2 et 3 du certificat initial, tous les niveaux de 2 à 11 sont donc couverts.

Les [valeurs complètes et arbres de primalité](certificats/centraux.json) sont contrôlés par le [vérificateur de Pocklington](certificats/verifier.py). La [recherche reproductible](certificats/recherche_centrale.py) impose, à partir du niveau 7, des puissances de 5 dans $p-1$ et de 13 dans $q-1$ par le théorème chinois. Les tests de Fermat accélèrent la recherche. Chaque preuve est ensuite vérifiée sans recourir à ces tests de présélection.

Ces vérifications sont finies. [La minoration uniforme (4)](PARITE.md) reste ouverte.

## Certificat de transfert pour le filtre {3,7}

**Réussi, code de sortie 0.** La récurrence de degré 104 est vérifiée sur **148 176 000 états projectifs**. Les 104 comparaisons initiales de période concordent. [Code du certificat](certificats/transfert.cpp)

Sortie complète du programme recompilé depuis le commit `be9dc0b`.

```text
s=6 parity=1
s=10 parity=1
s=18 parity=1
s=34 parity=1
projective states mod 9: 1080
projective states mod 49: 137200
product states checked: 148176000
recurrence degree: 104
nonzero relation components: 0
period seed mismatches: 0
```

## Certificats de Sturm

| Filtre | Résultat du calcul | Sortie complète |
| --- | --- | --- |
| {3,7} | Identité vérifiée. 0 coefficient non nul sur 16 128, code 0. | [Journal {3,7}](dossier/goldbach_sturm_certificate_verified.txt) |
| {3,5} | Identité proposée réfutée. 4 639 coefficients non nuls sur 43 200, code 1 attendu. | [Journal {3,5}](dossier/goldbach_filter_3_5_certificate.txt) |

## Certificats de primalité

**Sept décompositions vérifiées, code de sortie 0.** Chaque ligne donne un couple premier dans les classes 3 et 5 modulo 8. [Vérificateur Python](certificats/verifier.py) · [Données des certificats](certificats/couples-premiers.json)

```text
r=2, 2^4 = 3 + 13
r=3, 2^6 = 3 + 61
r=4, 2^10 = 3 + 1021
r=5, 2^18 = 11 + 262133
r=6, 2^34 = 131 + 17179869053
r=7, 2^66 = 563 + 73786976294838205901
r=8, 2^130 = 247547 + 1361129467683753853853498429727072598277
```

[Commandes de reproduction](README.md#reproduire-les-vérifications) · [Portée mathématique et conducteur restant](AUDIT.md)
