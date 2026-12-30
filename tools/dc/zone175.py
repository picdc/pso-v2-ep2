#!/usr/bin/env python3
"""Phase 175 (docs/dc/291-temple.md) : le Temple du GC (Alpha et Beta), dans une troisième quête qui finit au Barba Ray.

  python3 -I tools/dc/zone175.py build --cdi CDI --gc-files DIR --gdi DIR [--work DIR]
  python3 -I tools/dc/zone175.py selftest --work DIR

Reprend tools/dc/zone174.py, dont les deux quêtes ne changent pas. Quatre variantes de carte de plus dans la zone 0x12
(map_ruins01_00, _01 : Alpha ; map_ruins02_00, _01 : Beta). Les ennemis et les objets du Temple existent tous sur le DC,
sauf la porte à quatre lampes : leurs fichiers, repris des archives du disque DC, vont dans GSL_TEMPLE.GSL.
"""
import importlib.util
import json
import pathlib
import re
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


zone174 = _load("zone174")
zone173, zone168 = zone174.zone173, zone174.zone168
zone167, zone164, zone161, zone154, zone152, zone144 = (
    zone174.zone167, zone174.zone164, zone174.zone161, zone174.zone154, zone174.zone152, zone174.zone144)
zone166, enemy154b = zone167.zone166, zone167.enemy154b

class Settings:
    """Les variables d'un module, lues comme des attributs (z.ALPHA)."""
    def __init__(self, names):
        self._names = names

    def __getattr__(self, name):
        return self._names[name]


ME = Settings(globals())                 # réglages par défaut des fonctions ; zone182 (Vaisseau) passe les siens
EXT = EP2 / "ext" / "zone175"
PLACE = "Temple"
MAPS = ["map_ruins01_00", "map_ruins01_01", "map_ruins02_00", "map_ruins02_01"]       # variantes 9 à 12
FIRST, LIGHTS = 9, [0x13, 0x13, 0x14, 0x14]
# Alpha avant Beta : d'un étage à un étage plus bas, le jeu prend le départ du retour (area_transition_get_kind)
ALPHA = [(f, FIRST + k, m, m + "_00_off") for k, (f, m) in enumerate(zip((0x0A, 0x09), MAPS[:2]))]
BETA = [(f, FIRST + 2 + k, m, m + "_00_off") for k, (f, m) in enumerate(zip((0x11, 0x10), MAPS[2:]))]
BARBA = zone173.ROUTE
BOSS_FLOOR = BARBA[0][0]
AREAS = [("Temple Alpha", 2), ("Temple Beta", 2), ("Barba Ray", 1)]
SPLIT = "120,-1,70"                      # sols : triangles de 311 unités sur GC, jetés par le DC près de la caméra
TYPES = {0x40: "Hildebear", 0x41: "Rag Rappy", 0x42: "Monest", 0x60: "Grass Assassin", 0x61: "Poison Lily",
         0xA5: "Dark Belra", 0xA6: "Dimenian"}
# type, fabrique DC, rangs d'ennemis réservés après lui (tables du DC) : les Mothmants du nid
CREATE = [(0x40, 0x8C038A7C, 0), (0x41, 0x8C05041C, 0), (0x42, 0x8C057F5C, 30), (0x60, 0x8C04D054, 0),
          (0x61, 0x8C05CCD0, 0), (0xA5, 0x8C0D1940, 0), (0xA6, 0x8C0E68F4, 0)]
INSTANCE = {t: 0x500 for t in TYPES}     # ordre de grandeur, pour le seul calcul de la jungle (aucun n'y est)
DOOR, WARP, BOSS_WARP = 0x01AB, 0x0002, 0x0019
OBJ_CREATE = [(BOSS_WARP, "ext175_warpboss_create"), (0x0081, 0x8C081DD4), (0x00C3, 0x8C129FA0), (DOOR, "ext175_door_create")]
KEPT = [0x0000, 0x0003, 0x0008, 0x000A, 0x000D, 0x0013, 0x0022, 0x0025, 0x0027, 0x0081, 0x0084, 0x0090, 0x0096, 0x00C0, 0x00C3,
        0x0161, 0x0162, 0x0167, 0x01A0, 0x01A4, 0x01A7, 0x01A9, 0x01AA, DOOR]
