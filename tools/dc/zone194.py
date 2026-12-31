#!/usr/bin/env python3
"""Phase 194 (docs/dc/314-labo.md) : le Labo du GC à l'étage 0 du jeu libre de l'épisode 2.

  python3 -I tools/dc/zone194.py build --cdi IMAGE.cdi --gdi DIR/disc.gdi --gc-files DIR [--work DIR]

Reprend tools/dc/zone193.py. La carte GC map_labo00_00 devient la variante 1 de la ville (zone 0), en normal comme en Ultimate
(entrées 0 des tables map_variations_*, ext/zone194). En épisode 2, l'étage 0 la choisit ; en épisode 1 et en ligne, rien ne
change. La zone reste 0 : tout le code de la ville (boutiques, téléporteur principal, retour en ville) la traite en ville.
"""
import importlib.util
import json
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


zone193 = _load("zone193")
zone190, zone154, zone152, zone161 = zone193.zone190, zone193.zone154, zone193.zone152, zone193.zone161

EXT = EP2 / "ext" / "zone194"
MAP, PVM, VARIANT = "map_labo00_00", "map_labo00", 1
DBUF = 0x93000                                           # area_direct_compile_buffer_sizes[0] (8C28FC28) : tampon d.rel de la ville
TABLES = {"map_variations_normal": "&ext194_city_pairs", "map_variations_ultimate": "&ext194_city_pairs_ult"}


def convert_map(gc, work, say):
    """{chemin du disque: octets} : la carte du Labo, au tampon d.rel de la ville."""
    out = pathlib.Path(work) / "labo"
    out.mkdir(exist_ok=True)
    log = zone152.cli("map", gc / "Scene", MAP, out, "--budget", hex(DBUF), "--log", pathlib.Path(work) / "labo-log.json")
    say(f"carte du Labo : " + log.strip().splitlines()[-1])
    files = {f"/PSO/SCENE/{p.name}": p.read_bytes() for p in sorted(out.iterdir())}
    want = {f"/PSO/SCENE/{MAP.upper()}{s}" for s in ("N.REL", "D.REL", "C.REL")} | {f"/PSO/SCENE/{PVM.upper()}.PVM"}
    if not want <= set(files):
        raise SystemExit(f"carte du Labo : fichiers {sorted(files)}")
    d = lights((pathlib.Path(gc) / LIGHTS_GC).read_bytes())
    for n in ("D.DAT", "AD.DAT"):                            # le DC lit <carte>ad.dat en Ultimate
        files[f"/PSO/{PVM.upper()}{n}"] = d
    for p, b in files.items():
        say(f"  {p} {len(b)} octets")
    return files


def zone_scripts(gc, exe, say):
    """{chemin du disque: octets} : script de zone du Labo, traduit du GC par quest216 (17 opcodes, tous déjà connus)."""
    quest216, zone144 = _load("quest216"), _load("zone144")
    fmts, files = zone144.op_formats(exe), {}
    for lang in LANGUAGES:
        name = f"map_labo_off_{lang}.bin"
        q = quest216.gc_quest((pathlib.Path(gc) / name).read_bytes())
        t = quest216.translate(q, fmts)
        n = quest216.check(bytes(t.code), t.labels, fmts, t.data)
        for k in ("remplacés", "retirés", "neufs"):              # rien n'est à remplacer : un écart demande une relecture
            if t.report[k]:
                raise SystemExit(f"{name} : {k} {dict(t.report[k])}")
        files[f"/PSO/{name.upper()}"] = b = quest216.dc_bin(t.code, t.labels, q.lang, q)
        say(f"script du Labo {name} : {n} instructions, {len(b)} octets")
    return files


def models(base):
    def run(gc, iso, work, say):
        out = base(gc, iso, work, say)
        zone193.zone167.EXTRA_FILES.update(convert_map(gc, work, say))
        zone193.zone167.EXTRA_FILES.update(zone_scripts(gc, (EP2 / "decomp" / "build" / "baserom.bin").read_bytes(), say))
        return out
    return run


def work_manifest(base):
    """Entrée 0 (la ville) des tables de variantes : deux cartes, la ville puis le Labo."""
    def run(work, sources):
        base(work, sources)
        p = pathlib.Path(work) / "zones.json"
        man = json.loads(p.read_text(encoding="utf-8"))
        n = 0
        for t in man["tables"]:
            if t["name"] in TABLES:
                t["entries"]["0"] = {"words": {"0": TABLES[t["name"]], "1": f"{VARIANT + 1:08X}"}}
                n += 1
        if n != 2:
            raise SystemExit(f"zone194 : {n} tables de variantes trouvées (attendu 2)")
        p.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        return zone154.relocate.load_manifest(p)
    return run


def floors(work):
    """Dans la copie de ext/zone190 faite par la phase 193 : l'étage 0 prend la variante 1 de la ville."""
    p = pathlib.Path(work) / "zone190_193.cpp"
    s = p.read_text(encoding="utf-8")
    old = "    { 0, 0, 0, 1 },\n"
    if s.count(old) != 1:
        raise SystemExit("zone190.cpp : étage 0 inattendu")
    p.write_text(s.replace(old, f"    {{ {VARIANT}, 1, 1, 1 }},                                                                   // Labo\n"),
                 encoding="utf-8")


