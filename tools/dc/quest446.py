#!/usr/bin/env python3
"""Phase 446 (docs/dc/612-opcodes-gc.md) : quêtes de l'épisode 2 débloquées par les opcodes F8EB à F8F2, servies par newserv.

Appelé par tools/dc/quest416.py (configure : table d'objets de l'image) et tools/dc/quest450.py (Ep2.build : règles d'une quête).
Rien ici ne change les quêtes de l'image ni celles déjà servies.
"""
import contextlib
import importlib.util
import pathlib
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent


def _load(name):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


# PNJ du Labo : (type GC, salle) -> type DC. 0x09, 0x1F, 0x25, 0x27, 0x28 : mêmes classes au DC. 0xF7 Nol -> 0x01, 0xD3 -> 0x05 :
# comme aux autres salles (quest323, zone194).
NPCS = {(0x1F, 10): 0x1F, (0x25, 40): 0x25, (0x27, 30): 0x27, (0x28, 40): 0x28, (0xF7, 30): 0x01, (0xF7, 50): 0x01, (0xD3, 40): 0x05}
# TObjQuestCol (0x12) : lance une étiquette à l'approche. Sans modèle, dans la table de la ville du DC (8C2F4530) ; absent de celle de la
# zone 0x12, il y est ajouté.
QUEST_COL, QUEST_COL_CREATE = 0x0012, 0x8C034098
BLOB = 0x0152                                             # TContainerAncient01 : comme 0x2B0 (zone152.OBJECTS), caisse 0x161
BARBA, GOL = 0xE, 0x10                                    # étages du jeu libre des arènes (zone190.BOSSES)
# Nom du fichier -> {étage DC: arène du jeu libre}, étages de la Tour, étages aux Fonds marins _02 (variante 28).
ARENAS = {"q230": {6: BARBA, 7: GOL}}
BOSS_AFTER = {"q230": {2: 6},                             # téléporteur de boss du Temple (0x19) : l'arène de Barba Ray de la quête
              "q501": {1: BARBA, 3: GOL}}                 # phase 469 (doc 616) : Temple -> Barba Ray (0xE), Vaisseau -> Gol Dragon (0xF du GC)
TOWERS = {"q236": (0x10, 0x11)}
# Variante de carte -> étage du jeu libre dont les règles d'objets valent : q230 met le Temple aux étages 3 et 4, le Vaisseau au 5.
RULES = {"q230": {9: 1, 11: 2, 15: 4}}
# Tour : types gardés en plus (sans modèle, même code au GC et au DC ; comme q222, quest323.KEEP, et quest320.KEEP_314).
KEEP = {"q230": (0x01A5, 0x01A6),                         # débris du duel 2, dans bm_o_vs2.bml (quest323.KEEP)
        "q207": (0x00C0,)}                                # phase 448 : clés TOKeyCave01 (zone249.KEY), quatre à l'étage 8
TOWER_KEEP = (0x0023, 0x0024, 0x00DE)
NAMES = ("q087", "q203", "q211", "q229", "q230", "q232", "q235", "q236", "q488")
# Phase 469 (doc 616) : q501 « Maximum Attack E: VR », mêmes règles (arrivées de boss, étage 15 du GC à l'étage 0x10). Les arènes
# s'allument par la variante de carte (ext166_variant : Barba Ray 7, Gol Dragon 8), quel que soit l'étage.
OTHERS = ("q501", "q207")                                 # q207 : phase 448 (doc 615)
FLOOR15 = ("q087", "q501")


def configure(zone154, zone216):
    for k, v in NPCS.items():
        zone216.NPC_TYPES.setdefault(k, v)
    if not any(t == QUEST_COL for t, _f in zone154.OBJ_CREATE):
        zone154.OBJ_CREATE = zone154.OBJ_CREATE + [(QUEST_COL, QUEST_COL_CREATE)]


def floors_of(name, blocks):
    """Blocs du .dat, étage 15 du GC à sa place du DC (0x10) quand le script y envoie (quest216.FLOOR_MAP) : q087, q501."""
    if name not in FLOOR15:
        return blocks
    fm = _load("quest216").FLOOR_MAP
    if any(f in fm.values() for _k, f in blocks):
        raise SystemExit(f"{name} : étage de l'arène déjà employé")
    return {(k, fm.get(f, f)): b for (k, f), b in blocks.items()}


# Affiches du Labo (TObjSinBoard, présent au DC) : gardées pour la seule quête qui leur donne une image (F8EF). Sans image, le DC ne dessine rien.
SIN_BOARD = 0x001A
BOARDS = {"q211"}


@contextlib.contextmanager
def adapted(name, quest320):
    """Règles de la quête, par-dessus quest320.patched : arènes à d'autres étages, Tour à l'étage 0x10, carte _02 des Fonds marins,
    TObjQuestCol gardé, caisses 0x152."""
    if name not in NAMES + OTHERS:
        yield
        return
    z217, z190, z152, z249 = quest320.zone217, quest320.zone190, quest320.zone217.zone152, quest320.zone249
    boss, maps, rules, ready, after = dict(z217.BOSS_FLOORS), z217.MAPS, z190.rules, z190.READY, dict(z190.BOSS_AFTER)
    for f, a in ARENAS.get(name, {}).items():
        z217.BOSS_FLOORS[f] = z190.BOSSES[a]
    z190.BOSS_AFTER.update(BOSS_AFTER.get(name, {}))
    z217.MAPS = {**maps, z249.SEABED_VARIANT: z249.SEABED[1]}
    rule_floor, by_var = z217.RULE_FLOOR, RULES.get(name, {})
    z217.RULE_FLOOR = lambda floor, var: by_var.get(var) or rule_floor(floor, var)
    extra = {QUEST_COL: (QUEST_COL, "keep"), BLOB: z152.OBJECTS[0x02B0]}
    extra.update({t: (t, "keep") for t in KEEP.get(name, ())})

    def adapted_rules(floor):
        if floor in TOWERS.get(name, ()):
            return {**quest320.tower_rules(), **{t: (t, "keep") for t in TOWER_KEEP}, **extra}
        return {**rules(floor), **extra}
    z190.rules = adapted_rules
    z194 = quest320.zone217.zone194
    labo_keep = z194.KEEP
    z194.KEEP = labo_keep | ({SIN_BOARD} if name in BOARDS else set())
    z190.READY = ready | set(ARENAS.get(name, {})) | set(TOWERS.get(name, ()))
    try:
        yield
    finally:
        z217.BOSS_FLOORS.clear()
        z217.BOSS_FLOORS.update(boss)
        z190.BOSS_AFTER.clear()
        z190.BOSS_AFTER.update(after)
        z217.MAPS, z190.rules, z190.READY, z217.RULE_FLOOR = maps, rules, ready, rule_floor
        z194.KEEP = labo_keep
