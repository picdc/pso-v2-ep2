# Phase 220 — Banc d'essai GC (Dolphin) ↔ DC (Flycast)

_2026-12-21. Coordination, demande de l'utilisateur. Doc : docs/dc/342-banc-gc-dc.md. Suite de l'étude 341._

## But

Comparer le jeu GC et le jeu DC modifié avec le même personnage, au même endroit, sur un monstre déjà porté.

1. Recopier un personnage GC vers DC : fiche lue en mémoire GC, écrite en mémoire DC (classe, section ID, apparence,
   niveau, EXP, stats, méseta, inventaire, techniques) ; codes d'objets par les tables du projet. Test sans émulateur.
2. Aller à un étage dans Dolphin par écriture en mémoire. Cible : Montagne de l'épisode 2, Normal.
3. Première comparaison : Ul Gibbon ou Gibbles en Montagne. PV max, ATP/DFP/EVP, dégâts reçus, photo des deux côtés.
   Les écarts sont signalés, pas corrigés.
4. Mode d'emploi du banc pour les autres sessions.

## Règles

Dolphin sur :141–:149, Flycast sur :151–:159, chacun dans un espace réseau vide. Console Flycast inventée (copie de
base-essai dans scratch/p220), jamais la console personnelle. Rien du disque, des cartes, ni photo dans le dépôt.
Trois cœurs au plus. Faits seulement de pso-gc et newserv.

## Hors de cette phase

Le réseau GC (DHCP de l'adaptateur, `$savechar`/`$loadchar`). Correction des écarts trouvés. Butin comparé.
