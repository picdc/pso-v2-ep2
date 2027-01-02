#!/usr/bin/env python3
"""Phase 154, intégration (docs/dc/256-ennemis-ep2-2.md) : la Montagne (zone 0x12, phase 152) avec ses 69 vrais
ennemis de l'épisode II, lots A (ext/enemy154a : Ul / Zol Gibbon 0xD7, Gibbles 0xD8) et B (ext/enemy154b :
Merillia / Meriltas 0xD5, Gee 0xD9, Sinow Berill / Spigell 0xD4) liés ensemble. Plus de Dolmolm dans cette zone.

  selftest : code seul, sans données des disques : copie de ext/zone152/zone152.cpp sans le Dolmolm + lumière du
             Temple (light_dc.cpp) + fiches DC des deux lots (bp_dc.cpp) + ext/zone154/core.json (table commune,
             les deux lots) ; tools/dc/relocate.py sur une copie de ext/zone152/zones.json dont l'entrée 18 des
             tables d'ennemis vise ext154_enemy_create / ext154_enemy_assets ; tables relues contre l'image ;
             fonctions de zone sous qemu-sh4 contre le relink A.
  build    : essais qemu-sh4 des deux lots (enemy154a.py, enemy154b.py, importés), puis :
    1. carte : comme tools/dc/zone152.py (map_jungle04_00, tampon d.rel 0xE0000) ;
    2. modèles : les 5 BML GC de gsl_jungle04.gsl convertis comme dans chaque lot -> /PSO/ZONE154A_GIBON.BML,
       ZONE154A_GIBB.BML, ZONE154B_MERIL.BML, ZONE154B_GEE.BML, ZONE154B_BERIL.BML ;
    3. combat : BattleParamEntry_lab.dat -> gc_bp154a.cpp (ext154a_bp_table) et gc_bp154b.cpp (ext154b_bp_table) ;
    4. sons : une MLT commune /PSO/SE_JUNGLE.MLT = SE_DUEL02.MLT (Temple) dont la banque 3 est refaite :
       entrées 0x00..0x42 (ennemis de l'épisode I, absents) -> un échantillon muet partagé ; 0x43 (effet commun
       des ennemis, remap_enemy_effect_se) gardée ; 0x44..0x4F muettes ; lot A en 0x50..0x5F, lot B en
       0x60..0x6F (sons GC du jeu 12, 11 025 Hz, entrée modèle de SE_DUEL02) ; banques 0, 1, 2, 4, 5 identiques.
       Fin AICA contrôlée sous 0x1EBEC0, début du plus bas des 5 anneaux de flux ADX (mwSndOpenPort : 0x200000 -
       (16 - n) × 0x4040, n = 15..11 ; mesuré dans les 23 vidages) ;
    5. code : copie de zone152.cpp sans le Dolmolm + lumière GC + deux tables de combat GC + ext/zone154/core.json ;
       relocate.py, tables relues, qemu-sh4 ;
    6. quête « zone154 » (mécanique de zone152.py) : objets et événements de la phase 152 inchangés ; les 69
       ennemis du jeu hors ligne map_jungle04_00_00_off à leur vrai type, paramètres GC gardés (param1..7,
       enfants) ; posés au sol à moins de 10, sauf les Gee (hauteur GC, ils volent) ;
    7. GDI (tools/dc/gdi_build.py), relu ; quête et .dat relus (69 ennemis comparés au jeu GC) ; budget (tas, VRAM,
       RAM son, extension) contre docs/11-etude-ram.md.

  python3 -I tools/dc/zone154.py selftest --work DIR
  python3 -I tools/dc/zone154.py build --cdi IN_EP.cdi --gc-files GC_FILES_DIR --gdi DIR [--work DIR]
Les sorties contiennent les deux jeux : hors du dépôt.
"""
import collections
import argparse
from concurrent import futures
import hashlib
import importlib.util
import json
import os
import pathlib
import shutil
import struct
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
ROOT = (EP2 / "decomp").resolve()
EXT = EP2 / "ext" / "zone154"
LOAD = 0x8C010000


def _load(name):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


zone152 = _load("zone152")
enemy154a = _load("enemy154a")
enemy154b = _load("enemy154b")
zone144, cdi_iso, gdi_build, relocate = zone152.zone144, zone152.cdi_iso, zone152.gdi_build, zone152.relocate

FLOOR = zone152.FLOOR
TYPES = {0xD4: "Sinow Berill / Spigell", 0xD5: "Merillia / Meriltas", 0xD7: "Ul / Zol Gibbon", 0xD8: "Gibbles",
         0xD9: "Gee"}
VARIANTS = {(0xD4, 0): "Sinow Berill", (0xD4, 1): "Sinow Spigell", (0xD5, 0): "Merillia", (0xD5, 1): "Meriltas",
            (0xD7, 0): "Ul Gibbon", (0xD7, 1): "Zol Gibbon", (0xD7, 2): "Zol Gibbon (2)", (0xD8, 0): "Gibbles", (0xD9, 0): "Gee"}
WANT = {0xD7: 52, 0xD5: 10, 0xD9: 4, 0xD4: 2, 0xD8: 1}           # docs/dc/255 §3 (jeu GC hors ligne)
FLYING = enemy154b.FLYING                                          # {0xD9} : hauteur GC gardée
CREATE = [(0xD4, "ext154b_berill_create", 4), (0xD5, "ext154b_merillia_create", 0),
          (0xD7, "ext154a_gibbon_create", 0), (0xD8, "ext154a_gibbles_create", 0), (0xD9, "ext154b_gee_create", 0)]
ASSETS = ["ext154b_berill", "ext154b_merillia", "ext154a_gibbon", "ext154a_gibbles", "ext154b_gee"]

# Sons : banque 3 de SE_DUEL02.MLT (68 entrées) refaite (docs/dc/256 §5)
SE_BANK, SE_SET, SE_PITCH = 3, 12, 0x7000
SE_TEMPLE = 0x44                     # entrées de la banque 3 du Temple
SE_KEEP = {0x43}                     # remap_enemy_effect_se (8C259BC8) : 0x30043 en zones 0x10, 0x11 (et 0x12, zones148)
SE_A, SE_B, SE_END = 0x50, 0x60, 0x70
SILENT = 32                          # échantillons de l'échantillon muet partagé
STREAM_RINGS = [0x200000 - (16 - n) * 0x4040 for n in (11, 12, 13, 14, 15)]   # 0x1EBEC0 .. 0x1FBFC0, 0x4000 chacun
AICA_LIMIT = STREAM_RINGS[0]         # 0x1EBEC0
SE_A_FULL_END, SE_B_END = 0x1FECA0, 0x1F9D60     # fins AICA des démos des lots (docs/dc/256a, 256b), mesurées

QUEST = zone144.Quest(name="zone154", title="Ep.II foes of zone 0x12",
                      short="Episode II on the DC:\nthe GameCube Mountain\nwith its real foes.",
                      long=("Take the warp near the\ntelepipe gate: Gibbons,\nGibbles, Merillia, Gee\n"
                            "and Sinow Berill of the\nMountain (phase 154)."))
# objets de jeu par instance (docs/dc/256a §5, 256b §7), octets sans en-tête de bloc
INSTANCE = {0xD7: 0x520 + 0xE4 + 2 * 0x2C, 0xD8: 0x410 + 0x24 + 0xE4 + 2 * 0x2C, 0xD5: 0x400 + 0x24,
            0xD9: 0x4AC + 0x2C, 0xD4: 0x468 + 0x2C}
OBJ_HEAP_FREE_MIN = 213960           # docs/11 §2.2 : obj_heap libre le plus bas des vidages (Caves 1)