WARP_ALPHA, RULES = 1, {}                # param4 du GC vers Alpha (Beta : le suivant) ; règles de plus
EXITS = 1                                # téléporteurs vers la Beta dans un parcours de l'Alpha
DROPPED = [0x0229]                       # capsule : sans le script de zone du GC, elle ne fait rien (phase 169)
QUEST = zone144.Quest(name="zone175", title="Ep.II VR Temple",
                      short="Episode II on the DC:\nthe VR Temple, Alpha\nand Beta, then\nBarba Ray.",
                      long=("Talk to the guard near\nthe telepipe gate to pick\nan area and a route. The\n"
                            "warp leads to the\nTemple Alpha (phase 175)."))
MUSIC, ADX = 7, "R_N.adx"                # musique de quête 7 -> r_n.adx (ext/zone175/core.json)

# ---- archive : fichiers du disque DC, d'après les chargeurs appelés par ext175_area_init ----
GSL_OUT, GSL_BASE = "/PSO/GSL_TEMPLE.GSL", "PSO/GSL_VERSUS02.GSL"
GSL_DROP = {"bm_ene_bm1_shark.bml", "bm_ene_gyaranzo.bml", "bm_ene_me3_shinowa.bml", "bm_ene_df1_saver.bml",
            "bm_ene_df2_bringer.bml"}
GSL_ADD = {"bm_ene_lappy.bml": "PSO/GSL_FOREST02.GSL", "re3_b_lappy_base_ao.pvm": "PSO/GSL_FOREST02.GSL",
           "bm_ene_re2_flower.bml": "PSO/GSL_CAVE01.GSL", "bm_ene_df3_dimedian.bml": "PSO/GSL_ANCIENT01.GSL",
           "bm_ene_re7_berura.bml": "PSO/GSL_ANCIENT01.GSL", "abeno_fs_obj001_fosuno.bml": "PSO/GSL_CAVE01.GSL",
           "fe_obj_switch.pvm": "PSO/GSL_CAVE01.GSL", "fs_obj_turiten_singo.pvm": "PSO/GSL_CAVE01.GSL",
           "fs_obj_turiten_singo_r.pvm": "PSO/GSL_CAVE01.GSL",
           "fe_obj_turiten_moto.bml": "PSO/GSL_CAVE01.GSL", "bm_fs_obj_o_torabasami.bml": "PSO/GSL_ANCIENT01.GSL",
           "bm_fe_obj_kaifuku_moto.bml": "PSO/GSL_CAVE01.GSL",
           # phase 484 : textures de l'anneau de soin et du piège à mâchoires, chargées à part par le jeu (docs/dc/630)
           "fs_obj_o_torabasami.pvm": "PSO/GSL_ANCIENT01.GSL", "fe_obj_kaifuku_moto.pvm": "PSO/GSL_CAVE01.GSL",
           "bm_obj_warpboss.bml": "PSO/GSL_CAVE03.GSL"}
DOOR_SRC, DOOR_DC = "bm_obj_door_ruins.bml", "zone175_door.bml"
DOOR_NAMES = ["obj_o_vs2door02l.nj", "obj_o_vs2door02l.njm"]
GREEN_SRC, GREEN_DC = "obj_door_ruins_green.GVM", "zone175_green.pvm"
BP_SRC, BP_OUT = "BattleParamEntry_lab.dat", "/PSO/ZONE175_BP.DAT"

