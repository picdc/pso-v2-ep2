# Phase 285 — `sync_register2` (EF) des quêtes du Labo

_2026-12-22. Doc : docs/dc/396-sync-register2.md._

## Exigences

1. Vérifier au GC (faits) que EF prend une valeur immédiate.
2. EF → D9 quand la valeur empilée est immédiate ; EF gardé si un registre est empilé.
3. Une ligne dans `quest216.py`.
4. Les 18 quêtes identiques à part ces instructions (test indépendant du décodeur).
5. Image `ep` : contrôle OK, seuls les fichiers des quêtes touchées changent. Suite sans échec.