# Objets du Labo (docs/dc/314a-labo-etude.md §3) : gardés, 0x2BD -> 0x45 (même éditeur, plaque 0 « GOVERNOR ») ; les autres
# (portes 0x56 / 0x2BB, échanges 0x57, saison 0x51, décor 0x2B1, déclencheurs 0x2BA) sont absents du DC ou inutiles hors ligne.
KEEP = {0x0000, 0x0012, 0x0040, 0x0041, 0x0043, 0x0044, 0x0045}   # 0x12 TObjQuestCol (phase 381) : q500, entrée vers les étages
LABO_WARP = 0x02BD
# PNJ (§2.2) : (type GC, salle) -> type DC. Le rôle d'un comptoir vient de l'objet 0x40 voisin ; le PNJ n'est qu'une silhouette.
NPCS = {(0xFE, 10): 0x1D, (0x0B, 10): 0x0B, (0x1F, 30): 0x1F, (0x1C, 30): 0x1C, (0xFE, 30): 0x1D, (0xF1, 30): 0x0C,
        (0xD3, 30): 0x05, (0xD0, 30): 0x0B, (0xFB, 30): 0x08, (0xFA, 30): 0x01, (0xF9, 30): 0x09, (0xF0, 30): 0x07,
        (0xF8, 42): 0x06, (0xD1, 42): 0x1B, (0xD2, 42): 0x20, (0xFF, 42): 0x1E, (0xD0, 42): 0x1E, (0xD3, 42): 0x03,
        (0xFC, 50): 0x19}
SET_NAME = "map_labo00_00"
LIGHTS_GC = "map_labo00d.dat"


def labo_objects(o):
    out, cnt = [], {}
    for i in range(0, len(o) - 0x43, 0x44):
        x = bytearray(o[i:i + 0x44])
        t = struct.unpack_from("<H", x)[0]
        new = 0x0045 if t == LABO_WARP else t if t in KEEP else None
        cnt[(t, new)] = cnt.get((t, new), 0) + 1
        if new is None:
            continue
        struct.pack_into("<HHHH", x, 0, new, 0, 0, 0)
        struct.pack_into("<H", x, 8, 0)
        struct.pack_into("<I", x, 0x40, 0)
        if t == LABO_WARP:
            struct.pack_into("<I", x, 0x3C, 0)                   # plaque « GOVERNOR » (le DC n'a pas « LABO »)
        out.append(bytes(x))
    return out, cnt


# Phase 490 (docs/dc/636-dialogues-labo.md) : les PNJ qui parlent (talk_mode >= 1000 : script de zone) gardent talk_mode et étiquette.
ZONE_TALK, ELLY, ELLY_SHOWN = 1000.0, (0xF8, 42), 1009.0   # param2 = 1000 + registre 9 du script de zone (drapeau 0x4F, ext/zone194)
LANGUAGES = "jegfs"                                      # lettres de map_city_off_<l>.bin (8C324710)


def labo_npcs(e):
    out = []
    for i in range(0, len(e) - 0x47, 0x48):
        x = bytearray(e[i:i + 0x48])
        t, room = struct.unpack_from("<H", x)[0], struct.unpack_from("<H", x, 0xC)[0]
        if (t, room) not in NPCS:
            raise SystemExit(f"PNJ du Labo {t:#x} (salle {room}) sans équivalent")
        wave = struct.unpack_from("<H", x, 0xE)[0]
        if wave != ((t, room) == ELLY):                          # vague 1 : créée au GC par le déclencheur 0x2BA, après Gol Dragon
            raise SystemExit(f"PNJ du Labo {t:#x} (salle {room}) : vague {wave} inattendue")
        struct.pack_into("<HHHHHH", x, 0, NPCS[(t, room)], 0, 0, 0, 0, 0)
        if struct.unpack_from("<f", x, 0x38)[0] < ZONE_TALK:     # comptoirs : silhouettes sans dialogue, comme au GC
            struct.pack_into("<II", x, 0x38, 0, 0)
        if wave:
            struct.pack_into("<H", x, 0xE, 0)
            struct.pack_into("<f", x, 0x30, ELLY_SHOWN)
        struct.pack_into("<I", x, 0x44, 0)
        out.append(bytes(x))
    return out


def lights(d):
    out = bytearray(d)
    if len(d) % 0x44 or {struct.unpack_from("<H", d, i)[0] for i in range(0, len(d), 0x44)} != {0x0004}:
        raise SystemExit(f"{LIGHTS_GC} : contenu inattendu")
    for i in range(0, len(d), 0x44):
        struct.pack_into("<I", out, i + 0x40, 0)
    return bytes(out)


def free_sets(base):
    """Étage 0, variante 1 : les placements du Labo (objets, PNJ)."""
    def run(S, gc, city, mapdir, say):
        objs, cnt = labo_objects(S[SET_NAME + "o.dat"])
        npcs = labo_npcs(S[SET_NAME + "e.dat"])
        say(f"Labo : {sum(cnt.values())} objets GC -> {len(objs)}, {len(npcs)} PNJ ; "
            + ", ".join(f"{t:#x}×{k}" + ("" if n == t else " retiré" if n is None else f"->{n:#x}")
                        for (t, n), k in sorted(cnt.items())))
        out = base(S, gc, city + [[(SET_NAME, SET_NAME, PVM)]], mapdir, say)
        for n, b in ((SET_NAME + "o.dat", b"".join(objs)), (SET_NAME + "e.dat", b"".join(npcs))):
            p = zone190.SET_DIR + n.upper()
            if p in out or len(b) > zone190.SET_BUFFER:
                raise SystemExit(f"{p} : déjà écrit ou trop grand")
            out[p] = b
        return out
    return run


def configure(work, gc=None):
    zone193.configure(work, gc)
    zone154.INCLUDES.append(EXT / "core.json")
    floors(work)
    zone154.work_manifest = work_manifest(zone154.work_manifest)
    zone152.CHANGED[(0, 2)] = "ext194_city_pairs"          # map_variations_get_pairs(0) : nos paires
    zone190.free_sets = free_sets(zone190.free_sets)
    if gc:
        zone154.EXTRA_MODELS = models(zone154.EXTRA_MODELS)


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone194-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
