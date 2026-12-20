# 295 — Combinaisons d'objets : Moola, Parts of EGG BLASTER (phase 179)

_2026-12-20. Spec : `specs/179-combinaisons/`. Suite de [294](294-armes-genres-absents.md), même extension et même outil._

## 1. Objets

| Outil | Code GC | Code DC | Id | Pièce équipée → résultat |
|---|---|---|---|---|
| magic rock « Moola » | 030E08 | 030E25 | 26C | Cane +55 (niveau 100), Stick +40 (110), Mace +25 (120), Club +10 (130) → SUMMIT MOON |
| | | | | SPIRIT GARMENT → AURA FIELD |
| Parts of EGG BLASTER | 030E0C | 030E26 | 26D | Handgun (niveau 50), Autogun (60), Lockgun (70), Railgun (80), Raygun (90) → EGG BLASTER |

Les trois résultats existent déjà en Ver.2 : seuls les outils et le code manquaient.

## 2. Ce que fait le GC

- Table de 178 entrées de 16 octets dans ItemPMT (racine +0x44) : outil, pièce, résultat, niveau de mag, grind, niveau, section ;
  FF = sans condition. Recherche : 8011C290 ; conditions : 80104F9C ; remplacement : 80100060.
- L'outil ne sert que si une seule des treize places d'équipement va avec lui, et si le joueur peut porter le résultat.
- Une arme garde ses attributs (8011E7BC) et perd son grind. Une armure garde ses places d'unités (80117A80).

## 3. En Ver.2 (`ext/items176/combi179.cpp`)

- `item_object_create_funcs[0x0E]` (8C313A6C) mène à l'extension : nos deux outils reçoivent une copie de la vtable de
  `TItemObject`, où seule la méthode « use » (+0xB0) change. Les 37 outils d'origine du groupe gardent la leur.
- `item_test_usage_flags` (8C1C93B8) : « Use » grisé si la combinaison est impossible.
- La fiche reçoit le bit 1, que la Ver.2 demande pour proposer « Use » ; le GC s'en passe, son test de combinaison suffit.
- Seul le joueur qui se sert de l'outil agit, avec les sous-commandes du jeu : déséquiper (6x26), supprimer (6x29), créer
  (6x2B), équiper (6x25). Aucune nouvelle commande réseau. Les unités d'une armure sont remises à leur place.
- Boutique d'outils : un des deux par arrivage.
- `tools/dc/items176.py` compare la table de l'extension à celle du GC à chaque construction.

## 4. Essais dans Flycast

Personnages de niveau 200, Forêt 1. Codes relevés en mémoire après chaque geste.

| Geste | Résultat |
|---|---|
| « Use » sans pièce compatible | grisé, rien n'est consommé |
| Cane +55 équipée, Moola | SUMMIT MOON équipée, une Moola de moins ; attribut 30 % gardé, grind 0 |
| Handgun +5 équipé, Parts of EGG BLASTER | EGG BLASTER équipé ; attribut 30 % gardé, grind 0 |
| SPIRIT GARMENT à quatre places avec une unité, Moola | AURA FIELD équipée, quatre places, l'unité toujours en place 9 |
| Quit Game, puis redémarrage à froid | SUMMIT MOON, AURA FIELD, l'unité et EGG BLASTER toujours là |
| Boutique d'outils | Moola en 18e ligne, achetée 80 mésètes (prix de la fiche GC) |

- À ce niveau la liste d'outils est limitée à 18 : s'il n'y a plus de place, l'outil neuf prend celle du dernier article tiré.
- Conditions de niveau et de grind, double pièce, deux unités : vérifiées sous qemu (`test_combinaisons`), pas en jeu.
- Pas vu : jeu en ligne, console, le raccourci « Short list ».

## 5. Contrôles

Base : `zone175` (Temple compris). Suite complète : 493 tests, 0 échec, 17 sautés. Image : « contrôle : OK », piste 3 sha1
`6f630ea095a4f2b67a186eaf3d6f867b189c28b0`.
