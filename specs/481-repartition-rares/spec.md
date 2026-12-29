# Phase 481 — Répartir un rare sur plusieurs monstres

- Étude et choix de l'utilisateur : doc 626, § 8. Chaque rare garde son monstre d'origine et son taux.
- Il s'ajoute à d'autres monstres de la même zone, même difficulté : trois au plus pour les sections de classe, un pour Whitill.
- Ensemble, les monstres ajoutés donnent la moitié des chances d'origine par traversée de zone ; jamais plus de la moitié du taux d'origine.
- Pas répartis : les rares déjà attendus une fois en quatre traversées, et ceux que seul un boss donne. Epsilon est un monstre ordinaire.
- Tables seulement : `tools/dc/sections460.py`, réglages dans `ext/rares462/taux.json`, monstres par zone dans `ext/rares462/monstres.json`.
- Un seul réglage du taux global, « multiplicateur des rares » (défaut 1), pour toutes les tables par classe ; jamais en mode `gc`. Même fonction pour le fichier
  du serveur seul.
- Contrôles :
  - rares d'origine et caisses à l'octet ; règles, plafond de 87,5 %, boss ; entrées de 4 Ko ; `gc` à l'octet ;
  - newserv relit toutes les listes, mêmes objets et mêmes chances ;
  - en jeu : table chargée, fréquences du client, liste du serveur, un rare ajouté tombé d'un vrai monstre et ramassé ;
  - multiplicateur à 1 : mêmes octets ; x2 et x5 relus par newserv ; image et serveur seul : mêmes octets ;
  - mémoire et TA, un joueur et trois PNJ ; suite complète.
- Doc : `docs/dc/627-repartition-rares.md`. Les taux solo viendront plus tard.
