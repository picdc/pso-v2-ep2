# Phase 443 — Barba Ray : les écrevisses d'une console en retard

- Défaut trouvé en phase 442 : la dernière écrevisse d'une vague pouvait manquer chez le joueur qui suit.
- Correction : quand l'action suivante arrive, il sort d'abord les écrevisses qui restent. +116 octets, accord du coordinateur.
- Contrôles : cas 51 de l'essai sous qemu, qui échoue avec l'ancien code ; à deux en jeu, en Ultimate et en Hard, B retardé exprès et sans
  retard, 0 écrevisse manquante ; même essai sur l'ancienne image comme témoin ; suite complète.
- Doc : `docs/dc/575-ecrevisses-en-retard.md`.
