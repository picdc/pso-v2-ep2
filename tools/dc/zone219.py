#!/usr/bin/env python3
"""Phase 219 (docs/dc/337-quetes-labo-4.md) : série 8 des quêtes du Labo (8-1 à 8-3, q436 à q438), et les 18 quêtes ensemble.

  python3 -I tools/dc/zone219.py build --cdi IMAGE.cdi --gdi DIR/disc.gdi --gc-files DIR [--work DIR]

Reprend tools/dc/zone218.py : même chaîne pour les dix-huit quêtes 5-1 à 8-3, menu en chaîne jusqu'à 8-3 (0x213 + 2k).

- Fonds marins (étages 10 et 11, variantes 19 à 22, phase 199 ; Dolmolm 230, Morfos 231, module de la 234) : règles du jeu
  libre, capsules -> terminaux 0x8B ; brouillards 17 et 111 traduits par la règle des Fonds marins (gardés).
- 8-2 met le bas du Fonds marins (variante 22) à l'étage 12 : ses placements passent par les règles de l'étage 11, puis
  ses ennemis sont remis à l'étage 12. Le choix du module et des modèles suit la variante (ext215_area_init), pas l'étage.
- 8-3 : Olga Flow à l'étage 0xD, variante 18 (phase 193), avec les placements de la quête ; olga_flow_is_dead -> gget 0x57 ;
  qexit -> p_return_guild ; compteurs de quête et voile noir retirés (quest216).
- Tas : estimé par étage des Fonds marins d'après la mesure Flycast de la phase 234 (jeu libre) et la différence des
  placements (quest_heap).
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


zone218 = _load("zone218")
zone217, zone216, zone190, zone154 = zone218.zone217, zone218.zone216, zone218.zone190, zone218.zone154
zone161, zone144 = zone218.zone161, zone218.zone144
zone199, zone193 = _load("zone199"), _load("zone193")

QUESTS = list(range(421, 439))                           # 5-1 .. 8-3
SERIES = list(range(436, 439))
SEABED = {zone199.FIRST + k: m for k, m in enumerate(zone199.MAPS)}                  # 19..22
OLGA = {zone193.VARIANT: zone193.MAP}                    # 18 : map_boss06
NATURAL = {v: f for f, (v0, maps) in zone199.FLOORS.items() for v in range(v0, v0 + len(maps))}

# Tas libre mesuré dans Flycast (doc 354, phase 234 : Normal, jeu libre, toutes familles chargées), par variante mesurée
FREE_HEAP = {19: 381_632, 21: 216_288}
FREE_SET = {19: "map_seabed01_00_00_off", 21: "map_seabed02_00_00_off"}   # placements du jeu libre mesurés
MIN_HEAP = 150 * 1024                                    # seuil de la coordination (doc 319)


def rule_floor(floor, var):
    return NATURAL.get(var, floor)


def fog_keep(floor):
    return set(zone199.FOG_DC) if floor in zone199.FLOORS else set()


def enemy_skip(var):
    """8-2, étage 12 (bas, variante 22) : 2 Deldepth. Le module (phase 215) ne charge leur modèle qu'en haut (63 Ko de tas, que
    le bas n'a pas avec les 41 Dolmolm de l'étage) : retirés."""
    return {zone218.zone217.zone216.zone233.zone231.zone215.DELD: "Deldepth en bas : modèle chargé en haut seulement"} \
        if var in (zone199.FIRST + 2, zone199.FIRST + 3) else {}     # carte _02 (29, phase 381) : gardés


def counts(e):
    """{type: nombre} de fiches d'ennemis GC (0x48 octets)."""
    out = {}
    for i in range(0, len(e) - 0x47, 0x48):
        t = struct.unpack_from("<H", e, i)[0]
        out[t] = out.get(t, 0) + 1
    return out


def quest_heap(n, S, floors, bin_size, dat_size, say):
    """Tas libre estimé aux étages des Fonds marins : mesure du jeu libre, moins les ennemis de plus (objet seul,
    zone154.INSTANCE ; les modèles sont déjà chargés), moins le script de la quête (TQuestData : taille + 0x400, gardé toute
    la quête). Le .dat n'y est plus : quest_dat_load_from_file (8C150004) le libère dès les placements copiés, au départ."""
    _q, blocks = zone216.source(n)
    out = {}
    for f, var in sorted(floors.items()):
        if var not in SEABED:
            continue
        base = 19 if var < 21 else 21
        free = counts(S[FREE_SET[base] + "e.dat"])
        mine = counts(blocks.get((2, zone217.gc_floor(f)), b""))
        live = set(zone199.LIVE) | {0xDB, 0xDD, 0xDE, 0xE0}
        extra = sum((mine.get(t, 0) - free.get(t, 0)) * zone154.INSTANCE.get(t, 0x400) for t in live)
        est = FREE_HEAP[base] - extra - bin_size
        out[f] = est
        say(f"q{n} étage {f} (variante {var}) : tas libre estimé {est} octets (mesure {FREE_HEAP[base]} en variante {base}, "
            f"ennemis de plus {extra}, script {bin_size}) ; Dolmolm {mine.get(0xDD, 0)} (jeu libre "
            f"{free.get(0xDD, 0)}), Morfos {mine.get(0xDE, 0)} ({free.get(0xDE, 0)}) : "
            f"{'au-dessus du' if est >= MIN_HEAP else 'SOUS le'} seuil de 150 Ko")
    return out


def heap_files(base, gc):
    def run(S, iso, rom, mapdir, say):
        add, rep = base(S, iso, rom, mapdir, say)
        fmts = zone144.op_formats(rom)
        for n in SERIES:
            q, _b = zone216.source(n)
            floors = {f: v for f, _z, v in zone216.designated(zone217.quest216.translate(
                q, fmts, zone217.quest216.end_flag(n)), fmts)}
            nm = zone217.name(n).upper()
            quest_heap(n, S, floors, len(add[f"/PSO/QUEST/{nm}_E.BIN"]) + 0x400, len(add[f"/PSO/{nm}_J.DAT"]), say)
        return add, rep
    return run


def configure(work, gc=None):
    zone217.MAPS.update({**SEABED, **OLGA})
    zone217.DROP_SETS.append((zone199, "DROPPED"))
    zone217.FOG_KEEP, zone217.RULE_FLOOR = fog_keep, rule_floor
    zone217.ENEMY_SKIP = enemy_skip
    zone217.SKIPPED[0x0224] = "TObjSeabedSuisoBrakable, aquarium cassable : absent du DC et du jeu libre, décor"
    zone218.configure(work, gc, QUESTS)
    if gc:
        zone154.QUEST_FILES = heap_files(zone154.QUEST_FILES, pathlib.Path(gc))


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone219-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
