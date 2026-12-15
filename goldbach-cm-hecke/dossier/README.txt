Dossier Goldbach CM-Hecke -- version 1.0, 15 décembre 2026

Goldbach_CM_Hecke.pdf : manuscrit consolidé (version de recherche).
Goldbach_CM_Hecke.tex : source LaTeX ; compiler pdflatex trois fois.
goldbach_sturm_certificate.cpp : certificat positif pour le filtre {3,7}.
goldbach_sturm_certificate_verified.txt : sortie de la nouvelle exécution exacte.
goldbach_filter_3_5_certificate.cpp et .txt : tentative négative antérieure pour {3,5}.
verify_counts.py et verified_counts.txt : contrôles numériques indépendants.

Compilation du certificat :
  g++ -O3 -std=c++17 goldbach_sturm_certificate.cpp -o certificate
  ./certificate
Le programme utilise environ 1,3 Go de mémoire. La sortie attendue est
"total nonzero Sturm coefficients 0" et le code de sortie 0.
Le certificat négatif {3,5} retourne 1 car l'identité candidate est fausse.

Aucune preuve de Goldbach n'est revendiquée. La section 9 établit une loi
exacte d'ordre dans les corps de classes d'anneau et le verrou restant.
