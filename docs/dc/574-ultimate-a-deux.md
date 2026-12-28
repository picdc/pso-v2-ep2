# 574 — L'Ultimate de l'épisode 2 à deux en ligne (phase 442)

2026-12-27. Banc : `tests/jeu/ultime442.py`. Aucun changement du client, du serveur ni des cartes dans cette phase.

## 1. Résultat

- **Les quatre boss sont vaincus à deux en Ultimate**, entrés ensemble ou avec B qui arrive en plein combat. 0 écart d'action, 0 erreur au serveur.
- **Butin** : même objet chez A, chez B et au serveur, puis mêmes sacs après ramassage.
- **Jeu libre** : Vaisseau, Jungle Est, Fonds marins bas ; 0 écart de butin.
- **Mémoire** : 0 refus. Au plus bas, 165 Ko libres et un bloc de 127 Ko ; il en faut 64 et 32.
- **Un défaut du client**, chez Barba Ray : une écrevisse pouvait manquer chez B. Corrigé en phase 443 (doc [575](575-ecrevisses-en-retard.md)).
- **Une question d'équilibre**, chez Olga Flow : §4. Rien n'a été changé.

## 2. Essais

| Boss | Cas | Actions communes | Butin comparé et pris |
|---|---|---:|---|
| Gol Dragon | ensemble | 52 | aucun objet lâché |
| Gol Dragon | B arrive sur l'étage | 18 | `030500` |
| Gol Dragon | B rejoint la partie | 26 | 2 000 mésètas (§3) |
| Barba Ray | ensemble | 53 | `000807` |
| Barba Ray | B arrive sur l'étage | 76 | `000807` |
| Barba Ray | B rejoint la partie | 59 | `030700` |
| Gal Gryphon | ensemble | 23 | mésètas |
| Gal Gryphon | B arrive sur l'étage | 53 | `030101` |
| Gal Gryphon | B rejoint la partie | 65 | `030700` |
| Olga Flow | ensemble, deux formes | 80 | `030e67` |
| Olga Flow | B arrive, forme 2 | 43 | `030e67` |
| Olga Flow | B rejoint, forme 2 | 48 | `030e67` |

Barba Ray « ensemble » et « B arrive » : image d'avant la 443, boss seul (les écrevisses sont au doc 575). Le jugement du banc d'origine échoue sur
ces deux essais ; ils sont acceptés par le jugement plus large du §3.

| Étages | Butin tiré par | Comparaisons | Écarts |
|---|---|---:|---:|
| 4 (Vaisseau) | le serveur | 15 | 0 |
| 7 (Jungle Est) et 11 (Fonds marins bas) | le client | 29 | 0 |
| 10 | le serveur | 15 | 0 |

Mémoire, le plus bas des deux consoles, sondes de `charge343` :

| Lieu | Tas libre | Plus grand bloc |
|---|---:|---:|
| Étage 4 | 351 Ko | 347 Ko |
| Étages 7 et 11 | 224 Ko | 224 Ko |
| Étage 10 | 206 Ko | 205 Ko |
| Gol Dragon | 1 041 Ko et plus | 667 Ko |
| Barba Ray | 1 106 Ko | 812 Ko |
| Gal Gryphon | 253 Ko | 127 Ko |
| Olga Flow, B rejoint en forme 2 | 165 Ko | 163 Ko |

(1 Ko = 1 000 octets.)

## 3. Ce que fait le banc

Il lance les bancs des boss (docs 563 à 566) et celui du butin (doc 570) sans les modifier. Il crée la partie en Ultimate et relit la difficulté sur
les deux consoles.

- **Joueurs renforcés.** Défense 3 000, 30 000 PV, soin à chaque image. L'équilibre du combat n'est donc pas mesuré ici.
- **Olga Flow** : les joueurs sont gardés intouchables pendant les deux combats (§4). La réaction de B aux coups de ce boss, en Ultimate en ligne,
  n'est donc pas couverte.
- **Jugement plus large.** Une action de 6 images au plus peut n'être vue que d'un côté, chez A ou chez B. Le banc d'origine ne le tolérait pas quand
  B arrive en cours de combat.
- **Mésètas** : les bancs des boss gardaient une bourse pleine (999 999), et le jeu refuse alors le ramassage. Le banc la met à 5 000. L'essai du Gol
  Dragon « rejoint » date d'avant : ses 2 000 mésètas ont été comparées, pas prises.

## 4. L'onde de sabre d'Olga Flow : tranché, on garde le GC

- Forme 1. Une onde naît à chaque pas, vit 8 pas, et touche à chaque pas dans un rayon de 50 en Ultimate (15 en Normal).
- Mesuré à deux en ligne : environ 550 PV par onde, **4 300 PV par pas** quand huit ondes se superposent. La défense ne compte pas.
- Le GC fait de même (803555B8, 802B6B40, rayons 80470C98) : même rayon, même durée, pas de liste des joueurs déjà touchés.
- Ce qui protège d'habitude, c'est le répit après un coup. En ligne, la règle 37 (doc 551) reprend le GC : **un pas en Ultimate**. Hors ligne : 60.
- Effet : en ligne, un joueur à 3 400 PV pris dans l'onde meurt en une fraction de seconde.
- Lecture du code du GC seulement ; pas essayé sur un GC en ligne.
- Choix : garder la règle du GC, ou rendre les 30 pas du Ver.2 en Ultimate en ligne. **Décision de l'utilisateur, 2026-12-27 : on garde le GC.**

## 5. Pas vérifié

- Trois et quatre joueurs en Ultimate. Une vraie console. Un joueur de force normale contre ces boss, en ligne.
