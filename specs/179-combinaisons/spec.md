# Spec: Phase 179 — Combinaisons : Moola et Parts of EGG BLASTER

Suite du plan (`docs/16-butin-temple.md` §4, point 5). La Ver.2 n'a pas de combinaison d'objets ; le GC en a 178, dans ItemPMT.

## Faits GC
- Une entrée fait 16 octets : outil (3), pièce équipée (3), résultat (3), niveau de mag, grind, niveau du joueur, section ; FF = sans condition.
- L'outil n'est utilisable que si **une seule** pièce équipée (13 emplacements) va avec lui, et si le joueur peut porter le résultat.
- À l'usage : la pièce équipée et un outil sont consommés, le résultat est créé avec l'état « expertisé » de la pièce, puis équipé.
- Moola : Cane (grind 55, niveau 100), Stick (40, 110), Mace (25, 120), Club (10, 130) → SUMMIT MOON ; SPIRIT GARMENT → AURA FIELD, sans condition.
- Parts of EGG BLASTER : Handgun (niveau 50), Autogun (60), Lockgun (70), Railgun (80), Raygun (90) → EGG BLASTER.
- Les trois résultats existent déjà en Ver.2.

## Critères
1. Les deux outils ont fiche, nom, description et icône ; les objets d'origine et ceux des phases 176 à 178 sont identiques.
2. « Use » est grisé sans pièce compatible, avec deux pièces compatibles, ou si une condition manque.
3. Dans Flycast : l'usage remplace la pièce, consomme un outil ; après Quit Game le résultat est toujours là.
4. Les outils d'origine gardent leur comportement.

## Suite
Amplificateurs : RECOVERY, BLUE et YELLOW BARRIER sont faits (phase 176) ; il manque les MERGE et leur effet (phase 183). AddSlot et les trois cadeaux : phases suivantes.
