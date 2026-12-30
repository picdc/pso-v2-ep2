#!/usr/bin/env python3
"""Phase 182 (docs/dc/296-vaisseau.md) : le Vaisseau du GC (Alpha et Beta), dans une quatrième quête qui finit au Gol Dragon.

  python3 -I tools/dc/zone182.py build --cdi CDI --gc-files DIR --gdi DIR [--work DIR]
  python3 -I tools/dc/zone182.py selftest --work DIR

Reprend tools/dc/zone175.py, dont les trois quêtes ne changent pas ; ses fonctions lisent ici les réglages de ce module.
Quatre variantes de carte de plus dans la zone 0x12 (map_space01_00, _01 : Alpha ; map_space02_00, _01 : Beta). Les ennemis
et les objets du Vaisseau existent tous sur le DC, sauf la porte 0x01C0 : leurs fichiers vont dans GSL_SPACE.GSL.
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


zone175 = _load("zone175")
zone174, zone169 = zone175.zone174, _load("zone169")
zone167, zone166, zone164, zone161, zone154, zone152, zone144 = (
    zone175.zone167, zone175.zone166, zone175.zone164, zone175.zone161, zone175.zone154, zone175.zone152, zone175.zone144)

EXT = EP2 / "ext" / "zone182"
ME = zone175.Settings(globals())          # réglages lus par les fonctions de zone175
PLACE = "Vaisseau"
MAPS = ["map_space01_00", "map_space01_01", "map_space02_00", "map_space02_01"]       # variantes 13 à 16
FIRST, LIGHTS = 13, [0x15, 0x15, 0x16, 0x16]
# Mêmes étages que le Temple : Alpha avant Beta, le boss plus bas que les deux
ALPHA = [(f, FIRST + k, m, m + "_00_off") for k, (f, m) in enumerate(zip((0x0A, 0x09), MAPS[:2]))]
BETA = [(f, FIRST + 2 + k, m, m + "_00_off") for k, (f, m) in enumerate(zip((0x11, 0x10), MAPS[2:]))]
DRAGON = zone174.ROUTE
BOSS_FLOOR = DRAGON[0][0]
AREAS = [("Spaceship Alpha", 2), ("Spaceship Beta", 2), ("Gol Dragon", 1)]
SPLIT = zone175.SPLIT
TYPES = {0x43: "Savage Wolf", 0x65: "Pan Arms", 0x80: "Dubchic", 0x81: "Garanz", 0x85: "Dubwitch", 0xA0: "Delsaber",
         0xA1: "Chaos Sorcerer"}
# type, fabrique DC, rangs d'ennemis réservés après lui (tables du DC) : moitiés du Pan Arms, cristaux du Sorcerer
CREATE = [(0x43, 0x8C060C88, 0), (0x65, 0x8C11ADA0, 2), (0x80, 0x8C0CE4C4, 0), (0x81, 0x8C108FD4, 0), (0x85, 0x8C1A0E64, 0),
          (0xA0, 0x8C0BCFC0, 0), (0xA1, 0x8C0C8EE4, 2)]
INSTANCE = {t: 0x500 for t in TYPES}     # ordre de grandeur, pour le seul calcul de la jungle (aucun n'y est)
DOOR, WARP, BOSS_WARP = 0x01C0, zone175.WARP, zone175.BOSS_WARP
FOG, POISON = 0x0018, 0x0160
OBJ_CREATE = [(0x0153, 0x8C141978), (POISON, 0x8C137204), (0x0191, 0x8C255D10), (0x0192, 0x8C2563B4), (0x0193, 0x8C256050),
              (DOOR, "ext175_door_create")]
KEPT = [0x0000, 0x0003, 0x0008, 0x000A, 0x000B, 0x0013, 0x0022, 0x0081, 0x0084, 0x0090, 0x0096, 0x00C3, 0x0101, 0x0153, 0x0161,
        0x0162, 0x0167, 0x0191, 0x0192, 0x0193, DOOR]
WARP_ALPHA, RULES = 3, {FOG: (FOG, zone169.fog_rule), POISON: (POISON, zone169.fog_rule)}
EXITS = 2                                # deux téléporteurs vers la Beta dans chaque parcours de l'Alpha
DROPPED = [0x0229]
QUEST = zone144.Quest(name="zone182", title="Ep.II VR Spaceship",
                      short="Episode II on the DC:\nthe VR Spaceship,\nAlpha and Beta, then\nGol Dragon.",
                      long=("Talk to the guard near\nthe telepipe gate to pick\nan area and a route. The\n"
                            "warp leads to Spaceship\nAlpha (phase 182)."))
ADX = "S_N.adx"                          # musique de quête 7, nom changé le temps de la visite par ext182_area_init

# ---- archive : fichiers du disque DC, d'après les chargeurs appelés par ext182_area_init ----
GSL_OUT, GSL_BASE = "/PSO/GSL_SPACE.GSL", "PSO/GSL_VERSUS01.GSL"
GSL_DROP = {"bm_ene_bm2_moja.bml", "bm_ene_bm3_fly.bml", "bm_ene_grass.bml", "bm_ene_cgrass.bml", "bm_ene_bm1_shark.bml",
            "bm_ene_me3_shinowa.bml", "bm_ene_df2_bringer.bml"}
_C1, _M1, _A1 = "PSO/GSL_CAVE01.GSL", "PSO/GSL_MACHINE01.GSL", "PSO/GSL_ANCIENT01.GSL"
GSL_ADD = {"bm_ene_bm5_wolf.bml": "PSO/GSL_FOREST01.GSL", "bm_ene_dubchik.bml": _M1, "me2_y_me2_z.pvm": _M1,
           "bm_fs_obj_zombie_con.bml": _M1, "bm_ene_re4_sorcerer.bml": _A1, "bm7_s_paa_body.bml": _C1,
           "bm_o_trap_ancient01.bml": _A1, "bm_fs_obj_o_torabasami.bml": _A1, "abeno_fs_obj001_fosuno.bml": _C1,
           "fe_obj_switch.pvm": _C1, "fs_obj_turiten_singo.pvm": _C1, "fs_obj_turiten_singo_r.pvm": _C1,
           "fe_obj_turiten_moto.bml": _C1, "bm_fe_obj_kaifuku_moto.bml": _C1,
           # phase 484 : textures de l'anneau de soin et du piège à mâchoires, chargées à part par le jeu (docs/dc/630)
           "fs_obj_o_torabasami.pvm": _A1, "fe_obj_kaifuku_moto.pvm": _C1, "bm_obj_warpboss.bml": "PSO/GSL_CAVE03.GSL"}
DOOR_SRC, DOOR_DC = "bm_obj_door_space.bml", "zone182_door.bml"
DOOR_NAMES = ["fs_obj_ex_doa02.nj", "fs_obj_ex_doa02.njm"]
GREEN_SRC, GREEN_DC = "obj_door_space_green.GVM", "zone182_green.pvm"

# ---- sons ----
SE_BASE, SE_OUT = "PSO/SE_DUEL01.MLT", "/PSO/SE_SPACE.MLT"
SE_KEEP = set(range(0x23, 0x2B)) | set(range(0x31, 0x39)) | {0x43}      # Garanz et Delsaber, déjà redirigés par le jeu ; effet commun
SE_FIRST = 0x44
SE_WORDS = [
    ("PSO/SE_FOREST1.MLT", {0x8C061D98: 0x20, 0x8C061DA4: 0x21, 0x8C062368: 0x19, 0x8C062714: 0x18, 0x8C062890: 0x18,     # loups
                            0x8C062CA4: 0x18, 0x8C062F9C: 0x18, 0x8C0635E0: 0x18, 0x8C063C1C: 0x20, 0x8C063C28: 0x21,
                            0x8C0641A0: 0x18, 0x8C0644F8: 0x18, 0x8C0646B4: 0x1A, 0x8C0648CC: 0x1B, 0x8C0649E8: 0x1D}),
    ("PSO/SE_ANCIENT1.MLT", {0x8C0C8BBC: 0x15, 0x8C0C8BC4: 0x16, 0x8C0CA0E0: 0x06, 0x8C0CA134: 0x1D, 0x8C0CA338: 0x06,    # Sorcerer
                             0x8C0CA354: 0x1D, 0x8C0CA7A0: 0x12, 0x8C0CA7BC: 0x13, 0x8C0CA878: 0x12, 0x8C0CA894: 0x13,
                             0x8C0CA958: 0x1D, 0x8C0CAFC4: 0x14, 0x8C0CB0EC: 0x1D, 0x8C0CB204: 0x1D, 0x8C0CB2D8: 0x19}),
    ("PSO/SE_MACHINE1.MLT", {0x8C0CED70: 0x05, 0x8C0CED88: 0x01, 0x8C0CED8C: 0x00, 0x8C0CF028: 0x06, 0x8C0CF2D0: 0x06,    # Dubchic
                             0x8C0CF514: 0x07, 0x8C0CF5A4: 0x08, 0x8C0CF944: 0x03, 0x8C0CFD2C: 0x04, 0x8C0D0544: 0x16,
                             0x8C1A167C: 0x16,                                                                          # Dubwitch
                             0x8C1121D8: 0x0E, 0x8C112824: 0x0C}),                                                      # tirs du Garanz
    ("PSO/SE_CAVE1.MLT", {0x8C11BF48: 0x34, 0x8C11BF54: 0x33, 0x8C11CABC: 0x36, 0x8C11CAC8: 0x35, 0x8C11D220: 0x2D,       # Pan Arms
                          0x8C11D22C: 0x2C, 0x8C11D368: 0x2E, 0x8C11D770: 0x32, 0x8C11D7F0: 0x31, 0x8C11D800: 0x30,
                          0x8C1259F8: 0x35, 0x8C125E14: 0x37, 0x8C1263C8: 0x34, 0x8C126694: 0x33, 0x8C127254: 0x30,
                          0x8C128474: 0x35, 0x8C1285D8: 0x35, 0x8C128698: 0x37, 0x8C1288D4: 0x32}),
]
# La mémoire son ne suffit pas : deux échantillons PCM 16 bits et les plus longs, sans boucle, passent en ADPCM à 11 025 Hz
SE_SLIM = {("PSO/SE_ANCIENT1.MLT", 0x06), ("PSO/SE_CAVE1.MLT", 0x37),
           ("PSO/SE_ANCIENT1.MLT", 0x19), ("PSO/SE_ANCIENT1.MLT", 0x15), ("PSO/SE_FOREST1.MLT", 0x1D), ("PSO/SE_FOREST1.MLT", 0x1B),
           ("PSO/SE_FOREST1.MLT", 0x19), ("PSO/SE_MACHINE1.MLT", 0x06),
           *[("PSO/SE_CAVE1.MLT", k) for k in (0x2E, 0x30, 0x31, 0x32, 0x35, 0x36)]}
# banque 4 : débris du piège, plafond, brouillard empoisonné
SE_OBJECTS = [(0x11, None), (0x12, "PSO/SE_ANCIENT1.MLT"), *[(k, None) for k in range(0x13, 0x18)], (0x18, "PSO/SE_CAVE1.MLT"),
              (0x19, None), (0x1A, "PSO/SE_CAVE1.MLT"), (0x1B, "PSO/SE_ANCIENT1.MLT"), (0x1C, "PSO/SE_ANCIENT1.MLT")]
SE_DOOR, SE_DOOR_GC, SE_SET_GC = 0x1D, 0x4AA0B, 15       # SE_SPACE_DOOR de ext/zone175/zone175.cpp


class Fourth(zone167.Second):
    """Réglages de la quatrième quête, le temps d'un appel."""
    KEYS = [(zone164, "ROUTES", lambda: ALPHA + BETA + DRAGON), (zone166, "AREAS", lambda: AREAS), (zone154, "QUEST", lambda: QUEST),
            (zone152, "FLOOR", lambda: ALPHA[0][0]),              # téléporteur de quête en ville
            (zone164, "HANDLERS", lambda: {**zone164.HANDLERS, **{r[0]: zone175.handler for r in ALPHA + BETA}})]