# Réglages d'une phase qui corrige cette image (tools/dc/zone161.py) ; vides : l'image de la phase 154
CORE = EXT / "core.json"             # manifeste des tables et des lots
INCLUDES = []                        # autres manifestes à lier
MANIFEST_EDITS = []                  # fonctions(work, manifestes) -> manifestes, appliquées en liant (phase 271)
EDITS = []                           # autres mots à changer (format de ext/zone152/zones.json)
TABLES = []                          # autres tables déplacées (même format ; phase 275)
DROP = set()                         # ennemis du Temple retirés : types de création et chargeurs de ressources
PATCH_FILES = None                   # fonction(iso, say) -> {fichier du disque : octets}
OBJ_CREATE = []                      # objets ajoutés à la table de création : (type, fonction de l'extension ou adresse)
OBJ_ASSETS = None                    # (table de ressources des objets de la zone, vérification(rd, u32, img, sym, say))
EXTRA_SE = []                        # sons GC ajoutés après le lot B dans la banque 3 : (id GC, nom)
EDIT_MLT = None                      # fonction(mlt, MLT, gt, groupes, modèle, say) -> banques changées par elle
EXTRA_MAPS = []                      # autres cartes GC, dans le même dossier : base (même PVM que zone152.MAP) ou (PVM, base)
NO_SKY = set()                       # cartes de EXTRA_MAPS sans ciel (fichiers S) : le jeu s'en passe (8C09F48C)
MAP_ARGS = {}                        # {carte: options de plus pour « cli.py map »}
STILL_SKY = set()                    # cartes dont le ciel n'a pas de motion (le jeu ne la charge jamais)
LIGHT_ZONES = []                     # zone GC de la lumière de chaque variante de carte ; vide : zone152.GC_ZONE pour toutes
ZONE_WORDS = {}                      # mots de l'entrée 18 d'autres tables de zone : {table: {rang du mot: "&symbole" ou hexa}}
DIR_MAX = 0x2C8                      # entrées par répertoire (gdFsInit), « . » et « .. » compris
DIR_STRICT = False                   # arrêter si un répertoire dépasse (phase 168 ; les images 152 à 167 dépassaient)
OURS, DIR_OURS = None, 464            # dossier de nos fichiers (ext/zone191) et places, « . » et « .. » compris (384 avant 373, 448 avant 381)
DIR_ALERT = 456                       # fichiers dans ce dossier : au-delà, prévenir avant d'en ajouter (462 au plus)
ABSENT = ("PSO/ZONE145_DOLM.BML",)     # fichiers à ne pas trouver dans l'image (la phase 230 remet le Dolmolm)
EDIT_MAP = None                      # fonction(mapdir, say) : retouche les fichiers DC des cartes avant leur emploi
QUEST_FILES = None                   # fonction(placements GC, iso, rom, mapdir, say) -> (ajouts, remplacements)
QUEST_CHECK = None                   # fonction(iso relu, rom, placements GC, say) -> bool
BEFORE_CODE = []                     # fonctions(ajouts, remplacements, iso, work, say) : fichiers de quête connus, code pas encore construit (phase 492)
EXTRA_MODELS = None                  # fonction(gc, iso, work, say) -> {fichier du disque : octets}


def map_pair(m):
    """(PVM, base) d'une carte de EXTRA_MAPS."""
    return m if isinstance(m, tuple) else (zone152.MAP[:-3], m)


def convert_maps(gc, work, mapdir, say):
    """Cartes de EXTRA_MAPS, quatre à la fois : chacune dans son dossier (deux cartes peuvent écrire le même PVM), puis
    réunies dans l'ordre."""
    names = [m for _p, m in map(map_pair, EXTRA_MAPS)]
    tmp = work / "map-tmp"
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir()

    def one(m):
        return zone152.cli("map", gc / "Scene", m, tmp / m, "--budget", hex(zone152.DBUF), *MAP_ARGS.get(m, ()),
                           "--log", work / f"{m}-log.json")
    with futures.ThreadPoolExecutor(4) as pool:
        outs = list(pool.map(one, names))
    for m, out in zip(names, outs):
        for p in sorted((tmp / m).iterdir()):
            shutil.copyfile(p, mapdir / p.name)
        say(f"carte {m} : " + out.strip().splitlines()[-1])
    shutil.rmtree(tmp)


def map_names():
    """Fichiers DC de toutes les cartes."""
    out = list(zone152.MAP_FILES)
    for pvm, m in map(map_pair, EXTRA_MAPS):
        out += [f.replace(zone152.MAP.upper(), m.upper()) for f in zone152.MAP_FILES if f.startswith(zone152.MAP.upper())
                and not (m in NO_SKY and f[len(zone152.MAP)] == "S") and not (m in STILL_SKY and f.endswith("S.NJM"))]
        out += [pvm.upper() + ".PVM"] * (pvm.upper() + ".PVM" not in out)
    return out


def light_by_variant(s):
    """Copie de zone152.cpp : la lumière suit la variante de carte (deux entrées de 17 mots chacune)."""
    a, b = "ext152_light + (", "void ext152_area_init(void) {\n"
    if s.count(a) != 1 or s.count(b) != 1:
        raise SystemExit("copie de zone152.cpp : lumière inattendue")
    s = s.replace(a, "ext152_light + 34 * ext166_variant() + (")
    return s.replace(b, "extern long map_variations[18][2];                        // 8C4F23C0 : par étage\n"
                        "extern unsigned long current_floor;                      // 8C45C904\n"
                        "// @sym 8C4F23C0 map_variations\n// @sym 8C45C904 current_floor\n"
                        "long ext166_variant(void) {\n    long v = map_variations[current_floor][0];\n"
                        f"    return v > 0 && v < {len(LIGHT_ZONES)} ? v : 0;\n}}\n\n" + b)


def sha1(b):
    return hashlib.sha1(b).hexdigest()


# ---------------------------------------------------------------------------------------------
# Code
# ---------------------------------------------------------------------------------------------

def area_source(work):
    """ext/zone152/zone152.cpp sans le Dolmolm (déclarations, sons, ext152_dolm_create) ni ses deux tables
    d'ennemis (remplacées par ext/zone154/zone154.cpp). Le reste (init, objets, carte, musique) est inchangé."""
    d = work / "src154"
    if d.exists():
        shutil.rmtree(d)
    shutil.copytree(EP2 / "ext" / "zone152" / "include", d / "include")
    s = (EP2 / "ext" / "zone152" / "zone152.cpp").read_text(encoding="utf-8")

    def cut(s, a, b, keep_b):
        i = s.find(a)
        j = s.find(b, i + 1) if i >= 0 else -1
        if i < 0 or j < 0 or s.count(a) != 1:
            raise SystemExit(f"ext/zone152/zone152.cpp : motif introuvable ou multiple : {a[:60]!r}")
        return s[:i] + (s[j:] if keep_b else s[j + len(b):])

    s = cut(s, "// ---- Dolmolm (ext/enemy145/dolmolm.cpp)", "// ---- lumière", True)
    s = cut(s, "// ---- sons du Dolmolm", "// ---- tables de création", True)
    s = cut(s, "#define ENE_TEMPLE 6", "    { 0, 0 },\n};\n", False)
    if OBJ_CREATE:
        a, b = "ext152_object_create[OBJ_TEMPLE + 3]", "    { 0xFFFF, 0, 250000.0f, 0 },\n"
        if s.count(a) != 1 or s.count(b) != 1:
            raise SystemExit("copie de zone152.cpp : table des objets inattendue")
        s = s.replace(a, f"ext152_object_create[OBJ_TEMPLE + {3 + len(OBJ_CREATE)}]")
        s = s.replace(b, "".join(f"    {{ 0x{t:04X}, " + (f"(unsigned long){f}" if isinstance(f, str) else f"0x{f:08X}")
                                 + ", 250000.0f, 0 },\n" for t, f in OBJ_CREATE) + b)
        k = s.index("struct CE152")
        s = s[:k] + "".join(f"void *{f}(void *rec);\n" for _t, f in OBJ_CREATE if isinstance(f, str)) + s[k:]
    if EXTRA_MAPS:
        a = "ext152_map_pairs[2] = { map_pvm, map_base };"
        if s.count(a) != 1:
            raise SystemExit("copie de zone152.cpp : noms de cartes inattendus")
        s = s.replace(a, f"ext152_map_pairs[{2 + 2 * len(EXTRA_MAPS)}] = {{ map_pvm, map_base"
                      + "".join(f', map_pvm, "{m}"' if p == zone152.MAP[:-3] else f', "{p}", "{m}"'
                                for p, m in map(map_pair, EXTRA_MAPS)) + " };")
    if LIGHT_ZONES:
        s = light_by_variant(s)
    low = "\n".join(l for l in s.lower().splitlines() if not l.lstrip().startswith("//"))   # code seul
    if "dolm" in low or "ext145" in low or "ext152_enemy" in low:
        raise SystemExit("copie de zone152.cpp : il reste du Dolmolm ou une table d'ennemis")
    s = ("// Généré par tools/dc/zone154.py (phase 154) : copie de ext/zone152/zone152.cpp sans le Dolmolm ni ses\n"
         "// tables d'ennemis (ext/zone154/zone154.cpp) ; l'en-tête ci-dessous est celui de la phase 152.\n"
         "// Ne pas versionner.\n") + s
    p = d / "zone152.cpp"
    p.write_text(s, encoding="utf-8")
    return p


