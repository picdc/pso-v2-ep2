#!/usr/bin/env python3
"""Phase 448 (docs/dc/615-pnj-a-modele.md) : PNJ de quête à modèle, pour q207 et q127.

- q207, type GC 0xFD (pâtissières, TObjNpcNgcBase) : même numéro dans la table de la zone 0x12, fabrique du DC TObjNpcCloakroomBase.
  Appelé par tools/dc/quest320.py (configure), après npc313. Le modèle bm_n_trunk_i_body.bml n'est que dans les archives de la ville et
  des Caves : posé seul dans /PSO/, comme celui du Rappy (npc313.files). Aucun fichier n'est versionné.
- q127, type GC 0x33 (TObjNpcEnemy) en Forêt 2 : enemies() en fait des fiches du DC. Le GC désigne un rang dans sa liste d'ennemis chargés,
  triée par numéro (rotation x de la fiche). Ici : 0x45, le PNJ Rappy du DC, marqué au paramètre 7 (ext/npc448).
"""
import importlib.util
import pathlib
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]


def _load(name):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


npc280 = _load("npc280")
EXT = EP2 / "ext" / "npc448" / "ext.json"
LADY = 0x00FD
CREATE = (LADY, "ext448_lady_create", 0)
ASSETS = "ext448_lady"
INSTANCE = 0x3D4 + 0x24 + 0x24                            # TObjNpcCloakroomBase (0x3D4) + TObjControl (0x24) + en-têtes de bloc
GSL, MODEL = "PSO/GSL_CITY.GSL", "bm_n_trunk_i_body.bml"

NPC_ENEMY, NPC_LAPPY = 0x33, 0x45
FOREST2 = 2
# Forêt 2 du GC : numéros inscrits par les ennemis chargés, dans l'ordre (table de ressources 804993D0 ; caisse, 3 Booma, 2 Rappies, Mothmant,
# 2 loups, 0xB, 3 Moja). Le rang en est l'indice.
NUMBERS = (1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 50, 51, 52)
TAG, NONE = 0x4480, 10
KINDS = {5: 0, 6: 1, 2: 2, 3: 3, 4: 4, 9: 5, 10: 6, 50: 7, 51: 8, 52: 9}       # numéro GC -> modèle de ext/npc448 (enum NPC_*)


def enemies(d):
    """Bloc d'ennemis d'un étage de Forêt 2 : chaque 0x33 devient un PNJ du DC. Le reste est gardé à l'octet. Un modèle que
    l'extension n'a pas (caisse, Mothmant, 0xB) arrête l'outil."""
    out = bytearray(d)
    for i in range(0, len(d) - 0x47, 0x48):
        if struct.unpack_from("<H", d, i)[0] != NPC_ENEMY:
            continue
        rank = struct.unpack_from("<i", d, i + 0x20)[0]
        if struct.unpack_from("<2h", d, i + 0x40) != (0, 0):
            raise SystemExit(f"PNJ 0x33 : paramètres 6 et 7 non nuls (fiche {i // 0x48})")
        number = NUMBERS[rank] if 0 <= rank < len(NUMBERS) else None
        struct.pack_into("<i", out, i + 0x20, 0)
        if number is not None and number not in KINDS:
            raise SystemExit(f"PNJ 0x33 : modèle d'ennemi {number} absent de ext/npc448 (rang {rank})")
        struct.pack_into("<H", out, i, NPC_LAPPY)
        struct.pack_into("<h", out, i + 0x42, TAG + (NONE if number is None else KINDS[number]))
    return bytes(out)


def files(iso, say):
    """{chemin du disque: octets} : le modèle des pâtissières, seul."""
    from convert import gsl                              # noqa: E402
    e = next((e for e in gsl.read(iso.read_file(GSL)) if e.name.lower() == MODEL), None)
    path = f"/PSO/{MODEL.upper()}"
    if e is None:
        raise SystemExit(f"{GSL} : {MODEL} absent")
    if path in {p.upper() for p in iso.files}:
        raise SystemExit(f"{path} : déjà sur le disque")
    b = e.payload()
    say(f"PNJ 0xFD : {path} {len(b)} octets (de {GSL})")
    return {path: b}


def configure(zone154, work):
    if any(t == LADY for t, _f, _k in zone154.CREATE):
        raise SystemExit("type 0xFD déjà dans la table de création de la zone 0x12")
    npc280.tables(work, CREATE, ASSETS, "TObjNpcCloakroomBase (phase 448)")
    zone154.CREATE = zone154.CREATE + [CREATE]
    zone154.ASSETS = zone154.ASSETS + [ASSETS]
    zone154.TYPES[LADY] = "TObjNpcCloakroomBase (pâtissière de q207)"
    zone154.VARIANTS[(LADY, 0)] = "TObjNpcCloakroomBase"
    zone154.INSTANCE[LADY] = INSTANCE
    zone154.INCLUDES.append(EXT)