# ---- sons ----
SE_BASE, SE_OUT = "PSO/SE_DUEL02.MLT", "/PSO/SE_TEMPLE.MLT"
SE_KEEP = set(range(0x20)) | {0x43}      # banque 3 de la zone 0x11 : Hildebear, Mothmants, Grass Assassin ; effet commun
SE_FIRST = 0x44
SE_SLIM = ()                             # (banque DC, numéro) à alléger : rien ici, la mémoire son suffit
# (banque DC d'origine, {littéral du code DC : numéro}) ; tous les littéraux 0x300xx de ces classes
SE_WORDS = [
    ("PSO/SE_FOREST2.MLT", {0x8C0506DC: 0x33, 0x8C050C04: 0x0B, 0x8C050FF0: 0x12, 0x8C051000: 0x11, 0x8C051164: 0x12,     # Rag Rappy
                            0x8C05144C: 0x0D, 0x8C0515C8: 0x0F, 0x8C051788: 0x13, 0x8C05179C: 0x10, 0x8C051B04: 0x0C}),
    ("PSO/SE_CAVE1.MLT", {0x8C05DBB0: 0x0E, 0x8C05DDC4: 0x14, 0x8C05DF6C: 0x0F, 0x8C05E0C0: 0x13, 0x8C05E270: 0x12,       # Poison Lily
                          0x8C05E3D8: 0x15, 0x8C05E674: 0x11, 0x8C05E6A4: 0x10}),
    ("PSO/SE_ANCIENT1.MLT", {0x8C0E6E38: 0x37, 0x8C0E6E8C: 0x3B, 0x8C0E6E94: 0x3C, 0x8C0E6EC0: 0x3F, 0x8C0E6EF0: 0x3E,    # Dimenian
                             0x8C0E6F20: 0x3D, 0x8C0E6F50: 0x40,
                             0x8C0D2974: 0x1E, 0x8C0D2E38: 0x1F, 0x8C0D31D8: 0x20, 0x8C0D3450: 0x21, 0x8C0D380C: 0x1F,    # Dark Belra
                             0x8C0D38A8: 0x22, 0x8C0D3BD0: 0x1E, 0x8C0D3DE4: 0x26, 0x8C0D3F58: 0x25}),
]
SE_OBJECTS = [(0x16, None), (0x17, None), (0x18, "PSO/SE_CAVE1.MLT"), (0x19, None), (0x1A, "PSO/SE_CAVE1.MLT")]   # banque 4 : plafond
SE_DOOR, SE_DOOR_GC, SE_SET_GC = 0x1B, 0x4BF0B, 14       # SE_DOOR de zone175.cpp


def se_ids(z=None):
    """(fichier, numéro d'origine) -> numéro dans la banque 3 du Temple, dans l'ordre."""
    z = z or ME
    out = {}
    for f, words in z.SE_WORDS:
        for k in sorted(set(words.values())):
            out[f, k] = z.SE_FIRST + len(out)
    return out


def se_table(rom, z=None):
    """Mots à changer dans le code du jeu ; l'ancienne valeur est relue dans l'image."""
    z = z or ME
    ids, rows = se_ids(z), []
    for f, words in z.SE_WORDS:
        for at, k in words.items():
            old, = struct.unpack_from("<I", rom, at - zone154.LOAD)
            if old != 0x30000 | k:
                raise SystemExit(f"son : {at:08X} contient {old:#x}, attendu {0x30000 | k:#x}")
            rows.append((at, old, 0x30000 | ids[f, k]))
    return rows


def se_source(rows, phase=175):
    return (f"// Généré par tools/dc/zone{phase}.py : numéros de sons du code DC, anciens et nouveaux. Ne pas versionner.\n"
            "extern \"C\" {\nstruct SeWord175 { unsigned long at, old, now; };\nextern const SeWord175 "
            f"ext{phase}_se_words[];\nconst SeWord175 ext{phase}_se_words[{len(rows) + 1}] = {{\n"
            + "".join(f"    {{ 0x{a:08X}, {o:#x}, {n:#x} }},\n" for a, o, n in rows) + "    { 0, 0, 0 }\n};\n}\n")


