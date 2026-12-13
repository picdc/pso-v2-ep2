# Phase 157 — Passer les écrans de choix de connexion (patch SH-4)

Demande de l'utilisateur (2026-12-13) : « permettre de passer l'écran de sélection de connexion. En gros une fois
qu'on sélectionne le multijoueur, les deux écrans suivants sont acceptés tout de suite et ça utilise une des deux
connexions par défaut. »

## Critères

- Identifier par le code DC (et un vidage si utile) les deux écrans qui suivent le choix du multijoueur, la
  liste des connexions (d'où elle vient : flash, VMU, fichier) et ce que chaque écran valide.
- Patch de l'exécutable : les deux écrans sont validés tout de suite ; la connexion choisie est réglable
  (1re ou 2e) à la construction ; repli sûr si la connexion par défaut n'existe pas (afficher l'écran normal).
  Aucun effet sur le solo ni sur le reste du parcours en ligne.
- Forme : patch sur place ou en zone libre (pas d'extension), compatible avec le patch de la phase 156 (pas de
  recouvrement : 8C296E00..8C297024 est pris). Un patch newserv est impossible (écrans avant la connexion).
- `qemu-sh4` du pur ; GDI hors dépôt (option : avec ou sans le patch 156) ; octets changés listés ; essai.
- Doc `docs/dc/259-connexion-rapide.md` ; README, journal, plan.
