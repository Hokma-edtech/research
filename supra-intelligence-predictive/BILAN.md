# Quand une IA peut-elle découvrir sa règle et savoir si elle peut répondre ?

**Idriss Olivier Bado · HOKMA Research · 30 décembre 2026**  
[Projet](README.md) · [Programmes](programs/README.md) · [Graphes de preuves](dag/README.md) · [Modèle de langage](pilot/README.md)

La difficulté visée est celle d’un agent qui doit décider quelles informations vérifier lorsque les réponses de référence sont rares, que les sources peuvent se tromper ensemble et que les règles changent. Le projet propose de mesurer trois capacités séparément. Peut-il apprendre une règle inconnue ? Quelle preuve faut-il acheter ensuite ? Dans quelles conditions peut-il répondre en contrôlant son risque ?

## 1. Une règle extraite des observations

Dans une expérience, le modèle reçoit les signes de six variables et ne connaît ni la formule ni la date des changements. Une règle retrouvée à partir de 512 observations bruitées tient en trois décisions. Si le cinquième signe est négatif, comparer le premier au quatrième. Sinon, comparer le troisième au sixième. Si les deux signes coïncident, appliquer la correction 12. Sinon, appliquer la correction 13. Les nombres désignent des masques qui corrigent les quatre bits non vérifiés d’une adresse.

Nous avons comparé cette règle à la vérité sur **les 64 entrées**, y compris les entrées absentes de l’échantillon d’apprentissage. L'exemple donne 64 bonnes réponses. Sur 32 répétitions par famille, 128 observations avec 5 % de bruit suffisent dans chaque essai des trois familles structurées. À ce même effectif, aucune des 32 tables aléatoires n’est intégralement retrouvée. Il s’agit d’un résultat expérimental de récupération de la fonction. Deux mécanismes différents peuvent donner cette même fonction.

### Quand les règles changent

Le modèle entretient une distribution sur les arbres de décision et sur les dates possibles de redémarrage. Il traite toutes les fonctions de six questions binaires par une récurrence qui partage les calculs communs. L’espace contient $16^{64}$ fonctions, pour 729 états partiels par date de départ. Le coût croît exponentiellement avec le nombre de questions.

Dans l’[expérience principale](programs/summary.json), la règle change trois fois. Seules 25 % des réponses en moyenne sont vérifiées après leur émission. Les erreurs sur les réponses finales, calculées sur 24 séries de 2 048 décisions, sont de **14,03 %** pour la moyenne des programmes, **25,88 %** pour la table complète, **22,19 %** pour le SVM sur les 128 dernières observations vérifiées et **22,96 %** pour le modèle quadratique antérieur. L’avantage sur la table est de 11,85 points, avec un intervalle apparié approximatif à 95 % de 11,39 à 12,31 points. La comparaison porte sur un scénario conçu pour contenir des sous-règles réutilisables. Le temps processeur moyen de la méthode est d’environ 0,615 seconde par série, contre 0,011 pour la table.

Un [contrôle supplémentaire](programs/followup.json) utilise 24 autres séries et permet à la table d’apprendre aussi une règle constante. Les erreurs respectives sont de 13,62 % et 24,38 % sur les changements structurés. L’avantage s’inverse sur des tables aléatoires, avec 17,46 % et 16,72 % d’erreurs.

### Le résultat mathématique

Pour une famille finie fixée de programmes contenant deux corrections constantes, notons $T$ le nombre de décisions acceptées, $p$ la probabilité d’un audit indépendant après chaque décision et $S$ le nombre maximal de changements. La correction systématique est correcte avec une probabilité conditionnelle d’au moins 0,9 et seul l’audit révèle l’erreur. La perte est la moyenne des indicatrices d’adresse erronée et de réponse erronée.

La [note de démonstration](programs/THEORY.md) établit, à constantes multiplicatives près, l’ordre minimax de l’espérance de la partie positive du regret cumulé face à un oracle qui connaît les règles et leurs dates de changement.

$$
\boxed{
\min\left\{T,\ \frac{1+S\log(1+pT/S)}p\right\}
}
$$

Le terme logarithmique vaut zéro lorsque $S=0$. La borne supérieure compare le modèle à des programmes dont on paie le coût de description et les changements sur l’horloge des audits. La borne inférieure construit des changements difficiles à distinguer du bruit. L’extension aux arbres à seuils rationnels donne une approximation théorique de règles mesurables. Seule la version finie à six questions est implémentée.

