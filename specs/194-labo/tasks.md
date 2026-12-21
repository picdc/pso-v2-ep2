# Tâches — phase 194 (Labo)

- [x] T001 Étude des objets, PNJ et tests de zone 0 (docs/dc/314a-labo-etude.md, agent).
- [x] T002 Carte du Labo convertie au tampon d.rel de la ville (0x93000) ; variante 1 de la ville (ext/zone194, tools/dc/zone194.py).
- [x] T003 zone152.CHANGED : contrôle qemu des zones 0..0x11 avec le changement voulu de la zone 0 ; zone190.check_free accepte
      une variante de plus à l'étage 0.
- [x] T004 Placements du Labo (objets, PNJ, lumières).
- [x] T005 Flycast : départ à l'entrée (10, 0, 240) ; téléporteur 0x45 vers le bureau du Chef ; téléporteur principal vers le
      Temple ; pas de voitures ; points de retour du Labo posés (lus en mémoire). Photos : ../scratch/p194/photos/.
- [x] T006 Flycast : mort dans une zone -> retour devant l'infirmière du Labo. En cours : mort3.code (j/) ne tue pas encore le
      personnage (le monstre ne frappe pas pendant le téléport en boucle). Essayer de mettre les PV à 0 directement.
- [x] T007 Flycast : comptoirs (guilde vue ; télépipe non essayé, points vérifiés par la collision) (guilde, banque, boutiques, infirmerie, tekker).
- [x] T008 Zones de musique de la ville (TObjBgmCol, 12) encore créées au Labo : les neutraliser ou jouer labo.adx.
- [x] T009 Tests (tests/test_zone194.py : liaison, outil), suite complète, docs/dc/314-labo.md (octets pris, mots modifiés),
      README, 00-plan, journal, TODO-essais ; message à la coordination.
- [ ] T010 Progression Ep2 (doc 18 §4 étape 2) : phase suivante.

Reprise : branche phase-194 ; image `../scratch/p194/build.sh` (écrire `OK` dans gdi/ok si « contrôle : OK ») ; banc
`../scratch/p194/j/` (`./ouvre.sh lab 93 2-3 ep lab`, écran 93).

À reprendre aussi (signalé par la coordination, 2026-12-21) : Olga Flow ne lâche rien. `finish` du contrôleur n'appelle pas le
butin (6x60), et le rt 0x4E est posé sur la forme 2, pas sur le contrôleur (ext/enemy193, ext/enemy193b/olga2.cpp).

- [x] T011 Olga Flow : la fin demande le butin (8C0129F4), au pied du joueur ; indice 0x4F (0x4E : taux 0 dans l'ItemPTl).
      Flycast : 672 Meseta.

Résultats de reprise : la mort en zone ramène au Labo en (0, 0, 0) (mode quête : soin sans téléport), un sol du Labo.
