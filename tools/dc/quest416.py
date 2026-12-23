#!/usr/bin/env python3
"""Phase 416 (docs/dc/516-compteurs-east-tower.md) : quêtes de la Tour servies par newserv, hors de l'image.

  python3 -I tools/dc/quest416.py --gc-files DIR --map IMAGE/work/map --work TRAVAIL --out newserv/system/quests

Même chaîne que q494 (tools/dc/quest320.py). L'image ne reçoit que les deux opcodes des compteurs (ext/quest416). La quête est
écrite pour newserv : <out>/tower/q9223-dc-<langue>.bind, q9223-dc.datd (non comprimés), q9223.json. Numéro à part : celui du GC
désigne déjà la quête de l'épisode 2 (« different episode »). ClientCustomizationOnly : disques d'origine exclus ; un seul joueur :
les monstres de l'épisode 2 ne sont pas synchronisés (doc 22). Sorties hors du dépôt, jamais versionnées.
"""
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
EXT = EP2 / "ext" / "quest416" / "ext.json"
# numéro GC -> (dossier newserv, nom, {étage DC: variante}) ; numéro servi = 9000 + numéro GC
LIST = {223: ("tower", "tower223", {0: 1, 5: 3, 17: 17}), 204: ("shops", "shop204", {0: 1})}
SERVED = 9000
META = {"ClientCustomizationOnly": True, "AvailableIf": "V_NumPlayers == 1"}
# Hopkins (0x31 TObjNpcNFM01) : classe et modèle présents au DC (table 8C309C28). Paganini (0xF5) : modèle du GC seul,
# remplacé par le vieil homme 0x0D.
NPCS = {(0x31, 10): 0x31, (0x31, 70): 0x31, (0xF5, 70): 0x0D,
        **_load("quest417").NPCS}


def configure():
    zone154.INCLUDES.append(EXT)
    _load("quest417").configure(zone154)                  # phase 417 : q204 « Gallon's Shop »
    for k, v in NPCS.items():
        zone216.NPC_TYPES.setdefault(k, v)


def served(n, rom, mapdir, say, S):
    """{chemin sous system/quests: octets} de la quête n."""
    folder, nm, _w = LIST[n]
    quest320.LIST[n] = LIST[n]
    try:
        add, _q = quest320.quest(n, rom, mapdir, say, S)
    finally:
        del quest320.LIST[n]
    base = f"{folder}/q{SERVED + n}"
    out = {f"{base}-dc.datd": add[f"/PSO/{nm.upper()}_J.DAT"], f"{base}.json": (json.dumps(META) + "\n").encode()}
    out[f"{base}-dc-e.bind"] = add[f"/PSO/QUEST/{nm.upper()}_E.BIN"]
    return out


def main():
    zone249 = quest320.zone249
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