def sounds(gc, iso, say, z=None):
    z = z or ME
    from convert import aica, mlt, musyx, sebank         # noqa: E402
    m, src = mlt.parse(iso.read_file(z.SE_BASE)), {}
    tpl = mlt.find_template(m, pitch=zone154.SE_PITCH)[2]

    def copy(S, f, bank, k):
        if f not in src:
            src[f] = mlt.parse(iso.read_file(f))
        F = src[f].bank(bank).sosb
        e = F.entries[k]
        if e.chunk is None:
            raise SystemExit(f"{f} : banque {bank}, entrée {k:#x} sans échantillon")
        n, data = mlt.Sosp(bytes(e.raw)), F.chunks[e.chunk]
        if (f, k) in z.SE_SLIM:                          # allégé : ADPCM à 11 025 Hz au plus, silence de fin coupé
            pcm, rate = F.decode(k)
            pcm = aica.resample(pcm[:max(aica.active_length(pcm, 256), 1)], rate, tpl.rate)[:0xFFFF]
            n = mlt.make_sosp(e, 2, len(pcm), rate_reg=tpl.pitch)
            data = aica.adpcm_encode(pcm)
            data += b"\x80" * (-len(data) % 32)
        same = [i for i, c in enumerate(S.chunks) if bytes(c) == bytes(data)]
        n.chunk = same[0] if same else len(S.chunks)
        if not same:
            S.chunks.append(data)
        S.entries.append(n)
        return len(S.entries) - 1

    S = m.bank(3).sosb
    if len(S.entries) != z.SE_FIRST:
        raise SystemExit(f"{z.SE_BASE} : banque 3 de {len(S.entries)} entrées")
    sil = aica.adpcm_encode([0] * zone154.SILENT)
    chunks, entries, old = [sil + b"\x80" * (-len(sil) % 4)], [], S.chunks
    moved = {}                                           # un échantillon partagé le reste
    for i, e in enumerate(S.entries):
        if i in z.SE_KEEP and e.chunk is not None:
            k = mlt.Sosp(bytes(e.raw))
            if e.chunk not in moved:
                moved[e.chunk] = len(chunks)
                chunks.append(old[e.chunk])
            k.chunk = moved[e.chunk]
        else:
            k = mlt.make_sosp(tpl, 2, zone154.SILENT)
            k.chunk = 0
        entries.append(k)
    S.entries, S.chunks = entries, chunks
    for (f, k), want in se_ids(z).items():
        if copy(S, f, 3, k) != want:
            raise SystemExit(f"sons du {z.PLACE} : numéro inattendu")
    T = m.bank(4).sosb
    while len(T.entries) < z.SE_OBJECTS[0][0]:
        mlt.add_sample(T, tpl, [0] * zone154.SILENT)
    for k, f in z.SE_OBJECTS:
        if (copy(T, f, 4, k) if f else mlt.add_sample(T, tpl, [0] * zone154.SILENT)) != k:
            raise SystemExit(f"sons des objets du {z.PLACE} : numéro inattendu")
    groups, gt = musyx.read_sound_bin((gc / "sound.bin").read_bytes()), musyx.GameTables((gc / "PsoV3.dol").read_bytes())
    if gt.area_set[z.LIGHTS[0]] != z.SE_SET_GC:
        raise SystemExit(f"PsoV3.dol : {z.PLACE} -> jeu de sons {gt.area_set[z.LIGHTS[0]]}")
    pcm, rate, _ = sebank.gc_sfx_pcm(groups, gt.sfx_id(z.SE_DOOR_GC, z.SE_SET_GC))
    pcm = aica.resample(pcm, rate, tpl.rate)
    if mlt.add_sample(T, tpl, pcm[:min(max(aica.active_length(pcm, 256), 1), 0xFFFF)]) != z.SE_DOOR:
        raise SystemExit("son de la porte : numéro inattendu")
    out = mlt.build(m)
    back = mlt.parse(out)
    end = mlt.aica_end(back)
    say(f"sons : {z.SE_OUT} : banque 3 {len(back.bank(3).sosb.entries)} entrées, banque 4 {len(back.bank(4).sosb.entries)} ; "
        f"fin AICA {end:#x} (limite {zone154.AICA_LIMIT:#x})")
    if end > zone154.AICA_LIMIT or mlt.build(back) != out:
        raise SystemExit(f"sons du {z.PLACE} : trop de RAM son, ou relecture différente")
    return out


