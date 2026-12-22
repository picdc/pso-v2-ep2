#!/usr/bin/env python3
"""Phase 280 (docs/dc/365-pnj-cote-de-nuit.md) : TObjNpcEnemy (type 0x33) dans la zone 0x12, pour q201.

Appelé par tools/dc/zone249.py (configure). Ajoute à la table de création des ennemis de la zone 0x12 (ext154_enemy_create)
le type 0x33 -> ext280_npc_enemy_create, et à sa table de ressources la paire ext280_npc_enemy_{load,release}_assets.
Le PNJ : TObjNpcMaleBase du DC sans rendu ni ombre (au GC, sans modèle dans la Côte de nuit), parlant ; ressources chargées
dans la variante 27 seulement.
"""
import pathlib
import re

EP2 = pathlib.Path(__file__).resolve().parents[2]
EXT = EP2 / "ext" / "npc280" / "ext.json"
NPC_ENEMY = 0x0033
CREATE = (NPC_ENEMY, "ext280_npc_enemy_create", 0)
ASSETS = "ext280_npc_enemy"
INSTANCE = 0x3D4 + 0x24 + 0x24                            # TObjNpcMale (0x3D4) + TObjControl (0x24) + en-têtes de bloc


def tables(work, create=CREATE, assets=ASSETS, note="TObjNpcEnemy (phase 280)"):
    """zone154_tables.cpp du dossier de travail : une entrée de création et une paire de ressources de plus (phase 313 : aussi
    pour TObjNpcLappy, tools/dc/npc313.py)."""
    p = pathlib.Path(work) / "zone154_tables.cpp"
    s = p.read_text(encoding="utf-8")
    end_c, end_a = "    { 0xFFFF, 0, 250000.0f, 0 },\n", "    { 0, 0 },\n};"
    s, n = re.subn(r"ext154_enemy_create\[ENE_TEMPLE \+ (\d+)\]",
                   lambda m: f"ext154_enemy_create[ENE_TEMPLE + {int(m[1]) + 1}]", s)
    s, k = re.subn(r"ext154_enemy_assets\[ASSET_TEMPLE \+ (\d+)\]",
                   lambda m: f"ext154_enemy_assets[ASSET_TEMPLE + {int(m[1]) + 1}]", s)
    if n != 1 or k != 1 or s.count(end_c) != 1 or s.count(end_a) != 1 or s.count("struct CE154 {") != 1:
        raise SystemExit("zone154_tables.cpp : tables des ennemis inattendues")
    t, f, kids = create
    s = s.replace(end_c, f"    {{ {t:#x}, (unsigned long){f}, 250000.0f, {kids} }},          // {note}\n" + end_c)
    s = s.replace(end_a, f"    {{ (unsigned long){assets}_load_assets, (unsigned long){assets}_release_assets }},\n" + end_a)
    s = s.replace("struct CE154 {", f"void *{f}(void *rec);\nvoid {assets}_load_assets(void);\n"
                  f"void {assets}_release_assets(void);\nstruct CE154 {{")
    p.write_text(s, encoding="utf-8")


def configure(zone154, work):
    if any(t == NPC_ENEMY for t, _f, _k in zone154.CREATE):
        raise SystemExit("type 0x33 déjà dans la table de création de la zone 0x12")
    tables(work)
    zone154.CREATE = zone154.CREATE + [CREATE]
    zone154.ASSETS = zone154.ASSETS + [ASSETS]
    zone154.TYPES[NPC_ENEMY] = "TObjNpcEnemy (PNJ de quête sans modèle)"
    zone154.VARIANTS[(NPC_ENEMY, 0)] = "TObjNpcEnemy"
    zone154.INSTANCE[NPC_ENEMY] = INSTANCE
    zone154.INCLUDES.append(EXT)
    zone154.enemy154b.FLYING.add(NPC_ENEMY)              # hauteur GC gardée : le premier PNJ de q201 n'a pas de sol sous lui
                                                          # (collisions de la Côte identiques au GC : voulu)
