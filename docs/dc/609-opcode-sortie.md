# 609 — Sortie de quête : opcode F8EA (phase 465)

_2026-12-28. Voie B du doc [607](607-sortie-de-quete.md), choisie par l'utilisateur._

## 1. Ce qui est posé

- **Jeu** : deux mots dans la table des opcodes F8, entrée F8EA (8C324518 et 8C32451C, à 0 dans la ROM, libres dans tous les
  manifestes). Décodeur sans argument 8C16C6F0 (celui de `77` et de F85C), gestionnaire 8C2087E0 `sub6x73_handler`.
  **0 octet d'extension.** Manifeste `ext/quest465/ext.json`, ajouté par `quest417.configure()`.
- Image reconstruite : contrôle OK, 906 mots posés conformes (904 + 2).
- **Outil** : `quest216.QEXIT` vaut `77` par défaut, donc l'image ne change pas. `quest452.served()` le passe à F8EA
  (`served_exit`) pour les trois sources servies. Les 6 quêtes de l'image qui ont `qexit` (201, 216, 222, 239, 438, 494) sont
  refaites, mais seulement si la reconstruction avec `77` est égale à l'octet au script de l'image ; l'en-tête (textes) de
  l'image est gardé.

## 2. Contrôle à l'octet

Service témoin avec `77` partout, comparé au service réel, instruction par instruction :
- 22 scripts changent (13 quêtes, toutes les langues) ; seuls les sites de `qexit` passent de `77` à F8EA. Étiquettes et
  données identiques.
- Tous les autres fichiers (.datd, .json, scripts sans `qexit`) sont identiques.
- Le service depuis master (avec la phase 380) est identique à l'octet aux fichiers de `scratch/p458/ns`, y compris les
  8 .bind de la phase 380.

## 3. Essais (Flycast, newserv local)

| Essai | Résultat |
|---|---|
| q295 à un | fin du script : `is_in_quest` 0 |
| q438 à un | « To be continued » : drapeau Hard 0x235 posé et gardé, `is_in_quest` 0 |
| q438 à deux | réussi ; A sort de la quête (`is_in_quest` 0), drapeau gardé ; 0 refus de mémoire, tas au pire 223 712 |
| q222 à un, sans le drapeau 0x52 | refus du script : texte, puis F8EA ; retour en ville hors quête |
| q222 à un, avec le drapeau 0x52 | réussi, récompense posée |
| q220 à un | refus (il faut deux joueurs) : retour en ville hors quête |
| q141 à deux, jusqu'au bout | « Great job. You will be teleported… » puis F8EA : A hors quête, en ville ; **B reste en quête** |
| q219 à deux, guichet : « No » | on reste dans la quête (les deux consoles) |
| q219 à deux, guichet : « Yes » | « Very well, let's go back to the lobby », puis F8EA : A en ville hors quête, B reste dans la quête |
| Labo hors ligne (event201) | inchangé : quête chargée, étage 16, tas 547 296 |

## 4. Refus et choix

- Dire « No » au guichet de q219 garde dans la quête, sur les deux consoles : le script n'appelle pas `qexit` sur cette branche.
- q222 sans le drapeau 0x52 et q220 à un joueur : le refus du script se termine bien par F8EA. Avant, avec `77`, le joueur
  restait dans la quête, ramené à l'étage 0.
- Mémoire : 0 refus ; tas au pire 223 712 (q438 à deux), 967 744 (q219 à deux).

## 5. q141 : la guichetière

Elle n'était jamais visée parce que les bancs se posaient à 22 unités devant elle. La visée demande
distance ≤ portée du curseur (15) + rayon de la sphère du PNJ (5), soit 20. À 15, elle est visée (identifiant 0x1000) ; en
marchant au stick, le joueur arrive à 14. Mêmes masques, même sphère (0x60403, rayon 5) et même table de méthodes que la
Secrétaire, à la seule différence du destructeur. Rien à changer dans le jeu, la quête ou l'outil.

## 6. Reste

- L'autre joueur n'est pas éjecté : F8EA n'agit que sur la console qui lit le script. C'est le comportement du GC.
- Sur console : voir `docs/TODO-essais.md`.
