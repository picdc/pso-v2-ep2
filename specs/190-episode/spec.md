# Spec: Phase 190 — Choisir l'épisode hors ligne

Demande de l'utilisateur (2026-12-20) : commencer par le choix de l'épisode 1 ou 2 hors ligne. Plan : `docs/18-choix-episode.md`
(étape 1). Doc : `docs/dc/310-choix-episode.md`.

## Changements par rapport au plan
- Le Temple et le Vaisseau sont maintenant prêts : 12 étages sur 15 (manquent les fonds marins, 0xA et 0xB, et Olga Flow, 0xD).
- Gol Dragon à l'étage 0x10 : le 0xF du GC est le salon du DC, on ne peut pas y attaquer.
- `map_variations[étage].a` garde le numéro de variante de nos cartes (0 à 16), comme dans nos quêtes. La table
  `SETDATAE2.REL` a donc des rangs vides.
- L'Ultimate du GC nomme les mêmes fichiers de placements : une seule table.

## Critères
1. Hors ligne, un écran « Episode 1 / Episode 2 » vient avant la difficulté.
2. Épisode 2 : le téléporteur principal liste les zones prêtes, sous leur nom. Chacune se charge, avec sa musique.
3. Les téléporteurs des cartes mènent d'une zone à l'autre et aux boss, aux numéros d'étage du GC. Aucun ne vise une zone absente.
4. Épisode 1 : étages, placements et tirages d'origine. En ligne : rien ne change.
5. Les quêtes marchent depuis les deux épisodes ; après une quête, l'épisode choisi est rétabli.
6. La sauvegarde ne change pas de format.

## Hors périmètre
Progression (tout est ouvert), Labo, table de butin propre à l'épisode 2, jeu en ligne, console.