def work_manifest(work, sources):
    """Copie de ext/zone152/zones.json : tables d'ennemis de l'entrée 18 -> ext154_*, nos sources incluses."""
    man = json.loads(zone152.MANIFEST.read_text())
    n = 0
    for t in man["tables"]:
        for e in t.get("entries", {}).values():
            for k, v in e.get("words", {}).items():
                if v in ("&ext152_enemy_create", "&ext152_enemy_assets"):
                    e["words"][k] = v.replace("ext152_", "ext154_")
                    n += 1
        if EXTRA_MAPS and t["name"].startswith("map_variations_"):
            t["entries"]["18"]["words"]["1"] = f"{1 + len(EXTRA_MAPS):08X}"
        if t["name"] in ZONE_WORDS:
            t["entries"]["18"].setdefault("words", {}).update(ZONE_WORDS[t["name"]])
        if OBJ_ASSETS and t["name"] == "area_object_asset_lists":
            t["entries"]["18"] = {"words": {"0": "&" + OBJ_ASSETS[0]}}
    if n != 2:
        raise SystemExit(f"zones.json : {n} mots de table d'ennemis remplacés (attendu 2)")
    core152 = json.loads((EP2 / "ext" / "zone152" / "core.json").read_text())
    includes = list(INCLUDES)
    for edit in MANIFEST_EDITS:
        includes = edit(work, includes)
    g = {"name": "zone154-gen", "comment": "généré par tools/dc/zone154.py", "base": man["base"],
         "limit": man["limit"], "stub_at": man["stub_at"], "sources": [str(s) for s in sources],
         "hooks": core152["hooks"], "include": [str(CORE)] + [str(p) for p in includes]}
    (work / "gen154.json").write_text(json.dumps(g, indent=1, ensure_ascii=False) + "\n")
    man["include"] = [str((zone152.MANIFEST.parent / "../zones148/ext.json").resolve()), str(work / "gen154.json")]
    man["edits"] = man["edits"] + EDITS
    man["tables"] = man["tables"] + TABLES
    p = work / "zones.json"
    p.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n")
    return relocate.load_manifest(p)


def ext_symbols(reloc):
    pk = (reloc / "ext" / "package.bin").read_bytes()
    _m, _v, base, size, bss, _c, n, _z = struct.unpack_from("<8I", pk, 0)
    pay = pk[32 + 8 * n:32 + 8 * n + size]
    sym = {}
    for line in (reloc / "ext" / "ext.map").read_text().splitlines():
        v, nm = line.split()[:2]
        sym[nm.lstrip("_")] = int(v, 16)
    return pk, base, size, bss, n, pay, sym


def check_tables(reloc, img, gen_bp, say):
    """Tables de création et de ressources contre l'image (préfixe du Temple), ajouts des deux lots, tables de
    combat, carte, musique ; aucun symbole du Dolmolm dans l'extension."""
    _pk, base, size, _bss, _n, pay, sym = ext_symbols(reloc)
    rd = lambda a, k: pay[a - base:a - base + k] if base <= a < base + size else img[a - LOAD:a - LOAD + k]
    u32 = lambda a: struct.unpack("<I", rd(a, 4))[0]
    ok = True
    for name, tab, entry, end_word, extra in (
            ("ext152_object_create", 0x8C2F7630, 16, 0xFFFF, [(0x0002, 0x8C033FCC), (0x000E, 0x8C1858FC)]
             + [(t, sym.get(f) if isinstance(f, str) else f) for t, f in OBJ_CREATE]),
            ("ext154_enemy_create", 0x8C2FA298, 16, 0xFFFF, [(t, sym.get(f) if isinstance(f, str) else f) for t, f, _k in CREATE]),
            ("ext154_enemy_assets", 0x8C2FA8A4, 8, 0,
             [(sym.get(p + "_load_assets"), sym.get(p + "_release_assets")) for p in ASSETS])):
        k = 0
        while u32(tab + k * entry) != end_word:
            k += 1
        a = sym[name]
        rows = [img[tab - LOAD + j * entry:tab - LOAD + (j + 1) * entry] for j in range(k)]
        if name.startswith("ext154_"):
            rows = [x for x in rows if struct.unpack_from("<I", x)[0] not in DROP]
        k = len(rows)
        same = rd(a, k * entry) == b"".join(rows)
        got = [tuple(struct.unpack("<2I", rd(a + (k + j) * entry, 8))) for j in range(len(extra))]
        end = struct.unpack("<I", rd(a + (k + len(extra)) * entry, 4))[0] == end_word
        good = same and got == extra and end and None not in sum(extra, ())
        ok &= good
        say(f"- {name} ({a:08X}) : {k} entrées identiques à {tab:08X} : {'oui' if same else 'NON'} ; ajouts "
            + ", ".join(f"{x[0]:#x}/{x[1]:08X}" for x in got) + f" ; fin : {'oui' if end else 'NON'}")
        if name == "ext154_enemy_create":
            kids = [struct.unpack("<I", rd(a + (k + j) * entry + 12, 4))[0] for j in range(len(extra))]
            good = kids == [c for _t, _f, c in CREATE]
            ok &= good
            say(f"  enfants par défaut : {', '.join(f'{t:#x} {c}' for (t, _f, _c), c in zip(CREATE, kids))} "
                f"(0xD4 : 4 comme la table GC 804991A8) : {'oui' if good else 'NON'}")
    if OBJ_ASSETS:
        ok &= OBJ_ASSETS[1](u32, img, sym, say)
    pairs = sym["ext152_map_pairs"]
    names = [rd(p, 20).split(b"\0")[0].decode() for p in (u32(pairs), u32(pairs + 4))]
    good = names == ["map_jungle04", "map_jungle04_00"]
    for k, m in enumerate(EXTRA_MAPS, 1):
        names += [rd(u32(pairs + 8 * k + j), 20).split(b"\0")[0].decode() for j in (0, 4)]
        good &= names[-2:] == list(map_pair(m))
    ok &= good
    say(f"- ext152_map_pairs ({pairs:08X}) : {names}")
    bg = rd(sym["ext152_bgm_name"], 12).split(b"\0")[0]
    ok &= bg == b"jungle.adx"
    say(f"- ext152_bgm_name ({sym['ext152_bgm_name']:08X}) : {bg.decode()!r}")
    for lot in ("154a", "154b"):
        p, g = sym.get(f"ext{lot}_bp_table"), sym.get(f"ext{lot}_gc_bp")
        want = g if gen_bp else 0
        good = p is not None and (g is not None) == gen_bp and u32(p) == want
        ok &= good
        say(f"- ext{lot}_bp_table ({p or 0:08X}) -> {u32(p) if p else 0:08X} "
            f"({'table GC générée' if gen_bp else 'fiches DC, bp_dc.cpp'}) : {'oui' if good else 'NON'}")
    dolm = sorted(k for k in sym if "dolm" in k.lower() or k.startswith("ext145_"))
    if ABSENT:                                           # phase 230 : le Dolmolm revient (ABSENT vide)
        ok &= not dolm
        say(f"- symboles du Dolmolm dans l'extension : {', '.join(dolm) if dolm else 'aucun'}")
    return ok, sym