BEFORE, SETTINGS = zone175.Third, Fourth                 # quête d'avant au menu ; la nôtre


def models(base):
    def run(gc, iso, work, say):
        out = base(gc, iso, work, say)
        rom = (zone154.ROOT / "build" / "disc" / "dp_address.dec").read_bytes()
        (work / "gc_data182.cpp").write_text(zone175.se_source(zone175.se_table(rom, ME), 182), encoding="utf-8")
        zone167.EXTRA_FILES.update({GSL_OUT: zone175.archive(gc, iso, work, say, ME), SE_OUT: zone175.sounds(gc, iso, say, ME),
                                    "/PSO/" + ADX.upper(): (gc / ADX).read_bytes()})
        return out
    return run


def configure(work, gc=None):
    zone175.configure(work, gc)
    zone164.route = zone175.route(zone164.route, ME)
    zone154.EXTRA_MAPS = zone154.EXTRA_MAPS + [(m[:-3], m) for m in MAPS]
    zone154.LIGHT_ZONES = zone154.LIGHT_ZONES + LIGHTS
    if len(zone154.LIGHT_ZONES) != FIRST + len(MAPS):
        raise SystemExit(f"variantes {FIRST} à {FIRST + 3} attendues, {len(zone154.LIGHT_ZONES)} lumières")
    zone154.STILL_SKY.update(MAPS)
    zone154.MAP_ARGS.update({m: ("--split-floor", SPLIT) for m in MAPS})
    zone154.TYPES.update(TYPES)
    zone154.INSTANCE.update(INSTANCE)
    zone154.VARIANTS.update({(t, 0): n for t, n in TYPES.items()})
    zone154.OBJ_CREATE = zone154.OBJ_CREATE + OBJ_CREATE
    zone175.enemy_table(work, ME)
    zone154.ZONE_WORDS["area_table"].update({"1": "&ext182_area_init", "2": "&ext182_area_release"})
    zone154.INCLUDES.append(EXT / ("core.json" if gc else "repli.json"))
    if gc:
        p = work / "data182.json"
        p.write_text(json.dumps({"name": "zone182-data", "comment": "généré par tools/dc/zone182.py", "base": "8CF80000",
                                 "limit": "8CFFFC00", "stub_at": "8C296D00", "sources": [str(work / "gc_data182.cpp")]}) + "\n")
        zone154.INCLUDES.append(p)
        zone154.QUEST_FILES = zone175.quest_files(zone154.QUEST_FILES, ME)
        zone154.QUEST_CHECK = zone175.check_quest(zone154.QUEST_CHECK, ME)
        zone154.EXTRA_MODELS = models(zone154.EXTRA_MODELS)


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone182-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
