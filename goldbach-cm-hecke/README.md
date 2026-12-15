# Goldbach, multiplication complexe et opérateurs de Hecke

Le dossier étudie les nombres $N_r=2^{2^{r-1}+2}$ dans le secteur $p\equiv3$ et $q\equiv5\pmod 8$. Le filtre $\{3,7\}$ établit la présence de configurations $p u^2+q v^2=N_r$ pour tout $r\ge3$. Une récurrence vérifiée sur l'espace de transfert donne une seconde preuve de cette non-annulation, indépendante de Sturm. L'existence d'un représentant de conducteur $f=uv=1$ pour tout $r$ reste ouverte dans cette approche.

- [Note 02 sur les matrices de Rédei](dossier/Goldbach_CM_Redei_Note.pdf) et [source LaTeX](dossier/Goldbach_CM_Redei_Note.tex)
- [Intersection des deux familles et sélection du rang zéro](REDEI.md)
- [Réduction analytique et minoration signée restant à démontrer](PARITE.md)
- [Troncature renforcée et préfiltrage](ROUGH.md) · [Somme bilinéaire et plages écartées](BILINEAR.md)
- [Note de recherche 03 en PDF](dossier/Goldbach_CM_Rough_Note.pdf) et [source LaTeX](dossier/Goldbach_CM_Rough_Note.tex)
- [Résultats et sorties des certificats](RESULTATS.md)
- [Audit mathématique et énoncé restant](AUDIT.md)
- [Manuscrit d'origine en PDF](dossier/Goldbach_CM_Hecke.pdf) et [source LaTeX](dossier/Goldbach_CM_Hecke.tex)
- [Preuves Lean](lean/), [couples initiaux pour $2\le r\le8$](certificats/couples-premiers.json) et [couples centraux pour $4\le r\le11$](certificats/centraux.json)

## Reproduire les vérifications

Depuis ce dossier, avec Python 3, un compilateur GCC et Lean 4.36.0.

```sh
python3 dossier/verify_counts.py
python3 certificats/verifier.py
python3 -B certificats/redei.py
python3 -B certificats/selection.py
python3 -B certificats/bilineaire.py
g++ -O3 -std=c++17 certificats/transfert.cpp -o /tmp/goldbach-transfert
/tmp/goldbach-transfert
g++ -O3 -std=c++17 dossier/goldbach_sturm_certificate.cpp -o /tmp/goldbach-sturm-3-7
/tmp/goldbach-sturm-3-7
g++ -O3 -std=c++17 dossier/goldbach_filter_3_5_certificate.cpp -o /tmp/goldbach-sturm-3-5
/tmp/goldbach-sturm-3-5
bash ci/verify-lean.sh
```

Le nouveau certificat de transfert utilise environ 470 Mo de mémoire. Il doit afficher zéro composante non nulle sur 148 176 000 états et zéro écart sur les 104 égalités initiales. Le calcul de Sturm pour $\{3,7\}$ utilise environ 1,3 Go et doit afficher zéro écart. Le calcul $\{3,5\}$ cherche des écarts à une autre identité et doit en afficher 4 639, avec un code de sortie 1. Les deux sorties de référence de Sturm sont conservées dans le dossier d'origine. Les énoncés Lean et leurs hypothèses sont précisés dans l'audit.

L'audit Lean vérifie les dépendances transitives des déclarations compilées. Il accepte les axiomes standards `propext`, `Classical.choice` et `Quot.sound`. Lean et les certificats sont vérifiés sur chaque mise à jour de `main`. [GitHub Actions](https://github.com/Hokma-edtech/research/actions/workflows/lean.yml)