def ext_report(reloc, say):
    """Taille de l'extension (paquet) et par source (objets de la liaison, dans l'ordre du rapport)."""
    _pk, base, size, bss, nhooks, _pay, _sym = ext_symbols(reloc)
    limit = 0x8CFFFC00 - base
    say(f"- extension : {base:08X} + {size} octets chargés + bss {bss} = {size + bss} sur {limit} "
        f"(marge {limit - size - bss}) ; {nhooks} mots posés par le talon")
    srcs = [l.split("source : ", 1)[1].split(" -> ")[0] for l in (reloc / "ext" / "report.txt").read_text().splitlines()
            if l.startswith("source : ")]
    rows, tot = [], {}
    for i, s in enumerate(srcs):
        o = reloc / "ext" / "work" / f"src{i}.o"
        r = subprocess.run(["sh-elf-size", "-A", str(o)], capture_output=True, text=True)
        if r.returncode:
            continue
        sec = {"text": 0, "data": 0, "bss": 0}
        for line in r.stdout.splitlines()[2:]:
            f = line.split()
            if len(f) >= 2 and f[1].isdigit() and f[0].startswith("."):
                k = f[0].split(".")[1]
                k = "data" if k in ("rodata", "data", "sdata") else k
                if k in sec:
                    sec[k] += int(f[1])
        name = pathlib.Path(s).name
        grp = ("lot A" if "enemy154a" in s or "bp154a" in name else "lot B" if "enemy154b" in s or "bp154b" in name
               else "zone (152 sans Dolmolm, 154)" if "zone15" in s or "light" in name else "tables déplacées et détours")
        tot.setdefault(grp, [0, 0, 0])
        for j, k in enumerate(("text", "data", "bss")):
            tot[grp][j] += sec[k]
        rows.append(f"{name} {sec['text']}+{sec['data']}+{sec['bss']}")
    say("  par source (.text + données + .bss, objets de la liaison) : " + ", ".join(rows))
    for g, (t, d, b) in tot.items():
        say(f"  {g} : .text {t}, données {d}, .bss {b} = {t + d + b} octets")
    return size, bss, tot


def build_code(work, sources, img, gen_bp, say):
    man = work_manifest(work, sources)
    reloc = work / "reloc"
    say("déplacement (tools/dc/relocate.py, copie de ext/zone152/zones.json, entrée 18 -> ext154_*) :")
    relocate.build(man, reloc, say=say)
    _load("alignement501").verifier(reloc / "ext", say)     # phase 501 : aucun accès qui puisse tomber sur une adresse mal alignée
    say("tables :")
    ok, sym = check_tables(reloc, img, gen_bp, say)
    say("essai sous qemu-sh4 des fonctions de zone :")
    q = zone152.qemu_test(work, reloc, sym, say)
    if not ok or q is False:
        raise SystemExit("tables ou essai qemu-sh4 en échec")
    say("taille :")
    ext_report(reloc, say)
    say("symboles : " + ", ".join(f"{k} {v:08X}" for k, v in sorted(sym.items(), key=lambda x: x[1])
                                  if k.startswith("ext154_") or k.endswith("_create") and k.startswith("ext154")))
    return reloc, sym


# ---------------------------------------------------------------------------------------------
# Données : modèles, combat, sons
# ---------------------------------------------------------------------------------------------

def models_a(gc, work, say):
    """Lot A : bm_ene_bm5_gibon_u.bml, bm_ene_gibbles.bml (comme tools/dc/enemy154a.py)."""
    gsl, bml, prs = zone152.enemy145.convert_tools(str(EP2))
    g = {e.name: e for e in gsl.read((gc / enemy154a.GSL).read_bytes())}
    out, frames = {}, {}
    for gname, (dc_path, want) in enemy154a.MODELS.items():
        (work / gname).write_bytes(g[gname].payload())
        p = work / dc_path.split("/")[-1]
        zone152.cli("conv", work / gname, p, "--log", work / (gname + ".log.json"))
        data = p.read_bytes()
        _arc, ents = zone152.enemy145.read_bml(bml, prs, data)
        names = [n for n, _, _ in ents]
        if names != want:
            raise SystemExit(f"{dc_path} : entrées {names}, attendu {want}")
        for n, q, _ in ents:
            if n.endswith(".njm"):
                frames[n] = enemy154a.njm_frames(q)
        say(f"modèle lot A : {gname} -> {dc_path} : {len(data)} octets, {len(ents)} entrées dans l'ordre du "
            f"descripteur ; sha1 {sha1(data)[:12]}…")
        out[dc_path] = data
    pts = 2 * 12 * (frames["attack_gibb_body.njm"] + frames["punch_gibb_body.njm"])
    say(f"  tables de points du Gibbles (attack {frames['attack_gibb_body.njm']} + punch "
        f"{frames['punch_gibb_body.njm']} images, 2 nœuds × 12 octets) : {pts} octets")
    return out, pts