def door_files(gc, work, say, z=None):
    """Porte : modèle et animation, et sa deuxième texture (lampes allumées)."""
    z = z or ME
    from convert import bml                              # noqa: E402
    tmp = work / ("conv_" + z.DOOR_DC)
    zone152.cli("conv", gc / z.DOOR_SRC, tmp, "--log", str(tmp) + ".log.json")
    arc = bml.read(tmp.read_bytes(), False)
    for e in arc.entries:
        if e.name.endswith(".gj"):
            e.name = e.name[:-3] + ".nj"
    if [e.name for e in arc.entries] != z.DOOR_NAMES:
        raise SystemExit(f"{z.DOOR_SRC} : entrées {[e.name for e in arc.entries]}")
    tex = work / z.GREEN_DC
    zone152.cli("conv", gc / z.GREEN_SRC, tex, "--log", str(tex) + ".log.json")
    data, green = bml.write(arc, False), tex.read_bytes()
    n, g = (struct.unpack_from("<H", t, 10)[0] for t in (arc.entries[0].texture(), green))
    if n != g or green[:4] != b"PVMH":
        raise SystemExit(f"porte : {n} textures et {g} dans {z.GREEN_SRC}")
    say(f"porte : {z.DOOR_DC} {len(data)} octets, {z.GREEN_DC} {len(green)} octets, {n} texture(s) chacun")
    return {z.DOOR_DC: data, z.GREEN_DC: green}


def archive(gc, iso, work, say, z=None):
    z = z or ME
    from convert import gsl                              # noqa: E402
    src = {}

    def read(p):
        if p not in src:
            src[p] = gsl.read(iso.read_file(p))
        return src[p]
    ents = [e for e in read(z.GSL_BASE) if e.name.lower() not in z.GSL_DROP]
    if len(read(z.GSL_BASE)) - len(ents) != len(z.GSL_DROP):
        raise SystemExit(f"{z.GSL_BASE} : fichiers d'ennemis inattendus")
    for n, p in z.GSL_ADD.items():
        ents.append(next(e for e in read(p) if e.name.lower() == n))
    ents += [gsl.GslEntry(n, d) for n, d in door_files(gc, work, say, z).items()]
    data, files = gsl.write(ents), [(e.name, e.payload()) for e in ents]
    if [(e.name, e.payload()) for e in gsl.read(data)] != files:
        raise SystemExit(f"{z.GSL_OUT} : relecture différente")
    say(f"archive : {z.GSL_OUT} {len(files)} fichiers, {len(data)} octets")
    return data


def objects_rules(floor, z=None):
    """Règles des objets d'une carte : les téléporteurs mènent à la carte voisine du même parcours."""
    z = z or ME
    k = next(i for i, pair in enumerate(zip(z.ALPHA, z.BETA)) if floor in (pair[0][0], pair[1][0]))
    # param4 du GC : 0 ville ; Alpha, Beta : 1, 2 au Temple, 3, 4 au Vaisseau
    to = {0: 0, z.WARP_ALPHA: z.ALPHA[k][0], z.WARP_ALPHA + 1: z.BETA[k][0]}

    def warp(x):
        struct.pack_into("<i", x, 0x34, to[struct.unpack_from("<i", x, 0x34)[0]])

    def boss(x):
        struct.pack_into("<i", x, 0x34, z.BOSS_FLOOR)      # param5, l'interrupteur qui l'ouvre, ne change pas
    return {**{t: (t, "keep") for t in z.KEPT}, z.WARP: (z.WARP, warp), z.BOSS_WARP: (z.BOSS_WARP, boss), **z.RULES,
            **{t: (None, "drop") for t in z.DROPPED}}


def convert(o, floor, z=None):
    """Objets d'une carte du Temple, avec ses règles ; tout type inconnu est une erreur."""
    z = z or ME
    rules, old = objects_rules(floor, z), zone152.OBJECTS
    new = {struct.unpack_from("<H", o, i)[0] for i in range(0, len(o) - 0x43, 0x44)} - set(rules)
    if new:
        raise SystemExit(f"objets inattendus : {sorted(map(hex, new))}")
    zone152.OBJECTS = rules
    try:
        return zone152.convert_sets(o, b"")[0]
    finally:
        zone152.OBJECTS = old