Sur les [chiffres manuscrits](programs/digit_probe.json), six questions apprises par des SVM puis décodées par les arbres donnent 96,22 % de réussite sur 1 797 images. Le SVM directement entraîné sur les pixels atteint 99,11 %. Aucun avantage général sur les images n’est établi.

## 2. Le prix de la preuve et la limite de l’abstention

Sur des graphes finis avec sources bruitées et dépendantes, les [trois théorèmes](dag/THEORY.md) donnent un encadrement de la meilleure couverture sous contrainte de risque, une borne de transfert face à un modèle erroné et un critère d’équivalence des graphes au budget accessible. Un planificateur exact avec probabilités apprises répond dans 52,73 % des cas à confiance minimale de 90 %. Le classement appris des actions atteint 48,21 %. L’expérience principale ne valide donc pas sa supériorité.

Pour contrôler **la proportion d’erreurs parmi toutes les réponses fournies**, le problème d’optimisation change. La [validation séparée](dag/VALIDATION.md) compare douze politiques sur 65 536 nouveaux épisodes par environnement, avec un plafond de coût de quatre unités. Les intervalles binomiaux unilatéraux contrôlent simultanément les 36 comparaisons à 95 %. Les couvertures et risques ci-dessous sont les valeurs exactes du simulateur pour les choix ainsi validés.

![Effet du changement de loi sur le risque et la couverture](risque.svg)

| Conditions | Couverture | Risque parmi les réponses | Borne supérieure simultanée |
|---|---:|---:|---:|
| Ordinaires | 73,32 % | 9,40 % | 9,976 % |
| Probabilités et bruit modifiés | 43,25 % | 8,17 % | 8,608 % |
| Inversion invisible à 30 % | 0 % | Indéfini | Aucune politique validée |

Chaque environnement exige ses propres données étiquetées représentatives. La garantie concerne les 128 circuits fixés. Une règle qui respecte le seuil dans le premier environnement peut le dépasser après un changement de loi.

**Une impossibilité exacte.** Si une cause invisible et indépendante inverse une réponse binaire avec probabilité $u\le1/2$, le risque conditionnel $r$ d’une politique qui répond devient $r'=u+(1-2u)r$. Pour $u=0,30$, il est au moins égal à 30 %, même si toutes les sources visibles concordent. À budget et observations inchangés, aucune politique qui répond avec probabilité positive ne peut respecter 10 %. Il faut alors une information qui renseigne sur la cause manquante ou une hypothèse supplémentaire.

## 3. Ce que les essais sur les sources ont montré

Sur [768 questions de fuseaux horaires](language/README.md), le petit réseau local entraîné à imiter le planificateur donne 49,87 % de réponses correctes accompagnées des relevés nécessaires. Le planificateur exact associé au même lecteur en donne 49,74 %. L’intervalle de l’écart contient zéro. Dans une expérience d’attribution erronée, un calcul exact et le lecteur peuvent se tromper ensemble lorsque le relevé concerne une autre région.

Dans un [pilote séparé](pilot/README.md), deux instances du modèle de langage de la session ont retrouvé l’allocation optimale sur 48 problèmes de consultation de sources. Le lecteur a correctement comparé les 48 jeux complets de relevés. Les disponibilités simulées limitent pourtant la probabilité moyenne d’obtenir toutes les preuves à 20,56 %. Le planificateur externe n’améliore pas les résultats sur cet échantillon. Les tâches, les données et les décisions sont archivées. L’essai ne mesure ni la navigation libre ni les performances d’un produit commercial.

## 4. Portée des résultats

Les résultats les plus solides dans ce cadre sont la borne à changements inconnus et la caractérisation de ce que le budget permet d’identifier. La moyenne sur les arbres et les modèles de changement de régime ont des antécédents documentés. La priorité scientifique de leur combinaison exacte et des bornes reste à examiner.

Restent ouverts le passage à des centaines de questions sans explosion du calcul, la découverte des opérations élémentaires elles-mêmes, le transfert à des sources réelles qui changent sans labels de référence et la comparaison reproductible sur plusieurs grands modèles et domaines. Ce projet ne démontre aucune « supra-intelligence ». Il donne des critères mathématiques qui permettent de tester certaines des capacités recherchées.