def build_sounds(iso, gc, say):
    """MLT commune : SE_DUEL02.MLT, banque 3 refaite (muets, effet 0x43, lot A 0x50.., lot B 0x60..)."""
    sys.path.insert(0, str(EP2 / "tools"))
    from convert import aica, mlt, musyx, sebank          # noqa: E402
    orig = iso.read_file(zone152.SE_BASE)
    m0 = mlt.parse(orig)
    m = mlt.parse(orig)
    S0, S = m0.bank(SE_BANK).sosb, m.bank(SE_BANK).sosb
    if len(S0.entries) != SE_TEMPLE:
        raise SystemExit(f"SE_DUEL02.MLT : banque 3 de {len(S0.entries)} entrées (attendu {SE_TEMPLE})")
    tb, ti, tpl = mlt.find_template(m0, pitch=SE_PITCH)       # modèle des deux lots (11 025 Hz)
    old_end = mlt.aica_end(m0)
    old3 = m0.bank(SE_BANK).aica_size
    # échantillon muet partagé (chunk 0) ; effet commun 0x43 gardé tel quel (chunk 1)
    sil = aica.adpcm_encode([0] * SILENT)
    sil += b"\x80" * (-len(sil) % 4)
    chunks = [sil]
    entries = []
    for i, e in enumerate(S0.entries):
        if i in SE_KEEP:
            k = mlt.Sosp(bytes(e.raw))
            if e.chunk is None:
                raise SystemExit(f"SE_DUEL02.MLT : entrée {i:#x} sans échantillon")
            k.chunk = len(chunks)
            chunks.append(S0.chunks[e.chunk])
        else:
            k = mlt.make_sosp(tpl, 2, SILENT)
            k.chunk = 0
        entries.append(k)
    for _ in range(SE_A - SE_TEMPLE):
        k = mlt.make_sosp(tpl, 2, SILENT)
        k.chunk = 0
        entries.append(k)
    S.entries, S.chunks = entries, chunks
    freed = sum(len(c) for i, c in enumerate(S0.chunks)) - sum(len(c) for c in chunks)
    groups = musyx.read_sound_bin((gc / "sound.bin").read_bytes())
    gt = musyx.GameTables((gc / "PsoV3.dol").read_bytes())
    if gt.area_set[0x1A] != SE_SET:
        raise SystemExit(f"PsoV3.dol : zone GC 0x1A -> jeu {gt.area_set[0x1A]} (attendu {SE_SET})")
    ids_b, owners_b = [], []
    for cls in enemy154b.CLASSES:
        t = [int(x, 0) for x in enemy154b.tags(cls, "se154b")]
        ids_b += t
        owners_b += [cls] * len(t)
    lots = [("A", SE_A, enemy154a.SE_IDS, enemy154a.SE_NAMES), ("B", SE_B, ids_b, owners_b)]
    se_end = SE_END + len(EXTRA_SE)
    if EXTRA_SE:
        lots.append(("objets", SE_END, [g for g, _ in EXTRA_SE], [n for _, n in EXTRA_SE]))
    rows = []
    for lot, first, ids, names in lots:
        if (len(ids) != 16 and lot != "objets") or len(S.entries) != first:
            raise SystemExit(f"sons lot {lot} : {len(ids)} ids, banque à {len(S.entries)} entrées (attendu {first})")
        for gid, nm in zip(ids, names):
            sfx = gt.sfx_id(gid, SE_SET)
            pcm, rate, info = sebank.gc_sfx_pcm(groups, sfx)
            pcm2 = aica.resample(pcm, rate, tpl.rate)
            full = max(aica.active_length(pcm2, 256), 1)
            pcm2 = pcm2[:min(full, 0xFFFF)]
            num = mlt.add_sample(S, tpl, pcm2)
            rows.append(dict(lot=lot, name=nm, gc=gid, sfx=sfx, dc=(SE_BANK << 16) | num, n=len(pcm2), full=full,
                             bytes=len(S.chunks[-1]) + 8 + 0x40 + 4))
    edited = EDIT_MLT(mlt, m, gt, groups, tpl, say) if EDIT_MLT else set()
    out = mlt.build(m)
    back = mlt.parse(out)
    end = mlt.aica_end(back)
    ok = [r["dc"] for r in rows] == list(range(0x30000 | SE_A, 0x30000 | se_end))
    ok &= len(back.bank(SE_BANK).sosb.entries) == se_end and mlt.build(back) == out
    same = [b for b in (0, 1, 2, 4, 5) if build_unit(mlt, back, b) == build_unit(mlt, m0, b)]
    ok &= same == [b for b in (0, 1, 2, 4, 5) if b not in edited]
    e43 = back.bank(SE_BANK).sosb.entries[0x43]
    ok &= e43.raw[8:] == S0.entries[0x43].raw[8:] and back.bank(SE_BANK).sosb.chunks[e43.chunk] == \
        S0.chunks[S0.entries[0x43].chunk]
    if not ok:
        raise SystemExit("sons : MLT relue non conforme")
    new3 = back.bank(SE_BANK).aica_size
    say(f"sons : /PSO/SE_JUNGLE.MLT = SE_DUEL02.MLT, banque 3 refaite : {SE_TEMPLE} -> {se_end} entrées ; "
        f"0x00..0x42 et 0x44..0x4F -> 1 échantillon muet partagé ({SILENT} éch., {len(sil)} o) ; 0x43 gardée ; "
        f"modèle {tb}:{ti} (11 025 Hz) ; banques {', '.join(map(str, same))} identiques à l'octet : oui ; relue et réécrite à "
        f"l'identique : oui")
    say(f"  banque 3 : {old3} -> {new3} octets AICA ; échantillons du Temple retirés : {freed} octets "
        f"({len(S0.chunks) - 1} échantillons) ; fichier {len(orig)} -> {len(out)} octets")
    for r in rows:
        cut = f" (coupé de {r['full']})" if r["full"] > r["n"] else ""
        say(f"  {r['dc']:#x} <- GC {r['gc']:#x} (MusyX {r['sfx']}) lot {r['lot']} {r['name']} : {r['n']} éch.{cut}, "
            f"{r['bytes']} o")
    say(f"  fin AICA : SE_DUEL02 {old_end:#x} -> SE_JUNGLE {end:#x}")
    return out, end, dict(old_end=old_end, freed=freed, old3=old3, new3=new3,
                          a_bytes=sum(r["bytes"] for r in rows if r["lot"] == "A"),
                          b_bytes=sum(r["bytes"] for r in rows if r["lot"] == "B"))


def build_unit(mlt, m, b):
    u = m.bank(b)
    return mlt.build_sosb(u.sosb) if u and u.sosb else (u.data if u else None)


def sound_budget(end, info, say):
    """RAM son : MLT commune contre les anneaux de flux ADX (mesurés) et contre 0x200000."""
    say(f"- RAM son : anneaux de flux ADX (mwSndOpenPort, 5 tampons de 0x4000 : n = 11..15, 0x200000 - (16 - n) × "
        f"0x4040) : {', '.join(f'{a:#x}' for a in STREAM_RINGS)} (mesuré dans les 23 vidages : mwg_snd_buf 8C550D18, "
        f"mwg_sb_obj 8C550D58) -> place des MLT jusqu'à {AICA_LIMIT:#x}")
    say(f"- avant (démos des lots, mesuré) : lot A seul {SE_A_FULL_END:#x}, lot B seul {SE_B_END:#x} ; "
        f"contre 0x200000 : marges {0x200000 - SE_A_FULL_END} et {0x200000 - SE_B_END} ; contre {AICA_LIMIT:#x} : "
        f"{AICA_LIMIT - SE_A_FULL_END} et {AICA_LIMIT - SE_B_END} (déjà sur les anneaux)")
    say(f"- après : fin AICA {end:#x} ; marge mesurée {AICA_LIMIT - end} octets sous le premier anneau "
        f"({AICA_LIMIT:#x}), {0x200000 - end} sous 0x200000 ; plus haute MLT du disque {zone152.AICA_MAX_DISC:#x} "
        f"(écart {end - zone152.AICA_MAX_DISC:+d}) ; banque 3 : {info['old3']} -> {info['new3']} (lot A "
        f"{info['a_bytes']}, lot B {info['b_bytes']})")
    return AICA_LIMIT - end


# ---------------------------------------------------------------------------------------------
# Quête
# ---------------------------------------------------------------------------------------------

def children(t, kids):
    """Nombre d'enfants à écrire dans la fiche. Pour une quête, le jeu réserve leurs identifiants d'après la table du NUMÉRO
    D'ÉTAGE (8C14FCE8), pas celle de la zone : sans ce nombre, deux ennemis voisins à enfants partagent des identifiants, la
    liste des entités n'est plus triée, et des ennemis morts y restent (docs/dc/296-vaisseau.md)."""
    return kids or next((k for u, _f, k in CREATE if u == t), 0)


def convert_enemies(e):
    """Jeu GC -> DC, les 69 à leur vrai type : type, enfants et paramètres GC (0x2C..0x43) gardés ; drapeaux,
    index, id remis à zéro ; étage 0x11 ; pointeur à zéro."""
    out, cnt, shape = [], {}, {}
    for i in range(0, len(e) - 0x47, 0x48):
        x = bytearray(e[i:i + 0x48])
        t, kids = struct.unpack_from("<H", x)[0], struct.unpack_from("<H", x, 6)[0]
        p6, p7 = struct.unpack_from("<hh", x, 0x40)
        if t not in TYPES:
            raise SystemExit(f"ennemi GC {t:#x} (param6 {p6}) hors des deux lots")
        kids = children(t, kids)
        struct.pack_into("<HHHHHH", x, 0, t, 0, 0, kids, FLOOR, 0)
        struct.pack_into("<I", x, 0x44, 0)
        cnt[(t, p6)] = cnt.get((t, p6), 0) + 1
        shape.setdefault((t, kids, p7), 0)
        shape[(t, kids, p7)] += 1
        out.append(bytes(x))
    return out, cnt, shape


