#!/usr/bin/env python3
"""Phase 199 (docs/dc/319-fonds-marins.md) : les Fonds marins (haut et bas) en jeu libre de l'épisode 2.

  python3 -I tools/dc/zone199.py build --cdi IMAGE.cdi --gdi DIR/disc.gdi --gc-files DIR [--work DIR]

Reprend tools/dc/zone197.py. Quatre variantes de carte de plus dans la zone 0x12 (19, 20 : map_seabed01_00, _01, haut ; 21, 22 :
map_seabed02_00, _01, bas), aux étages 10 et 11 du jeu libre, comme sur GC. Leur init de zone (ext/zone199) ouvre GSL_SEABED.GSL :
les objets de la jungle (zone de duel 2), la porte à quatre lampes du Temple et l'aquarium de la Tour.

Ennemis : seulement les familles déjà portées dans la zone 0x12 (Delbiter 0xDC, Recobox 0xDF). Les autres (Deldepth 0xDB,
Dolmolm 0xDD, resté en zone 16 depuis la phase 154, Morfos 0xDE, Sinow Zoa 0xE0) restent dans les placements du GC et sont retirées ici ; leurs phases les ajouteront (doc 319).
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


zone197 = _load("zone197")
zone154, zone161, zone190 = zone197.zone154, zone197.zone161, zone197.zone190
zone184, zone175, zone152, zone167, zone169 = (_load("zone184"), _load("zone175"), _load("zone152"), _load("zone167"),
                                               _load("zone169"))
doors336 = _load("doors336")

EXT = EP2 / "ext" / "zone199"
PLACE = "Fonds marins"
MAPS = ["map_seabed01_00", "map_seabed01_01", "map_seabed02_00", "map_seabed02_01"]   # /PSO/EP2 : 448 places (ext/zone191)
FIRST, LIGHTS = 19, [0x1C, 0x1C, 0x1D, 0x1D]          # zones GC de la lumière : 0x1C haut, 0x1D bas
UPPER, LOWER, OLGA, CCA, SEASIDE = 10, 11, 0xD, 5, 9
FLOORS = {UPPER: (FIRST, MAPS[:2]), LOWER: (FIRST + 2, MAPS[2:])}
LIVE = {0xDC: "Delbiter", 0xDF: "Recobox"}                                       # déjà portés dans la zone 0x12
LATER = {0xDB: "Deldepth", 0xDD: "Dolmolm", 0xDE: "Morfos", 0xE0: "Sinow Zoa"}    # phases suivantes (doc 319)

# ---- objets : types GC -> règles. Caisses : celles de la jungle (mêmes paramètres) ; portes : celle du Temple (mêmes paramètres)
BOX, DOOR, TANK, KEY, POISON = 0x0200, zone175.DOOR, zone184.TANK, 0x00C0, 0x0160   # clé : TOKeyCave01 (Temple) ; brouillard empoisonné (Vaisseau)
AS_BOX = {0x0088, 0x0091, 0x0092}                       # TObjContainerBase2, ContainerEnemy (vague perdue), ContainerBase
AS_DOOR = {0x0221, 0x0222}                              # TODoorFourLightSeabed, -U
FOG = 0x0018
# brouillards GC sans équivalent DC au même numéro (couleur et distance comparées) : 17 (noir, 70) -> 42 (noir le plus proche,
# comme la Tour) ; 111 (cyan clair 0x90E0D0, 700) -> 14 (bleu clair 0xE1E2FF). 10 et 45 : mêmes couleurs sur DC.
FOG_DC = {17: 42, 111: 14}
DROPPED = {0x0001, 0x0229, 0x02B8}                      # TObjParticle (comme au Temple), capsule (sans script de zone),
                                                        # TObjQuestColALock2 (script du jeu libre GC)

# ---- archive : celle de la Tour (objets de la jungle et aquarium), plus la porte du Temple
GSL_OUT, GSL_BASE, GSL_DROP, GSL_ADD = "/PSO/GSL_SEABED.GSL", zone184.GSL_BASE, zone184.GSL_DROP, zone184.GSL_ADD
DOOR_SRC, DOOR_DC, DOOR_NAMES = zone175.DOOR_SRC, zone175.DOOR_DC, zone175.DOOR_NAMES
GREEN_SRC, GREEN_DC = zone175.GREEN_SRC, zone175.GREEN_DC
ME = zone175.Settings(globals())
MUSIC_GC, MUSIC_DC = "W_N.adx", "/PSO/W_N.ADX"


def floors(work):
    """Copie de ext/zone190 (phases 193, 197) : étages 10 et 11, et la ligne 10 du téléporteur principal."""
    p = pathlib.Path(work) / "zone190_193.cpp"
    s = p.read_text(encoding="utf-8")
    subs = [("{ 0, 0, 0, 9 }, { 0, 0, 0, 10 },", f"{{ {FIRST}, 2, 1, 9 }}, {{ {FIRST + 2}, 2, 1, 10 }},"),
            ("#define READY 0x1FF ", "#define READY 0x3FF "),
            ("        m |= 0x1F << 4;\n", "        m |= 0x1F << 4;\n    if (flag(0x52) || flag(0x53))                        // phase 199 : Fonds marins\n"
                                         "        m |= 1 << 9;\n")]
    for a, b in subs:
        if s.count(a) != 1:
            raise SystemExit(f"zone190_193.cpp : {a!r} trouvé {s.count(a)} fois")
        s = s.replace(a, b)
    p.write_text(s, encoding="utf-8")


def rules(base):
    def run(floor):
        r = base(floor)
        if floor == SEASIDE:                             # fin de la Côte : le Centre de contrôle, comme sur GC (Olga : après le bas)
            r = {**r, 0x0201: (0x0002, zone190.warp_rule(SEASIDE)[0])}
        if floor not in FLOORS:
            return r
        boxes = {t: r[BOX] for t in AS_BOX}
        return {**r, **{t: (None, "drop") for t in DROPPED}, **{t: (DOOR, "keep") for t in AS_DOOR},
                TANK: (TANK, "keep"), DOOR: (DOOR, "keep"), KEY: (KEY, "keep"), **boxes,
                POISON: (POISON, zone169.fog_rule), FOG: (FOG, fog)}
    return run


def fog(x):
    n = struct.unpack_from("<i", x, 0x34)[0] & 0xFFF
    struct.pack_into("<i", x, 0x34, FOG_DC.get(n, n))
    zone169.fog_rule(x)


# Phase 469 (doc 616) : gardés en plus dans les quêtes servies seulement (quest452.configure_npcs) ; vide pour l'image.
QUEST_LIVE = {}


def live_only(e):
    """Placements des ennemis : les familles pas encore portées sont retirées."""
    live = {**LIVE, **QUEST_LIVE}
    recs = [e[i:i + 0x48] for i in range(0, len(e) - 0x47, 0x48)]
    types = {struct.unpack_from("<H", x)[0] for x in recs}
    if types - set(live) - set(LATER):
        raise SystemExit(f"Fonds marins : ennemis inattendus {sorted(map(hex, types - set(live) - set(LATER)))}")
    return b"".join(x for x in recs if struct.unpack_from("<H", x)[0] in live)


def zone_set(base):
    def run(S, mapdir, floor, mp, name, enemy, say):
        if floor in FLOORS:
            S = {**S, enemy + "e.dat": live_only(S[enemy + "e.dat"])}
        return base(S, mapdir, floor, mp, name, enemy, say)
    return run


def archive(gc, iso, work, say):
    from convert import gsl                              # noqa: E402
    data = zone175.archive(gc, iso, work, say, ME)
    ents = [e for e in gsl.read(data) if e.name not in (DOOR_DC, GREEN_DC)]             # phase 336 : ses propres portes
    ents += [gsl.GslEntry(zone184.TANK_DC, zone184.tank(gc, work, say))]
    ents += [gsl.GslEntry(n, d) for n, d in doors336.files(gc, work, say).items()]
    out = gsl.write(ents)
    say(f"archive : {GSL_OUT} {len(ents)} fichiers, {len(out)} octets (avec l'aquarium)")
    return out


def models(base):
    def run(gc, iso, work, say):
        out = base(gc, iso, work, say)
        more = {GSL_OUT: archive(gc, iso, work, say), MUSIC_DC: (gc / MUSIC_GC).read_bytes()}
        if set(more) & (set(zone167.EXTRA_FILES) | set(out)):
            raise SystemExit("fichiers des Fonds marins déjà présents")
        zone167.EXTRA_FILES.update(more)
        return out
    return run


def configure(work, gc=None):
    zone197.configure(work, gc)
    zone154.EXTRA_MAPS = zone154.EXTRA_MAPS + [(m[:-3], m) for m in MAPS]
    zone154.LIGHT_ZONES = zone154.LIGHT_ZONES + LIGHTS
    if len(zone154.LIGHT_ZONES) != FIRST + len(MAPS):
        raise SystemExit(f"variantes {FIRST} à {FIRST + len(MAPS) - 1} attendues, {len(zone154.LIGHT_ZONES)} lumières")
    zone154.STILL_SKY.update(MAPS)                       # ciel sans motion (S.NJM absent sur GC)
    floors(work)
    zone190.MAPS.update(FLOORS)
    zone190.READY.update(FLOORS)
    zone190.BOSS_AFTER[LOWER] = OLGA                     # téléporteur de boss du bas : Olga Flow, comme sur GC
    zone190.rules = rules(zone190.rules)
    zone190.zone_set = zone_set(zone190.zone_set)
    zone154.ZONE_WORDS["area_table"].update({"1": "&ext199_area_init", "2": "&ext199_area_release"})
    zone154.INCLUDES.append(EXT / "core.json")
    zone154.INCLUDES.append(EP2 / "ext" / "doors336" / "core.json")    # phase 336 : portes des Fonds marins
    if gc:
        zone154.EXTRA_MODELS = models(zone154.EXTRA_MODELS)


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone199-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
