# Résultats des certificats Goldbach–CM–Hecke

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