def check_quest(iso, rom, gc_e, say, floor=FLOOR, base="MAP_JUNGLE04_00", want=None):
    """Quête relue sur l'image : script, .dat ; les 69 ennemis comparés un à un au jeu GC."""
    want = want or WANT
    fmts = zone144.op_formats(rom)
    names = {v[0]: k for k, v in zone144.OPS.items()}
    ok = True
    binj = iso.read_file(f"PSO/QUEST/{QUEST.name.upper()}_E.BIN")
    for i, l in enumerate(zone144.LANGS):
        b = iso.read_file(f"PSO/QUEST/{QUEST.name.upper()}_{l}.BIN")
        ok &= b[:0x10] + b[0x11:] == binj[:0x10] + binj[0x11:] and b[0x10] == i
    prog = zone144.disasm(binj, fmts)
    head, tab = struct.unpack_from("<2I", binj, 0)
    if prog[-1][2] == 0 and not any(binj[head + prog[-1][1]:tab]):
        prog = prog[:-1]
    known = all(op in names or op == 0 for _, _, op, _, _ in prog)
    ok &= known
    say(f"  script : {len(binj)} octets, {len(prog)} instructions, opcodes connus : {'oui' if known else 'NON'} ; "
        f"map_designate_ex : {sum(1 for x in prog if names.get(x[2]) == 'map_designate_ex')}")
    blocks = zone144.parse_dat(iso.read_file(f"PSO/{QUEST.name.upper()}_J.DAT"))
    say("  .dat : " + ", ".join(f"(type {k}, étage {f:#x}, "
                                f"{len(d) // (0x44 if k == 1 else 0x48) if k != 3 else str(len(d)) + ' o.'})"
                                for k, f, d in blocks))
    col = zone144.Collision(iso.read_file(f"PSO/SCENE/{base}C.REL"))
    rms = zone144.rooms(iso.read_file(f"PSO/SCENE/{base}N.REL"))
    ene = [d for k, f, d in blocks if k == 2 and f == floor]
    ok &= len(ene) == 1
    d = ene[0] if ene else b""
    types, var, far, high, diff = {}, {}, 0, 0, []
    n = len(d) // 0x48
    for i in range(n):
        x, g = d[i * 0x48:(i + 1) * 0x48], gc_e[i * 0x48:(i + 1) * 0x48]
        t = struct.unpack_from("<H", x)[0]
        p6 = struct.unpack_from("<h", x, 0x40)[0]
        types[t] = types.get(t, 0) + 1
        var[(t, p6)] = var.get((t, p6), 0) + 1
        room = struct.unpack_from("<H", x, 0xC)[0]
        px, py, pz = struct.unpack_from("<3f", x, 0x14)
        wx, wz = zone144.to_world(rms[room], px, pz)
        fy = col.floor_under(wx, rms[room][1] + py + 5, wz)
        if fy is None:
            fy = enemy154b.near_floor(col, wx, rms[room][1] + py + 5, wz)
        dy = 1e9 if fy is None else abs(fy - (rms[room][1] + py))
        if enemy154b.aloft(x):
            high += 1
        else:
            far += dy > 10
        same = (t == struct.unpack_from("<H", g)[0] and struct.unpack_from("<H", x, 6)[0] == children(t, *struct.unpack_from("<H", g, 6))
                and x[0xC:0x18] == g[0xC:0x18]
                and x[0x1C:0x44] == g[0x1C:0x44] and struct.unpack_from("<H", x, 8)[0] == floor
                and (not enemy154b.aloft(x) or x[0x18:0x1C] == g[0x18:0x1C]))
        if not same:
            diff.append(i)
    good = types == want and far == 0 and not diff and n == len(gc_e) // 0x48
    ok &= good
    say(f"  étage {floor:#x} : {n} ennemis ({', '.join(f'{t:#x}×{k}' for t, k in sorted(types.items()))}) ; "
        + ", ".join(f"{VARIANTS.get(k, hex(k[0]))} {v}" for k, v in sorted(var.items())))
    say(f"  comparés au jeu GC (type, enfants réservés, salle, vague, x, z, rotation, param1..7 ; y des Gee) : "
        f"{'identiques' if not diff else f'{len(diff)} DIFFÉRENTS {diff[:8]}'} ; au sol à moins de 10 : "
        f"{'tous' if far == 0 else f'{far} NON'} (hors {high} Gee ou Berill en l'air) ; attendu {want} : "
        f"{'oui' if types == want else 'NON'}")
    objs = [d for k, f, d in blocks if k == 1 and f == floor]
    if objs:
        ot = {}
        for i in range(0, len(objs[0]), 0x44):
            t = struct.unpack_from("<H", objs[0], i)[0]
            ot[t] = ot.get(t, 0) + 1
        say(f"  objets : {len(objs[0]) // 0x44} ({', '.join(f'{t:#06x}×{k}' for t, k in sorted(ot.items()))})")
    evt = [d for k, f, d in blocks if k == 3 and f == floor]
    ok &= len(evt) == 1
    if len(evt) == 1:
        say(f"  événements : {len(zone152.evt_check(evt[0]))}, opcodes et types de la table DC")
    menu = True
    for l in zone144.LANGS:
        rel = iso.read_file(f"PSO/QTOFFTITLELIST_{l}.REL")
        root = zone144.rel_root(rel)
        ptr, count = struct.unpack_from("<2I", rel, root)
        hit = [i for i in range(count) if rel[ptr + i * 0x1D8 + 0x1C0:ptr + i * 0x1D8 + 0x1D0].split(b"\0")[0]
               == QUEST.name.encode()]
        menu = menu and len(hit) == 1
    ok &= menu
    say(f"  menus : {QUEST.name} dans les 5 QTOFFTITLELIST : {'oui' if menu else 'NON'}")
    return ok


# ---------------------------------------------------------------------------------------------
# Budget
# ---------------------------------------------------------------------------------------------

def dir_counts(files):
    """{répertoire: entrées}, « . », « .. » et sous-dossiers compris."""
    subs = {}
    for p in files:
        parts = p.strip("/").split("/")
        for i in range(len(parts)):
            subs.setdefault("/" + "/".join(parts[:i]), set()).add(parts[i])
    return {d: len(s) + 2 for d, s in subs.items()}


def check_dirs(files, say):
    """Au-delà de DIR_MAX, le jeu ne voit pas les derniers fichiers du répertoire."""
    over = {d: n for d, n in dir_counts(files).items() if n > DIR_MAX}
    top = max(dir_counts(files).items(), key=lambda x: x[1])
    say(f"- répertoires : au plus {top[1]} entrées ({top[0]}) pour {DIR_MAX} : {'NON ' + str(over) if over else 'oui'}")
    if OURS:
        n = dir_counts(files)[OURS]
        say(f"- {OURS} : {n} entrées pour {DIR_OURS} : {'oui' if n <= DIR_OURS else 'NON'}")
        if n - 2 > DIR_ALERT:
            say(f"  ALERTE : {n - 2} fichiers dans {OURS}, plus de {DIR_ALERT} ; il en tient {DIR_OURS - 2}")
        return not over and n <= DIR_OURS
    return not over


def name_hash(name):
    """Condensé d'un nom dans la table résidente de /PSO/EP2 (hash, ext/zone191/files191.cpp ; phase 436)."""
    h = 0
    for c in name.upper().encode("latin-1"):
        h = (h * 65599 + c) & 0xFFFFFFFF
    return h


def to_ours(add, iso, say):
    """{chemin d'avant: chemin dans OURS} : fichiers ajoutés à /PSO et /PSO/SCENE. Le jeu cherche d'abord ici : noms tous nouveaux."""
    moved = {p: f"{OURS}/{p.rsplit('/', 1)[1]}" for p in add if p.rsplit("/", 1)[0] in ("/PSO", "/PSO/SCENE")} if OURS else {}
    names = [p.rsplit("/", 1)[1].upper() for p in moved.values()]
    old = {p.rsplit("/", 1)[-1].upper() for p in iso.files}
    bad = sorted({n for n in names if n in old or names.count(n) > 1})
    if bad:
        raise SystemExit(f"{OURS} : noms déjà pris {bad}")
    hashes = collections.Counter(map(name_hash, {*names, *(old if names else ())}))
    twice = sorted(n for n in names if hashes[name_hash(n)] > 1)
    if twice:
        raise SystemExit(f"{OURS} : même condensé que celui d'un autre fichier {twice}")
    if moved:
        say(f"{OURS} : {len(moved)} fichiers ajoutés y vont")
    return moved