def end_warp(objs, floor, z=None):
    """(salle, position) du téléporteur de fin : vers la Beta, ou vers le boss."""
    z = z or ME
    alpha = {a[0]: b[0] for a, b in zip(z.ALPHA, z.BETA)}
    want = (z.WARP, alpha[floor]) if floor in alpha else (z.BOSS_WARP, z.BOSS_FLOOR)
    hit = [x for x in objs if (struct.unpack_from("<H", x)[0], struct.unpack_from("<i", x, 0x34)[0]) == want]
    if len(hit) != (z.EXITS if floor in alpha else 1):
        raise SystemExit(f"étage {floor:#x} : {len(hit)} téléporteurs de fin")
    return struct.unpack_from("<H", hit[0], 0xC)[0], struct.unpack_from("<3f", hit[0], 0x10)


def back_starts(objs):
    """Copies des départs d'arrivée (genre 0, param4) en départs de retour (genre 1)."""
    out = []
    for x in objs:
        if struct.unpack_from("<H", x)[0] == 0 and struct.unpack_from("<i", x, 0x34)[0] == 0:
            y = bytearray(x)
            struct.pack_into("<i", y, 0x34, 1)
            out.append(bytes(y))
    if len(out) != 4:
        raise SystemExit(f"{len(out)} départs dans l'arène")
    return out


def route(base, z=None):
    z = z or ME

    def run(S, mapdir, k, say):
        r = zone164.ROUTES[k]
        if r not in z.ALPHA + z.BETA:
            objs, enes, evt, trigger = base(S, mapdir, k, say)
            if zone164.ROUTES[:1] == z.ALPHA[:1]:      # l'étage du boss est plus bas que la Beta : départs du retour aussi
                objs = objs + back_starts(objs)
            return objs, enes, evt, trigger
        floor, _var, mp, name = r
        o, e, evt = S[name + "o.dat"], S[name + "e.dat"], S[name + ".evt"]
        objs = convert(o, floor, z)
        enes, cnt, _shape = zone154.convert_enemies(e)
        enes = zone164.to_floor(enes, floor)
        objs, trigger, snapped, high, nofloor = enemy154b.settle(zone144, mapdir, mp.upper(), objs, enes, [end_warp(objs, floor, z)])
        per = {t: sum(v for (u, _p), v in cnt.items() if u == t) for t in sorted({u for u, _p in cnt})}
        say(f"{z.PLACE}, étage {floor:#x} ({name}) : {len(o) // 0x44} objets GC -> {len(objs)}, {len(enes)} ennemis ("
            + ", ".join(f"{z.TYPES[t]} {v}" for t, v in per.items()) + f"), {len(zone152.evt_check(evt))} événements, fin {trigger} ; "
            f"posés au sol {len(snapped)}, en l'air {len(high)}, sans sol retirés {[n[:2] for n in nofloor]}")
        return objs, enes, evt, trigger
    return run


def handler(a, _trigger):
    """Arrivée dans le Temple : sa musique ; ses téléporteurs mènent plus loin, la réussite attend la fin du Barba Ray."""
    a.op("create_bgmctrl")
    a.op("enable_bgmctrl", MUSIC)
    a.regs(10, zone152.DROP_AREA)
    a.op("ba_set_box_drop_area", 10)
    a.op("ret")


class Third(zone167.Second):
    """Réglages de la troisième quête, le temps d'un appel."""
    KEYS = [(zone164, "ROUTES", lambda: ALPHA + BETA + BARBA), (zone166, "AREAS", lambda: AREAS), (zone154, "QUEST", lambda: QUEST),
            (zone152, "FLOOR", lambda: ALPHA[0][0]),              # téléporteur de quête en ville
            (zone164, "HANDLERS", lambda: {**zone164.HANDLERS, **{r[0]: handler for r in ALPHA + BETA}})]


BEFORE, SETTINGS = zone167.Second, Third                 # quête d'avant au menu ; la nôtre


def quest_files(base, z=None):
    z = z or ME

    def run(S, iso, rom, mapdir, say):
        add, rep = base(S, iso, rom, mapdir, say)
        with z.BEFORE():                 # au menu, juste après la quête précédente
            menu = {p: zone167.append_menu(b, z.QUEST) for p, b in rep.items()}
        real = zone144.patch_menu
        with z.SETTINGS():
            zone144.patch_menu = lambda b, q: (b, -1)
            try:
                more, _ = zone164.quest_files(S, zone167.Patched(iso, rep), rom, mapdir, say)
            finally:
                zone144.patch_menu = real
        if set(more) & set(add):
            raise SystemExit("deux quêtes ont un fichier en commun")
        say(f"menu de la guilde : {z.QUEST.name} au rang {sorted({k for _b, k in menu.values()})}")
        add.update(more)
        return add, {p: b for p, (b, _k) in menu.items()}
    return run


