# Quand une IA peut-elle découvrir sa règle et savoir si elle peut répondre ?

**Idriss Olivier Bado · Hokma Group · Hokma Africa · 30 décembre 2026**  
[Projet](README.md) · [Programmes](programs/README.md) · [Graphes de preuves](dag/README.md) · [Modèle de langage](pilot/README.md)

La difficulté visée est celle d’un agent qui doit décider quelles informations vérifier lorsque les réponses de référence sont rares, que les sources peuvent se tromper ensemble et que les règles changent. Le projet propose de mesurer trois capacités séparément. Peut-il apprendre une règle inconnue ? Quelle preuve faut-il acheter ensuite ? Dans quelles conditions peut-il répondre en contrôlant son risque ?

**Architecture inconnue.** La [nouvelle étude](architecture/README.md) reconstruit des arbres de calcul dont la profondeur, les connexions et les opérations sont cachées. Elle donne le nombre exact de questions à poser quand on doit les fixer à l’avance. Le résultat s’applique sous les hypothèses de la section 8.

**Résultat sur des données réelles.** Sur un historique de 5 500 tentatives de résolution de problèmes logiciels, on peut déterminer exactement lesquelles des 44 sélections respectent le seuil de 10 % d’échecs en consultant 1 263 verdicts. La méthode utilise les échecs déjà observés pour décider quel résultat contrôler ensuite. Le [bilan des modèles](#7-comparaison-de-onze-configurations) et la [preuve du coût minimal](audits/TARGETED.md) précisent la portée de ce résultat.

**Résultat théorique.** Une [procédure adaptative](anytime/THEORY.md) atteint la constante minimax de suivi d’un état binaire malgré des vérifications rares, sans connaître à l’avance le niveau de bruit ni le nombre de changements. Le [second résultat](transport/THEORY.md) détermine la précision optimale d’un diagnostic de changement de population sous une hypothèse de mélange.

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

Dans ce premier protocole, chaque environnement fournit ses propres données étiquetées représentatives. La garantie concerne les 128 circuits fixés. Une règle qui respecte le seuil dans le premier environnement peut le dépasser après un changement de loi.

**Une impossibilité exacte.** Si une cause invisible et indépendante inverse une réponse binaire avec probabilité $u\le1/2$, le risque conditionnel $r$ d’une politique qui répond devient $r'=u+(1-2u)r$. Pour $u=0,30$, il est au moins égal à 30 %, même si toutes les sources visibles concordent. À budget et observations inchangés, aucune politique qui répond avec probabilité positive ne peut respecter 10 %. Il faut alors une information qui renseigne sur la cause manquante ou une hypothèse supplémentaire.

## 3. Ce que les essais sur les sources ont montré

Sur [768 questions de fuseaux horaires](language/README.md), le petit réseau local entraîné à imiter le planificateur donne 49,87 % de réponses correctes accompagnées des relevés nécessaires. Le planificateur exact associé au même lecteur en donne 49,74 %. L’intervalle de l’écart contient zéro. Dans une expérience d’attribution erronée, un calcul exact et le lecteur peuvent se tromper ensemble lorsque le relevé concerne une autre région.

Dans un [pilote séparé](pilot/README.md), deux instances du modèle de langage de la session ont retrouvé l’allocation optimale sur 48 problèmes de consultation de sources. Le lecteur a correctement comparé les 48 jeux complets de relevés. Les disponibilités simulées limitent pourtant la probabilité moyenne d’obtenir toutes les preuves à 20,56 %. Le planificateur externe n’améliore pas les résultats sur cet échantillon. Les tâches, les données et les décisions sont archivées. L’essai ne mesure ni la navigation libre ni les performances d’un produit commercial.

## 4. Suivre un état binaire sans connaître le rythme des changements

On prédit un bit avant de voir son éventuelle vérification. L’état caché change au plus $S$ fois. Toute erreur de la référence a une probabilité conditionnelle au plus $q$, avec $0<q<1/2$ fixé. Cette condition porte aussi sur le passé non révélé. Un audit indépendant de probabilité $p$ révèle la référence après la prédiction. On commence par publier zéro. On n’autorise la nouvelle prédiction qu’après un test séquentiel qui contrôle le risque de déclencher à tort sous l’hypothèse comparative précisée dans la preuve.

Pour $S\ge1$ et $pT/S\to\infty$, le nombre moyen minimax de désaccords avec l’état caché est équivalent à

$$
\frac{S\log(pT/S)}
{p(1-2q)\log((1-q)/q)}.
$$

Pour l’espérance de la partie positive du regret cumulé face à l’oracle qui connaît l’état caché, on retire le facteur $1-2q$ du dénominateur. La [preuve](anytime/THEORY.md) donne un seul algorithme indépendant de $q,p,S,T$. Des détecteurs qui se réveillent progressivement sont comparés par une moyenne pondérée. Le seuil de publication coûte un terme négligeable au premier ordre. Sur des séries courtes il coûte beaucoup. Avec cinq changements, un audit sur huit en moyenne et 10 % de bruit, les [simulations](anytime/README.md) donnent 183 erreurs pour le détecteur réglé avec les paramètres, 233 pour le modèle interne adaptatif et 326 après contrôle de la publication, sur 8 192 décisions.

La [revue bibliographique](PRIOR_ART.md) détaille les antécédents. Le codage des durées a un précédent direct chez Koolen et de Rooij. Une constante analogue existe en filtrage markovien à transitions rares. L’argument présent traite un plafond déterministe sur les changements, même un seul changement, et inclut le contrôle de publication. La même note établit que l’écart entre deux lois peut être multiplié par $2^{b-1}$ en passant de mesures fixes à des mesures adaptatives, avec au plus $b$ consultations binaires. Le facteur est optimal si les prix peuvent différer.

## 5. Apprendre les opérations et retrouver les variables utiles

**Opérations inconnues.** Une [expérience](operations/README.md) impose deux niveaux de calcul et autorise le choix des entrées consultées. Il faut apprendre le regroupement des quatre entrées, six opérations finies et la relation commune qui combine leurs résultats. Pour la relation cyclique, on a consulté en moyenne 2,19 % des étiquettes des cinq tâches d’entraînement. Les quatre compositions inédites sont correctes sur leurs 262 144 entrées dans chacune des 32 simulations. Sans connexion entre deux groupes, les symétries de la relation peuvent empêcher le transfert. Pour le cycle à huit sommets, trois réponses binaires supplémentaires sont nécessaires et suffisantes pour lever cette ambiguïté, une fois les groupes identifiés.

Répéter une mesure définitivement erronée ne la corrige pas. À 3 % de défauts permanents, la répétition conduit à l’abstention dans les 32 essais. En utilisant des cellules distinctes, une variante exploratoire réussit 32 nouvelles simulations au prix de 29,69 % des étiquettes. La garantie suppose notamment que les défauts de cellules distinctes sont indépendants.

**Grande dimension.** La [recherche d’interactions](wide/README.md) identifie les cinq bits utiles à partir de 768 exemples bruités à 5 % dans 24 essais sur 1 024 bits, puis dans huit essais séparés sur 4 096 bits. Elle ne commet aucune erreur sur les 49 152 entrées de test du premier groupe. Les arbres extrêmement aléatoires en commettent 50,08 %. La preuve utilise l’indépendance des entrées et des interactions assez fortes pour exposer progressivement les variables utiles.

Cette méthode ne remplace pas le calcul exact d’une moyenne de tous les programmes en grande dimension. Sur une majorité de 63 bits, le SVM l’emporte, avec 31,38 % d’erreur contre 49,66 %. Le premier filtre manque aussi tous les cas positifs d’une règle rare. Sur 24 nouvelles séries à cinq conditions de signes inconnus, une [recherche en faisceau](wide/RARE.md) atteint 78,85 % de rappel. Une combinaison exploratoire monte à 83,16 %, puis tombe à 7,48 % pour six conditions.

## 6. Changement de population sans nouvelles étiquettes

Si la loi **jointe** des observations et de la vérité est un mélange de deux lois historiques, des mesures sans étiquette permettent d’encadrer la proportion du mélange. On peut ensuite contrôler le risque pour tout l’intervalle compatible. Sous cette hypothèse, la [nouvelle expérience](transport/README.md) fournit des bornes de couverture simultanées au niveau 95 % avec un risque maximal de 10 % parmi les réponses.

| Diagnostic sur le mélange moitié-moitié | Couverture garantie | Couverture exacte | Risque exact |
|---|---:|---:|---:|
| Aucun | 47,69 % | 49,09 % | 6,60 % |
| Premier capteur | 53,85 % | 54,76 % | 7,81 % |
| Choix adaptatif de capteurs | 57,42 % | 58,12 % | 8,62 % |

Le gain de 9,73 points porte sur les bornes de couverture. Il exige 8 192 épisodes diagnostiques à 3,475 unités de coût en moyenne et une calibration historique étiquetée. Une inversion invisible de 30 % porte le dernier risque à 33,45 %. Le changement arbitraire reste donc hors garantie.

Si les deux lois des observations sont connues, le [théorème de précision](transport/THEORY.md) donne aussi le coût optimal. Pour chaque arbre abordable $d$, soit $I_d(w)$ l’information de Fisher sur la proportion $w$ contenue dans ses observations. Lorsque les lois ont un support fini commun et $I_*=\min_w\max_d I_d(w)>0$, l’erreur quadratique moyenne minimax sans biais vaut exactement $1/(NI_*)$ pour $N$ épisodes. Deux arbres au plus suffisent, même face à une stratégie qui adapte ses choix entre les épisodes. Sans restriction de biais, la même formule est un équivalent asymptotique.

## 7. Comparaison de onze configurations

Les [archives de SWE-bench Verified](multimodel/SOURCES.md) fournissent 500 problèmes communs, issus de douze dépôts, pour onze configurations d’agents. Les verdicts sont ceux des tests historiques. Il s’agit de réexaminer les 5 500 tentatives déjà produites. Aucun service de modèle n’a été interrogé. Les [limites documentées de cette évaluation](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/) excluent une interprétation comme classement des capacités actuelles ou mesure d’hallucination.

**Choisir les réponses.** À 252 tentatives retenues par configuration, soit 50,4 %, le [taux moyen d’échec](multimodel/README.md) passe de 28,61 % pour un choix uniforme à 21,86 % pour la moyenne des programmes. Garder les tentatives les moins coûteuses fait mieux, avec 18,07 %. Le coût est connu après exécution. Le classement ne permet donc pas d’économiser ces dépenses déjà engagées. Sur 110 paires ordonnées, le remplacement appris par un second agent résout 72,09 % des problèmes. Choisir un seul agent selon ses résultats sur les autres dépôts atteint 74,20 % avec moins d’appels.

**Décider quand le transfert est injustifié.** Sur les [132 comparaisons entre configurations et dépôts](drift/README.md), les histogrammes des coûts et des appels répartis par quartiles sont tous hors de l’enveloppe convexe des autres dépôts. En regroupant selon les seules médianes, 51 histogrammes peuvent être reproduits exactement par mélange. Dans 50 de ces 51 cas, aucun mélange ne reproduit aussi les verdicts. Ces calculs sur des tables empiriques finies incluent de petits dépôts. Ils ne prouvent pas une différence de lois entre populations.

**Choisir les verdicts à vérifier.** On fixe quatre sélections par configuration en classant les tentatives par la moyenne de leurs rangs de coût et d’appels. On cherche celles qui ne dépassent pas 10 % d’échecs. Les choix suivants ont des coûts différents selon que l’unité facturée est le verdict d’une tentative ou l’ouverture d’un problème.

| Méthode | Verdicts lus | Problèmes distincts | Résultat |
|---|---:|---:|---|
| Tirage uniforme de 125 problèmes | 1 375 | 125 | Aucun ensemble validé au plafond de 10 % |
| Classement moyen des onze configurations sans mise à jour | 1 888 | 499 | 44 décisions exactes |
| Classement ajusté après chaque verdict | **1 263** | **372** | 4 ensembles admissibles et 40 exclus |
| Minimum démontré avec connaissance préalable des verdicts | 1 013 | 241 | Certificat optimal pour ces données |

![Coût cumulé des contrôles selon la méthode](audits/controle.svg)

La règle adaptative cherche les échecs en priorité sur les problèmes déjà difficiles pour les autres agents. Pour une sélection de 125 tentatives, treize échecs suffisent à l’exclure et 113 succès à la valider. Dans les deux cas la décision résiste à toute modification des verdicts non consultés. Les [preuves et les résultats](audits/TARGETED.md) donnent aussi le minimum exact de problèmes à ouvrir. Ces calculs sont rétrospectifs. Le minimum est un point de comparaison, accessible avec connaissance des résultats. Aucun taux d’erreur futur ne s’en déduit.

**Si chaque vérification a son propre prix.** La [nouvelle étude de coût](certificates/README.md) distingue le prix initial d’ouverture d’un problème et le prix de consultation de chaque verdict. Le coût minimal après connaissance des étiquettes est une fonction affine par morceaux à quatorze segments pour la grille de prix étudiée. Lorsque le multiplicateur des coûts d’ouverture vaut huit, tenir compte des prix réduit le coût du contrôle de 9 535 à 8 458 unités, soit 11,30 %. Ce sont des prix simulés. Le problème d’optimisation se résout par couplage en temps polynomial si chaque problème peut fournir au plus deux verdicts utiles. La version décisionnelle est NP-complète dès que cette limite passe à trois.

## 8. Retrouver une architecture à partir des sorties finales

On considère un arbre binaire à $n$ entrées distinctes, chacune utilisée une fois. Les entrées et la sortie ont $q$ valeurs possibles et les messages internes ont au plus $q$ états. Il faut disposer d’un réglage de référence tel que faire varier une seule entrée donne les $q$ réponses possibles, pour chacune des entrées.

Le modèle utilise les réponses individuelles pour donner des noms cohérents aux états cachés. Les réponses par paires révèlent les opérations des ancêtres communs. Les tests par triplets permettent ensuite de retrouver le parenthésage lorsque l’opération est non associative. Si elle est associative, le modèle compte les formes qui restent possibles. Les [preuves](architecture/THEORY.md) donnent le nombre minimal de consultations fixé avant toute observation. En notant $t_2=0$, $t_3=6$ et $t_q=(q-1)^3$ pour $q\ge4$, on obtient

$$
 Q_{\rm fixe}=1+n(q-2)+\binom n2(q-1)^2+\binom n3t_q .
$$

Pour $q\ge3$ fixé, choisir les questions selon les réponses précédentes ramène le coût principal à $(q-1)^2 n^2/2$. À 64 entrées et quatre symboles, la méthode a demandé en moyenne 18 727,5 sorties sur quatre arbres, contre un minimum de 1 143 201 pour un plan entièrement fixé à l’avance.

Dans les 32 simulations principales à douze entrées, le modèle reconstitue les 32 arbres. Le contrôle limité aux paires en retrouve zéro et commet 53,08 % d’erreur sur les nouvelles entrées. Avec l’addition modulo quatre, le modèle prédit tout correctement, mais 13 749 310 575 formes d’arbres produisent exactement la même fonction. L’identification de la structure dépend donc de l’algèbre des opérations.

**Coût des observations imposées.** Pour la classe précédente à au moins trois symboles, des entrées tirées uniformément au hasard peuvent coûter beaucoup plus cher. Si chaque étiquette est remplacée par un autre symbole uniforme avec probabilité $\eta<(q-1)/q$, le nombre minimax d’exemples requis pour retrouver toute la fonction avec une probabilité d’échec au plus $\delta\le1/8$ est d’ordre
$$
 \frac{q^n[\log(nq)+\log(1/\delta)]}
 {(\sqrt{1-\eta}-\sqrt{\eta/(q-1)})^2}.
$$
Cette borne concerne la restitution exacte sur toutes les entrées, y compris celles qui sont très rares.

**Expérience passive sur des arbres booléens.** Sur des [arbres booléens à portes ET et OU alternées](passive/README.md), un autre algorithme retrouve les signes, les portes et la structure dans 24 mondes sur 24 à 24 entrées et huit sur huit à 48 entrées, avec 5 % de bruit. Sur huit chaînes profondes à seize entrées, la variante spécialisée ne fait que trois erreurs de prédiction sur 65 536 exemples et ne retrouve aucune des huit architectures. Une étude complémentaire à 1 048 576 observations d’entraînement par chaîne retrouve 16 structures sur 16 dans de nouveaux essais. La [borne minimax](passive/THEORY.md) explique la dépendance exponentielle en profondeur dans le cas des chaînes.

## 9. Ce qui reste à établir

Les preuves bornent le coût de la vérification et du changement de règle dans des modèles précis. Les expériences ne démontrent ni une supra-intelligence générale ni une supériorité systématique face aux meilleures méthodes simples. Aucun résultat de priorité n’est revendiqué.

- Restent à traiter les architectures à entrées réutilisées, les opérations inconnues avec des données passives dépendantes et la découverte du réglage de référence. Le coût adaptatif exact à taille finie demeure ouvert pour trois symboles ou plus.
- Le suivi exact de programmes arbitraires avec des milliers de variables reste hors de portée du calcul présenté. La règle rare à six conditions résiste aux méthodes testées.
- Une dérive qui modifie seulement les réponses cachées est impossible à détecter à partir des seules observations inchangées. Des audits représentatifs ou des hypothèses vérifiables supplémentaires sont nécessaires.
- Il reste à tester prospectivement la stratégie de contrôle sur de nouveaux problèmes, avec des modèles figés et des coûts de vérification mesurés. La comparaison entre configurations sur une archive unique ne valide pas ce transfert.

Pour reproduire les vérifications, exécuter [check.sh](check.sh) depuis le projet après installation des [dépendances](README.md). Chaque sous-dossier contient les commandes des expériences correspondantes.