def budget(work, mapdir, iso, bmls, pts, mlt_end, mlt_info, cnt, say):
    sys.path.insert(0, str(EP2 / "tools" / "study"))
    import zone_model                                   # noqa: E402
    import gsl_census                                   # noqa: E402
    blk = zone_model.blk
    mh, files = zone_model.map_heap(str(mapdir), "MAP_JUNGLE04_00")
    g = work / "GSL_VERSUS02.GSL"
    g.write_bytes(iso.read_file("PSO/GSL_VERSUS02.GSL"))
    gh, gv = zone_model.gsl_mem(str(g))
    per = {p: zone_model.loose_mem(str(work), [p.split("/")[-1]]) for p in bmls}
    dh, dv = sum(h for h, _ in per.values()), sum(v for _, v in per.values())
    heap = mh + blk(zone152.DBUF) + gh + dh
    pic = zone_model.transient([str(mapdir / "MAP_JUNGLE04_00D.REL")], [str(mapdir / "MAP_JUNGLE04.PVM")])
    vt = zone_model.tex(str(mapdir), ["MAP_JUNGLE04.PVM", "MAP_JUNGLE04_00S.PVM"])
    vram = vt + gv + dv
    for p, (h, v) in per.items():
        say(f"- {p} : tas {h} octets, VRAM {v} octets")
    say(f"- tas (modèle de docs/11) : carte {mh} + tampon d.rel {blk(zone152.DBUF)} + GSL du Temple {gh} + 5 familles "
        f"{dh} = {heap} octets ({heap / 1e6:.2f} Mo) ; budget avec la réserve de l'extension {zone152.HEAP_Z_EXT} "
        f"(marge {zone152.HEAP_Z_EXT - heap}) ; sans extension {zone152.HEAP_Z} (marge {zone152.HEAP_Z - heap})")
    extra = pts + 5 * blk(0x440)
    say(f"  hors modèle (mesuré, petits blocs) : tables de points du Gibbles {pts} + 5 TBinModel ({blk(0x440)} "
        f"chacun) = {extra} -> marge {zone152.HEAP_Z_EXT - heap - extra}")
    say(f"- pointe de chargement : carte + tampon + {pic} = {mh + blk(zone152.DBUF) + pic} (budget {zone152.HEAP_Z_EXT})")
    # ennemis de l'épisode I chargés par les chargeurs du Temple, non placés (levier)
    _n, _H, _V, rows = gsl_census.census(str(g), detail=True)
    ep1 = [(n, h, v) for n, h, v in rows if any(k in n.lower() for k in
                                                  ("moja", "shark", "grass", "shinowa", "saver", "bringer", "df2"))]
    say(f"  levier (supposé : ces fichiers ne servent qu'aux ennemis de l'épisode I) : fichiers de la GSL du Temple "
        f"aux noms d'ennemis Ep1 : {len(ep1)}, tas {sum(h for _, h, _ in ep1)}, VRAM {sum(v for _, _, v in ep1)}")
    say(f"- VRAM : carte {vt} + GSL {gv} + 5 familles {dv} = {vram} octets ; budget {zone152.VRAM_V} "
        f"(marge {zone152.VRAM_V - vram})")
    inst = {t: sum(v for (tt, _p6), v in cnt.items() if tt == t) * blk(INSTANCE[t]) for t in TYPES}
    tot = sum(inst.values())
    say(f"- objets (obj_heap, pire cas : les 69 vivants à la fois ; blocs de 32 supposés) : "
        + ", ".join(f"{TYPES[t]} {v}" for t, v in inst.items()) + f" = {tot} ; obj_heap libre le plus bas mesuré "
        f"(docs/11 §2.2) {OBJ_HEAP_FREE_MIN} (marge {OBJ_HEAP_FREE_MIN - tot})")
    margin = sound_budget(mlt_end, mlt_info, say)
    return dict(heap=heap, vram=vram, aica=mlt_end, aica_margin=margin)