def check_quest(base, z=None):
    z = z or ME

    def run(iso, rom, S, say):
        ok = base(iso, rom, S, say)
        with z.SETTINGS():
            return ok & zone164.check_quest(iso, rom, S, say)
    return run


def models(base):
    def run(gc, iso, work, say):
        out = base(gc, iso, work, say)
        rom = (zone154.ROOT / "build" / "disc" / "dp_address.dec").read_bytes()
        (work / "gc_data175.cpp").write_text(se_source(se_table(rom)), encoding="utf-8")
        zone167.EXTRA_FILES.update({GSL_OUT: archive(gc, iso, work, say), SE_OUT: sounds(gc, iso, say),
                                    BP_OUT: (gc / BP_SRC).read_bytes(), "/PSO/" + ADX.upper(): (gc / ADX).read_bytes()})
        return out
    return run


def enemy_table(work, z=None):
    """Les ennemis du Temple à la fin de la table commune : fabriques DC, déjà dans l'image du jeu."""
    z = z or ME
    p = work / "zone154_tables.cpp"
    s, end = p.read_text(encoding="utf-8"), "    { 0xFFFF, 0, 250000.0f, 0 },\n"
    s, n = re.subn(r"ext154_enemy_create\[ENE_TEMPLE \+ (\d+)\]",
                   lambda m: f"ext154_enemy_create[ENE_TEMPLE + {int(m[1]) + len(z.CREATE)}]", s)
    if n != 1 or s.count(end) != 1:
        raise SystemExit("zone154_tables.cpp : table des ennemis inattendue")
    s = s.replace(end, "".join(f"    {{ {t:#x}, 0x{f:08X}, 250000.0f, {k} }},\n" for t, f, k in z.CREATE) + end)
    p.write_text(s, encoding="utf-8")
    zone154.CREATE = zone154.CREATE + z.CREATE


def configure(work, gc=None):
    zone174.configure(work, gc)
    zone164.route = route(zone164.route)
    zone154.EXTRA_MAPS = zone154.EXTRA_MAPS + [(m[:-3], m) for m in MAPS]
    zone154.LIGHT_ZONES = zone154.LIGHT_ZONES + LIGHTS
    if len(zone154.LIGHT_ZONES) != FIRST + len(MAPS):
        raise SystemExit(f"variantes {FIRST} à {FIRST + 3} attendues, {len(zone154.LIGHT_ZONES)} lumières")
    zone154.NO_SKY.update(MAPS[:2])
    zone154.STILL_SKY.update(MAPS[2:])
    zone154.MAP_ARGS.update({m: ("--split-floor", SPLIT) for m in MAPS})
    zone154.TYPES.update(TYPES)
    zone154.INSTANCE.update(INSTANCE)
    zone154.VARIANTS.update({(t, 0): n for t, n in TYPES.items()})
    zone154.OBJ_CREATE = zone154.OBJ_CREATE + OBJ_CREATE
    enemy_table(work)
    zone154.ZONE_WORDS["area_table"].update({"1": "&ext175_area_init", "2": "&ext175_area_release"})
    zone154.INCLUDES.append(EXT / ("core.json" if gc else "repli.json"))
    if gc:
        p = work / "data175.json"
        p.write_text(json.dumps({"name": "zone175-data", "comment": "généré par tools/dc/zone175.py", "base": "8CF80000",
                                 "limit": "8CFFFC00", "stub_at": "8C296D00", "sources": [str(work / "gc_data175.cpp")]}) + "\n")
        zone154.INCLUDES.append(p)
        zone154.QUEST_FILES = quest_files(zone154.QUEST_FILES)
        zone154.QUEST_CHECK = check_quest(zone154.QUEST_CHECK)
        zone154.EXTRA_MODELS = models(zone154.EXTRA_MODELS)


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone175-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
