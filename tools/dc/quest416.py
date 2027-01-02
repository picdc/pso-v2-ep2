#!/usr/bin/env python3
"""Phase 416 (docs/dc/516-compteurs-east-tower.md) : quêtes de la Tour servies par newserv, hors de l'image.

  python3 -I tools/dc/quest416.py --gc-files DIR --map IMAGE/work/map --work TRAVAIL --out newserv/system/quests

Même chaîne que q494 (tools/dc/quest320.py). L'image ne reçoit que les deux opcodes des compteurs (ext/quest416). La quête est
écrite pour newserv : <out>/tower/q9223-dc-<langue>.bind, q9223-dc.datd (non comprimés), q9223.json. Numéro à part : celui du GC
désigne déjà la quête de l'épisode 2 (« different episode »). ClientCustomizationOnly : disques d'origine exclus. À plusieurs
depuis la phase 348 (docs/dc/547). Sorties hors du dépôt, jamais versionnées.
"""
import contextlib
import importlib.util
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]


def _load(name):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


quest320 = _load("quest320")
zone154, zone216, zone144 = quest320.zone154, quest320.zone216, quest320.zone144
zone249, zone217, zone190 = quest320.zone249, quest320.zone217, quest320.zone190
EXT = EP2 / "ext" / "quest416" / "ext.json"
EXT446 = EP2 / "ext" / "quest446" / "ext.json"            # phase 446 (doc 612) : opcodes GC des quêtes servies, F8EB à F8F2
EXT449 = EP2 / "ext" / "voile449" / "ext.json"            # phase 449 (doc 621) : voile de couleur, F8F3
EXT501 = EP2 / "ext" / "quest501" / "ext.json"            # phase 501 (doc 647) : F841, fiche de PNJ à toute adresse
# numéro GC -> (dossier newserv, nom, {étage DC: variante}) ; numéro servi = 9000 + numéro GC
LIST = {223: ("tower", "tower223", {0: 1, 5: 3, 17: 17}), 204: ("shops", "shop204", {0: 1}),
        224: ("tower", "tower224", {0: 1, 10: 28, 17: 17})}     # phase 418 : carte map_seabed01_02 (phase 339)
SERVED = 9000
META = {"ClientCustomizationOnly": True}                 # à plusieurs depuis la phase 348 : image et serveur de la 347
# Hopkins (0x31 TObjNpcNFM01) : classe et modèle présents au DC (table 8C309C28). Paganini (0xF5) : modèle du GC seul,
# remplacé par le vieil homme 0x0D.
NPCS = {(0x31, 10): 0x31, (0x31, 70): 0x31, (0xF5, 70): 0x0D,
        **_load("quest417").NPCS}


def configure():
    zone154.INCLUDES += [EXT, EXT446, EXT449, EXT501]
    _load("quest446").configure(zone154, zone216)         # phase 446 : PNJ et TObjQuestCol des quêtes de l'épisode 2 servies
    _load("quest417").configure(zone154)                  # phase 417 : q204 « Gallon's Shop »
    for k, v in NPCS.items():
        zone216.NPC_TYPES.setdefault(k, v)


@contextlib.contextmanager
def seabed(n):
    """q224 : variante 28 ; à l'étage 10, clé TOKeyCave01 gardée (le jeu libre la retire). Les autres quêtes ne changent pas."""
    if zone249.SEABED_VARIANT not in LIST[n][2].values():
        yield
        return
    maps, rules = zone217.MAPS, zone190.rules
    zone217.MAPS = {**maps, zone249.SEABED_VARIANT: zone249.SEABED[1]}
    zone190.rules = lambda f: {**rules(f), **({zone249.KEY: (zone249.KEY, "keep")} if f == zone249.SEABED_RULE else {})}
    try:
        yield
    finally:
        zone217.MAPS, zone190.rules = maps, rules


def served(n, rom, mapdir, say, S):
    """{chemin sous system/quests: octets} de la quête n."""
    folder, nm, _w = LIST[n]
    quest320.LIST[n] = LIST[n]
    try:
        with seabed(n):
            add, _q = quest320.quest(n, rom, mapdir, say, S)
    finally:
        del quest320.LIST[n]
    base = f"{folder}/q{SERVED + n}"
    out = {f"{base}-dc.datd": add[f"/PSO/{nm.upper()}_J.DAT"], f"{base}.json": (json.dumps(META) + "\n").encode()}
    out[f"{base}-dc-e.bind"] = add[f"/PSO/QUEST/{nm.upper()}_E.BIN"]
    return out


def main():
    arg = zone249.zone161.arg
    gc, maps, work, dest = arg("--gc-files"), arg("--map"), arg("--work"), arg("--out")
    if not (gc and maps and work and dest) or any(EP2 in pathlib.Path(p).resolve().parents for p in (work, dest)):
        raise SystemExit(__doc__)
    sys.path.insert(0, str(EP2 / "tools"))
    from convert import gsl
    work.mkdir(parents=True, exist_ok=True)
    zone249.configure(work, gc)
    S = {e.name: e.payload() for g in ("gsl_set_object.gsl", "gsl_set_enemy.gsl", "gsl_set_event.gsl")
         for e in gsl.read((pathlib.Path(gc) / g).read_bytes())}
    rom = (EP2 / "decomp" / "build" / "baserom.bin").read_bytes()
    for n in LIST:
        for p, b in served(n, rom, maps, print, S).items():
            f = pathlib.Path(dest) / p
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(b)
            print(f"  {f} : {len(b)} octets")


if __name__ == "__main__":
    sys.modules["quest416"] = sys.modules[__name__]
    main()