# ---------------------------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["build", "selftest"])
    ap.add_argument("--cdi")
    ap.add_argument("--gc-files")
    ap.add_argument("--gdi", metavar="DIR")
    ap.add_argument("--work")
    ap.add_argument("--rom", default=str(ROOT / "build" / "baserom.bin"))
    a = ap.parse_args()
    if a.cmd == "build" and not (a.cdi and a.gc_files and a.gdi):
        ap.error("build : --cdi, --gc-files et --gdi sont nécessaires")
    gdi = pathlib.Path(os.path.expanduser(a.gdi)).resolve() if a.gdi else None
    work = pathlib.Path(os.path.expanduser(a.work)).resolve() if a.work else (gdi.parent / "zone154-work" if gdi else None)
    if not work:
        ap.error("--work nécessaire")
    for p in (gdi, work):
        if p and (str(p).startswith(str(EP2) + os.sep) or str(p).startswith(str(ROOT) + os.sep)):
            raise SystemExit(f"{p} : les sorties contiennent le jeu, les garder hors du dépôt")
    work.mkdir(parents=True, exist_ok=True)
    rep = []

    def say(s=""):
        print(s, flush=True)
        rep.append(s)

    img = (ROOT / "build" / "disc" / "dp_address.dec").read_bytes()
    if a.cmd == "selftest":
        src = area_source(work)
        build_code(work, [src, EP2 / "ext" / "zone152" / "light_dc.cpp", EP2 / "ext" / "enemy154a" / "bp_dc.cpp",
                          EP2 / "ext" / "enemy154b" / "bp_dc.cpp"], img, False, say)
        say("selftest : OK")
        (work / "REPORT.txt").write_text("\n".join(rep) + "\n")
        return 0

    # 0. essais des deux lots sous qemu-sh4
    st = enemy154a.selftest(work)
    if not enemy154a.report_selftest(say, st):
        raise SystemExit("essai du lot A en échec")
    if not enemy154b.selftest_all(work, enemy154b.CLASSES, say):
        raise SystemExit("essai du lot B en échec")

    gc = pathlib.Path(os.path.expanduser(a.gc_files)).resolve()
    src = os.path.expanduser(a.cdi)
    rom = open(a.rom, "rb").read()
    iso = cdi_iso.CdiIso(src)
    sys.path.insert(0, str(EP2 / "tools"))
    from convert import gsl                              # noqa: E402

    # 1. carte
    mapdir = work / "map"
    if mapdir.exists():
        shutil.rmtree(mapdir)
    out = zone152.cli("map", gc / "Scene", zone152.MAP, mapdir, "--budget", hex(zone152.DBUF),
                      "--log", work / "map-log.json")
    say("carte : " + out.strip().splitlines()[-1])
    convert_maps(gc, work, mapdir, say)
    map_files = map_names()
    map_files += sorted(p.name for p in mapdir.glob("*.TAM"))      # animations de textures, si la carte en a
    if sorted(p.name for p in mapdir.iterdir()) != sorted(map_files):
        raise SystemExit("carte : fichiers inattendus")
    if EDIT_MAP:
        EDIT_MAP(mapdir, say)

    # 2. modèles
    models, pts = models_a(gc, work, say)
    models.update(enemy154b.convert_models(gc, work, zone152.cli, say))

    if EXTRA_MODELS:
        models.update(EXTRA_MODELS(gc, iso, work, say))

    # 3. combat
    bp = (gc / enemy154a.BP_FILE).read_bytes()
    (work / "gc_bp154a.cpp").write_text(enemy154a.gc_bp_source(bp)[0], encoding="utf-8")
    bsrc, shown = enemy154b.gc_bp_source(bp)
    (work / "gc_bp154b.cpp").write_text(bsrc, encoding="utf-8")
    shown_a = enemy154a.gc_bp_source(bp)[1]
    for diff, k, v in shown_a:
        if diff in (0, 3):
            say(f"BattleParam GC {k:#x} (lot A) difficulté {diff} : PV {v['hp']}, ATP {v['atp']}, DFP {v['dfp']}")
    nm = ["Merillia", "Meriltas", "Gee", "Sinow Berill", "Sinow Spigell"]
    for d, k, ix, st_, exp in shown:
        if d in (0, 3):
            say(f"BattleParam GC {ix[0]:#x} (lot B) difficulté {d} {nm[k]} : PV {st_[3]}, ATP {st_[0]}, EXP {exp}")

    # 4. lumière, sons, musique
    (work / "gc_light.cpp").write_text(zone152.gc_light_source((gc / "lightentry.bin").read_bytes(), LIGHT_ZONES)[0])
    mlt_data, mlt_end, mlt_info = build_sounds(iso, gc, say)
    if mlt_end > AICA_LIMIT:
        raise SystemExit(f"RAM son : fin {mlt_end:#x} au-delà du premier anneau de flux {AICA_LIMIT:#x}")
    (work / "SE_JUNGLE.MLT").write_bytes(mlt_data)
    adx = (gc / zone152.ADX_GC).read_bytes()

    # 5. quête (phase 492 : avant le code, que BEFORE_CODE peut écrire d'après les scripts)
    S = {}
    for gname in ("gsl_set_object.gsl", "gsl_set_enemy.gsl", "gsl_set_event.gsl"):
        for e in gsl.read((gc / gname).read_bytes()):
            S[e.name] = e.payload()
    o, e, evt = S[zone152.SET + "o.dat"], S[zone152.SET + "e.dat"], S[zone152.SET + ".evt"]
    if QUEST_FILES:
        add, repl = QUEST_FILES(S, iso, rom, mapdir, say)
        cnt = convert_enemies(e)[1]
    else:
        zone152.evt_check(evt)
        objs, _, ocnt, _, exits = zone152.convert_sets(o, b"")
        enes, cnt, shape = convert_enemies(e)
        say(f"placements GC {zone152.SET} : {len(o) // 0x44} objets -> {len(objs)} (règles de la phase 152), "
            f"{len(enes)} ennemis, {len(zone152.evt_check(evt))} événements gardés")
        for (t, p6), k in sorted(cnt.items()):
            say(f"  ennemi {t:#x} param6 {p6} ×{k:2} : {VARIANTS.get((t, p6), '?')} (vrai type, paramètres GC)")
        say("  enfants et param7 du jeu GC : " + ", ".join(f"{t:#x} enfants {c} param7 {p} ×{k}"
                                                           for (t, c, p), k in sorted(shape.items())))
        add, repl, info = enemy154b.quest_files(zone152, iso, rom, mapdir, objs, enes, evt, exits, QUEST)
        for k, t, room, y0, y1 in info["snapped"]:
            say(f"  ennemi n° {k} ({t:#x}, salle {room}) : posé au sol (y {y0} -> {y1})")
        for k, t, room, y0, fy in info["high"]:
            say(f"  Gee n° {k} (salle {room}) : hauteur GC gardée y {y0} (sol dessous : {fy})")
        for k, room, x, y, z in info["nofloor"]:
            say(f"  boîte n° {k} (salle {room}) : pas de sol dessous sur le DC, retirée (comme en phase 152)")
        say(f"quête {QUEST.name} : sortie {info['trigger']}, menu {info['slots']}")
    for f in BEFORE_CODE:
        f(add, repl, iso, work, say)

    # 6. code
    area = area_source(work)
    reloc, sym = build_code(work, [area, work / "gc_light.cpp", work / "gc_bp154a.cpp", work / "gc_bp154b.cpp"],
                            img, True, say)

    repl["DP_ADDRESS.JPN"] = (reloc / "ext" / "DP_ADDRESS.JPN").read_bytes()
    if PATCH_FILES:
        repl.update(PATCH_FILES(iso, say))
    for f in map_files:
        add[f"/PSO/SCENE/{f}"] = (mapdir / f).read_bytes()
    add[zone152.SE_OUT] = mlt_data
    add[zone152.ADX_OUT] = adx
    add.update(models)
    for f in sorted((reloc / "ext" / "modules").glob("*.BIN")):     # phase 192 : code chargé à la demande
        add[f"/PSO/{f.name}"] = f.read_bytes()

    moved = to_ours(add, iso, say)
    add = {moved.get(p, p): b for p, b in add.items()}

    # 7. GDI
    say("")
    say("image GDI :")
    res = gdi_build.build(cdi_iso.CdiIso(src), str(gdi), repl, add, say=say)
    ok = gdi_build.check(res["gdi"], None, res["expected"], say=lambda s="": say("GDI : " + s))
    say("contrôles sur le GDI écrit :")
    back = gdi_build.GdiIso(res["gdi"])
    ok &= check_dirs(back.files, say) or not DIR_STRICT
    where, read = {p.lstrip("/"): q.lstrip("/") for p, q in moved.items()}, back.read_file
    back.read_file = lambda p: read(where.get(p.lstrip("/"), p))     # comme le jeu : notre dossier d'abord
    bj = back.read_file("DP_ADDRESS.JPN")
    ref = gdi_build.gd_fix_file("/DP_ADDRESS.JPN", repl["DP_ADDRESS.JPN"])[0]
    pk = (reloc / "ext" / "package.bin").read_bytes()
    n = struct.unpack_from("<I", pk, 24)[0]
    want = dict(struct.iter_unpack("<II", pk[32:32 + 8 * n]))
    pk_ok, base, plen, bss, hooks, payload = zone152.zone148.package_hooks(bj)
    good = bj == ref and pk_ok and hooks == want and payload == pk[32 + 8 * n:]
    ok &= good
    say(f"- DP_ADDRESS.JPN relu : identique à celui de l'extension, paquet {base:08X} + {plen} (+ bss {bss}), "
        f"{len(hooks)} mots posés conformes : {'oui' if good else 'NON'}")
    for p, data in sorted(add.items()):
        g = back.read_file(p.lstrip("/"))
        good = g == data
        ok &= good
        if not p.startswith("/PSO/QUEST/"):
            say(f"- {p} : {len(data)} octets, relu {'identique' if good else 'DIFFÉRENT'} (sha1 {sha1(g)[:12]}…)")
    for p, data in sorted(repl.items()):
        if p != "DP_ADDRESS.JPN":
            ok &= back.read_file(p) == data
    b = cdi_iso.CdiIso(src)
    inside = [p for p in b.files if b.base <= b.files[p]["lba"] < b.end]
    fix = lambda p, blob: gdi_build.gd_fix_file(p, blob)[0]
    diff = sorted(p.lstrip("/") for p in inside if p not in back.files or fix(p, b.read_file(p)) != back.read_file(p))
    new = sorted(p.lstrip("/") for p in set(back.files) - set(b.files))
    good = diff == sorted(p.lstrip("/") for p in repl) and new == sorted(p.lstrip("/") for p in add)
    ok &= good
    say(f"- fichiers : {len(inside) - len(diff)} identiques au CDI, modifiés {len(diff)} ({', '.join(diff)}), "
        f"ajoutés {len(new)} : {'conforme' if good else 'INATTENDU'}")
    absent = [p for p in ABSENT if p in back.files or "/" + p in back.files]
    if ABSENT:
        say(f"- Dolmolm absent de l'image (ZONE145_DOLM.BML) : {'oui' if not absent else 'NON'}")
    ok &= not absent
    say("- quête relue :")
    ok &= QUEST_CHECK(back, rom, S, say) if QUEST_CHECK else check_quest(back, rom, e, say)
    first, last = back.free_tail()
    say(f"- secteurs libres restants : {last - first + 1}")
    mback = back.read_file(zone152.SE_OUT.lstrip("/"))
    sys.path.insert(0, str(EP2 / "tools"))
    from convert import mlt as mltmod                   # noqa: E402
    mm = mltmod.parse(mback)
    e3 = len(mm.bank(SE_BANK).sosb.entries)
    good = mltmod.aica_end(mm) == mlt_end and e3 == SE_END + len(EXTRA_SE)
    ok &= good
    say(f"- {zone152.SE_OUT} relu : banque 3 de {e3} entrées, fin AICA {mltmod.aica_end(mm):#x} : "
        f"{'conforme' if good else 'NON'}")

    say("budget (modèle de docs/11-etude-ram.md) :")
    bud = budget(work, mapdir, iso, list(models), pts, mlt_end, mlt_info, cnt, say)
    ok &= bud["aica_margin"] >= 0
    sums = (gdi / "SHA1SUMS").read_text() if (gdi / "SHA1SUMS").exists() else ""
    say("SHA1SUMS :\n" + sums.strip())
    say("contrôle :" + (" OK" if ok else " ÉCHEC"))
    (work / "REPORT.txt").write_text("\n".join(rep) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
