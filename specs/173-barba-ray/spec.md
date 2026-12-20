# Spec: Phase 173 — Barba Ray

Demande de l'utilisateur (2026-12-20) : « Oui » à Barba Ray, après le Gal Gryphon.

## Critères

1. Le Barba Ray GC (type 0xCB) se bat sur le DC, sur son radeau, dans son tunnel, avec ses démos, ses sons et sa musique.
2. On y va par le garde de la deuxième quête. Sa mort ouvre le retour en ville.
3. La mémoire suffit ; le retour en ville la rend ; les autres zones et le De Rol Le d'origine marchent toujours.

## Découpage

| Lot | Contenu | Où |
|---|---|---|
| A | boss : `TBoss7DeRolLeC`, articulations, tentacules, lasers, balles, pads, `TBoss7Crawfish`, morceaux | `ext/enemy173/`, `tools/dc/enemy173.py`, `tests/test_enemy173.py` |
| B | arène : tunnel, poussière, gerbes, collision, téléporteur, zone, caméras, sons, quête | `ext/arena173/`, `tools/dc/zone173.py`, `tests/test_zone173.py` |

## Interface (`ext/*/include/barba173.h`, même contenu des deux côtés)

| Symbole | Rôle | GC | Fourni par |
|---|---|---|---|
| `ext173_barba_create(rec)` | création, type 0xCB | 802ED900 | A |
| `ext173_barba_load_assets()`, `_release_assets()` | liste de la zone | 802ED94C, 802ED8B8 | A |
| `ext173_tunnel_stop_scroll()` | demande d'arrêt du tunnel (0x200) | 802F1660 | B |
| `ext173_tunnel_stop_spin()` | fin du déport latéral | 802F168C | B |
| `ext173_tunnel_spin_positive()`, `_negative()` | déport latéral (0x2000, 0x1000) | 802F169C, 802F16B4 | B |

## Hors périmètre

Synchronisation en ligne, écran partagé, Dark Falz / Olga Flow.
