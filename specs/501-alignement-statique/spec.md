# Phase 501 — Analyse statique des accès mal alignés

Demande de l'utilisateur, relayée par la coordination : écarter les autres erreurs d'alignement possibles sur une vraie Dreamcast, après le gel
de la phase 484. Le SH-4 refuse une lecture ou une écriture de 16 bits à une adresse impaire, et de 32 bits hors d'un multiple de 4.

Critères :

1. Code ajouté (`ext/`, compilé par `mwshc`), modules compris : chaque accès de 16 ou 32 bits est classé ; aucun site non expliqué.
2. Données converties et tables posées : les adresses internes que le jeu lit par mots sont des multiples de 4.
3. Code du jeu d'origine qui lit ces données : sites qui supposent un alignement que nos données ne respectent pas.
4. Corriger ce qui est certain, quêtes identiques à l'octet. Un contrôle automatique dans les tests et dans l'outil d'image.
5. Preuve en Flycast strict avant et après la correction. Suite complète verte.

Hors sujet (phase 503) : liaison alignée sur 4, contrôle des décalages des structures, `tools/convert/alignement.py`, filet à l'exécution.
