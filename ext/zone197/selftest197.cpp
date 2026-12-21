// Doublure pour les tests de ext/zone197 seule : la liste de la zone 0x12 vient de ext/zone154 dans l'image.
// Les tests (tests/test_zone197.py) l'écrivent avant chaque appel.
extern "C" { struct Pair197s { unsigned long load, release; }; Pair197s ext154_enemy_assets[48]; }
