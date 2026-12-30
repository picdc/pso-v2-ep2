#!/usr/bin/env python3
"""Phase 193 (docs/dc/313-olga-flow.md) : Olga Flow dans son arène, au jeu libre de l'épisode 2.

  python3 -I tools/dc/zone193.py build --cdi IMAGE.cdi --gdi DIR/disc.gdi --gc-files DIR [--work DIR]

Reprend tools/dc/zone192.py. L'arène (carte GC map_boss06, deux salles) est la variante 18 de la zone 0x12, à l'étage 0xD
comme sur GC. Ses placements sont ceux du GC (map_boss06o/e/evt). Les fonds marins n'existent pas : on y va par le
téléporteur de fin de la Côte (étage 9), qui menait au Centre de contrôle.

Le code du boss (ext/enemy193 et les lots 193a, 193b, 193c) est le module ZONE193_CODE, chargé à l'entrée de l'arène par
ext/arena193. Son modèle GC (2,6 Mo une fois converti) est coupé en deux fichiers, un par forme ; le second est chargé
sous le voile noir, entre les deux salles. Les entrées de l'autre forme y sont de petites doublures : les indices du GC
restent valables.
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


zone192 = _load("zone192")
zone190 = zone192.zone190
zone174, zone161, zone154 = zone190.zone174, zone192.zone161, zone192.zone154
zone168, zone167, zone163, zone152 = zone174.zone168, zone174.zone167, zone174.zone168.zone163, zone174.zone152

EXT, BOSS = EP2 / "ext" / "arena193", EP2 / "ext" / "enemy193"
DONE = "cab"                                              # lots intégrés ; les autres ont leur doublure (ext/enemy193/lots_stub_*.cpp)
LOTS = ["enemy193c", "enemy193a", "enemy193b"]           # outils des lots, s'ils existent (démos, forme 1, forme 2), par ids de sons
MAP, FLOOR, VARIANT, LIGHT = "map_boss06", 0xD, 18, 0x1F
SEASIDE = 9                                              # son téléporteur de fin mène à l'arène
OLGA, CHILDREN = 0xCA, 512                               # TBoss6PlotFalz : 512 rangs réservés (table GC 804991A8)
INSTANCE = 0x3E0 + 0x7B4                                 # contrôleur et la plus grande forme
ENDING_WARP = 0x02BC                                     # TObjAreaWarpEndingJung -> TObjAreaWarpForest, vers la ville
DROPPED = {0x0092}                                       # caisses du GC : modèle absent de la zone 0x12
MODULE = "ZONE193_CODE"
FORM_SRC, TUBE_SRC, TUBE_TEX = "boss06_plotfalz_dat.bml", "boss06_tube_dat.bml", "boss06_tube_dat.GVM"
SECTORS = {0: (8, 1), 2: (8, 2)}                         # modèle du tube : (secteurs, étages) ; docs/dc/493
FORM_OUT, TUBE_OUT = ["/PSO/ZONE193_OLGA1.BML", "/PSO/ZONE193_OLGA2.BML"], "/PSO/ZONE193_TUBE.BML"
CAM_TEMPLATE = "PSO/BOSSOP_CAM_INT1.BML"                # BML de caméra du DC, modèle du format
ADX = ("proto1.adx", "proto2.adx", "HALL.adx")
SE_BASE, SE_OUT = "PSO/SE_BOSS01.MLT", "/PSO/SE_BOSS06.MLT"
# forme 1 dessinée par les démos 15 et 20, quand le fichier de la forme 2 est chargé (modèles 3 et 6, motions 31 et 33)
FORM1_IN_FORM2 = {"bossgc_pf01_leg.nj", "bssgc_pf01_body.nj", "op_bossgc_pf01_leg.njm", "op_bssgc_pf01_body.njm"}
SILENT_A = [0x38702, 0x40032614, 0x39403, 0x4003B51B]     # forme 1 : charge, boucle de bombardement, choc, mines lâchées
SE_FIRST = 0x20                                          # EXT193_SE (plot193.h) ; lots : 0x23 (démos), 0x38, 0x58


def form_of(name):
    """0 : les deux formes ; 1 ou 2 : une seule. Le mag et le laser servent aux deux."""
    if "pf_mag" in name or "laser" in name or "kirai" in name or name in FORM1_IN_FORM2:   # mines : les deux formes
        return 0
    if "pf01" in name:
        return 1
    if "pf02" in name or "op_flow_mark" in name or name.startswith(("flow", "wxmS02")):   # marque : démo 20 seule (doc 634)
        return 2
    raise SystemExit(f"{FORM_SRC} : {name} sans forme connue")


def descriptor(src, key):
    """Noms d'un tableau `key` de plot193.cpp, dans l'ordre."""
    s = (BOSS / "plot193.cpp").read_text(encoding="utf-8")
    i = s.index(key)
    return re.findall(r'"([\w]+\.njm?)"', s[i:s.index("};", i)])


FX_OUT, FX_IDS = "/PSO/ZONE338_FX.PVM", [785591, 785911, 785997, 785601]     # dans l'ordre des places prêtées


def effects(gc, say):
    """Phase 338 : les images de particules du combat que l'EFFECT_NT.PVM du DC n'a pas (ext/enemy193/effets338.cpp)."""
    from convert import gvm2pvm, gvr, pvr                # noqa: E402
    src = gvr.read_gvm((gc / "effect_nt.gvm").read_bytes())
    by = {e["gbix"]: (e["name"], t) for e, t in zip(src.entries, src.textures)}
    data = pvr.write_pvm(pvr.new_pvm([(by[i][0], gvm2pvm.convert_texture(by[i][1])[0], i) for i in FX_IDS]))
    say(f"particules d'Olga Flow : {FX_OUT} {len(data)} octets, images {', '.join(by[i][0] for i in FX_IDS)}")
    return {FX_OUT: data}


def forms(gc, work, say):
    """Deux BML (forme 1, forme 2) aux entrées du GC ; celles de l'autre forme sont des doublures (laser, motion la plus courte)."""
    from convert import bml                              # noqa: E402
    import copy
    tmp = work / "conv_olga.bml"
    zone152.cli("conv", gc / FORM_SRC, tmp, "--log", str(tmp) + ".log.json")
    arc = bml.read(tmp.read_bytes(), False)
    for e in arc.entries:
        if e.name.endswith(".gj"):
            e.name = e.name[:-3] + ".nj"
    want = descriptor("plot193.cpp", "model_names[") + descriptor("plot193.cpp", "motion_names[")
    by = {e.name: e for e in arc.entries}
    if sorted(want) != sorted(by) or len(want) != 14 + 62:
        raise SystemExit(f"{FORM_SRC} : entrées {sorted(by)}, descripteur {want}")
    njm = min((e for e in arc.entries if e.name.endswith(".njm")), key=lambda e: e.dsize)
    nj = by["bossgc_laser.nj"]
    out, files = [], {}
    for k, path in enumerate(FORM_OUT, 1):
        ents = []
        for n in want:
            e = by[n]
            if form_of(n) not in (0, k):
                stand = nj if n.endswith(".nj") else njm
                e = copy.copy(stand)
                e.name = n
                if n.endswith(".nj"):                    # doublure sans textures
                    e.tex, e.tex_dsize = b"", 0
            ents.append(e)
        if max(max(e.dsize, e.tex_dsize) for e in ents) > zone168.enemy168.TEX_BUFFER:
            raise SystemExit(f"{path} : une entrée dépasse le tampon du jeu")
        arc.entries = ents
        data = bml.write(arc, False)
        back = bml.read(data, False).entries
        if [(e.name, e.payload(), e.texture()) for e in back] != [(e.name, e.payload(), e.texture()) for e in ents]:
            raise SystemExit(f"{path} : relecture différente")
        heap, vram = sum(e.dsize for e in ents), sum(e.tex_dsize for e in ents)
        say(f"forme {k} : {path} {len(data)} octets ({heap} en mémoire, {vram} de textures)")
        out.append((heap, vram))
        files[path] = data
    return files


def sectors(ob, n, floors):
    """Couronne du tube : un seul modèle autour de la caméra, jamais hors écran. Rendue en morceaux frères (`n` secteurs
    d'angle, `floors` étages), chacun avec sa sphère. Les points restent dans le repère de l'anneau : le dessin compilé du DC
    ignore la position des objets."""
    import math
    from convert import gj                              # noqa: E402
    md, A, cells = ob.model, gj.ATTR_POS, {}
    if ob.child or ob.sibling or any(ob.pos) or any(ob.ang) or any(x != 1.0 for x in ob.scl):
        raise SystemExit("tube : objet simple attendu")
    P = md.values[A]

    def cell(verts):
        x, y, z = (sum(P[v[A]][i] for v in verts) / len(verts) for i in range(3))
        return int(math.atan2(z, x) / (2 * math.pi) * n + n) % n, min(floors - 1, max(0, int((y / 800 + 0.5) * floors)))
    meshes = [(0, me) for me in md.opaque] + [(1, me) for me in md.trans]
    for i, (_t, me) in enumerate(meshes):
        for kind, verts in me.prims:
            q = [P[v[A]] for v in verts]
            dx, dy, dz = (max(c[k] for c in q) - min(c[k] for c in q) for k in range(3))
            if kind != 0x90 and max(dx, dz) < 450 and dy < max(450, 808 / floors):
                cells.setdefault(cell(verts), {}).setdefault(i, ([], []))[0].append((kind, verts))
                continue
            for t in gj.prim_triangles(kind, verts):    # fait le tour de l'anneau : triangle par triangle, recousus ensuite
                cells.setdefault(cell(t), {}).setdefault(i, ([], []))[1].extend(t)
    out = []
    for g, by in sorted(cells.items()):
        m = gj.Model((md.off, g))
        m.arrays, m.fmts, m.values = md.arrays, getattr(md, "fmts", {}), md.values
        for i, (strips, loose) in sorted(by.items()):
            k = gj.Mesh()
            k.params, k.state = meshes[i][1].params, meshes[i][1].state
            k.prims = strips + ([(0x90, loose)] if loose else [])
            (m.trans if meshes[i][0] else m.opaque).append(k)
        used = [P[v[A]] for me in m.opaque + m.trans for pr in me.prims for v in pr[1]]
        m.center = tuple((min(q[i] for q in used) + max(q[i] for q in used)) / 2 for i in range(3))
        m.radius = max(math.dist(q, m.center) for q in used)
        o = gj.Obj((ob.off, g))
        o.model, o.flags = m, ob.flags
        o.pos, o.ang, o.scl = ob.pos, ob.ang, ob.scl
        out.append(o)
    for a, b in zip(out, out[1:]):
        a.sibling = b
    return out


def tube(gc, work, say):
    """Tube du GC, ses textures (GVM) jointes au premier modèle, comme le décor de la phase 172."""
    from convert import bml, gj, gj2nj, nj, prs          # noqa: E402
    tmp, pvm = work / "conv_tube193.bml", work / "tube193.pvm"
    for src, dst in ((TUBE_SRC, tmp), (TUBE_TEX, pvm)):
        zone152.cli("conv", gc / src, dst, "--log", str(dst) + ".log.json")
    arc, tex = bml.read(tmp.read_bytes(), False), pvm.read_bytes()
    src = bml.read((gc / TUBE_SRC).read_bytes()).entries
    for k, cut in SECTORS.items():
        parts = sectors(gj.read(src[k].payload()).root, *cut)
        cnk, ptrs = gj2nj.convert_tree(parts[0], gj2nj.Opts(stitch="best"))
        x = gj2nj._iff("NJCM", cnk) + gj2nj._iff("POF0", nj.pof0_encode(ptrs))
        arc.entries[k].data, arc.entries[k].dsize = prs.compress(x), len(x)
        say(f"tube, {src[k].name} : {len(parts)} morceaux, sphères de {max(o.model.radius for o in parts):.0f} au plus")
    for e in arc.entries:
        if e.name.endswith(".gj"):
            e.name = e.name[:-3] + ".nj"
    first = arc.entries[0]
    x = first.payload()
    if x[:4] != b"NJCM":
        raise SystemExit(f"{TUBE_SRC} : premier modèle {x[:4]}, attendu NJCM seul")
    x = zone163.njtl(tex) + x
    first.tex, first.tex_dsize, first.data, first.dsize = prs.compress(tex), len(tex), prs.compress(x), len(x)
    want = descriptor("plot193.cpp", "tube_model_names[")
    if want != [e.name for e in arc.entries]:
        raise SystemExit(f"{TUBE_OUT} : entrées {[e.name for e in arc.entries]}, descripteur {want}")
    if max(max(e.dsize, e.tex_dsize) for e in arc.entries) > zone168.enemy168.TEX_BUFFER:
        raise SystemExit(f"{TUBE_OUT} : une entrée dépasse le tampon du jeu")
    data = bml.write(arc, False)
    say(f"tube : {TUBE_SRC} et {TUBE_TEX} -> {TUBE_OUT} {len(data)} octets ({sum(e.dsize for e in arc.entries)} en mémoire, "
        f"{len(tex)} de textures)")
    return {TUBE_OUT: data}


def lots():
    return [_load(n) for n in LOTS if n[-1] in DONE]


def plot_se():
    """Sons GC du contrôleur (ligne « @se193 » de plot193.cpp), dans l'ordre de leurs ids DC."""
    s = (BOSS / "plot193.cpp").read_text(encoding="utf-8")
    return [int(x, 16) for x in re.search(r"@se193 ([0-9a-fA-Fx ]+)", s)[1].split()]


def sounds(gc, iso, say):
    """SE_BOSS01.MLT du DC, plus les sons du contrôleur et des lots, chacun à ses ids."""
    from convert import mlt, musyx, sebank               # noqa: E402
    m = mlt.parse(iso.read_file(SE_BASE))
    e168 = zone168.enemy168
    s = m.bank(e168.SE_BANK).sosb
    # banque 3 : sons du Dragon du DC (0x30000..0x3001F), jamais joués dans l'arène ; tous pointent sur le plus court
    small = min(range(len(s.chunks)), key=lambda i: len(s.chunks[i]))
    keep = next(e for e in s.entries if e.chunk == small)
    before = sum(map(len, s.chunks))
    for e in s.entries:
        if e.chunk is not None:
            e.raw[:] = keep.raw
            e.chunk = 0
    s.chunks = [b"\x80" * len(s.chunks[small])]          # échantillon muet (ADPCM : pas alternés + et -)
    say(f"sons : banque 3 de {SE_BASE} vidée ({before} -> {len(s.chunks[0])} octets d'échantillons)")
    pad = keep
    while len(s.entries) < SE_FIRST:
        e = mlt.Sosp(bytes(pad.raw))
        e.chunk = pad.chunk
        s.entries.append(e)
    se_set = _load("enemy193c").find_sound_set(gc)      # jeu GC de la zone 0x1F
    rows = sebank.add_gc_sounds(m, e168.SE_BANK, musyx.read_sound_bin((gc / "sound.bin").read_bytes()),
                                musyx.GameTables((gc / e168.DOL).read_bytes()), plot_se(), se_set, pitch=e168.SE_PITCH)
    ids = [int(r["dc_id"], 16) for r in rows]
    if ids != list(range(0x30000 | SE_FIRST, (0x30000 | SE_FIRST) + len(plot_se()))):
        raise SystemExit(f"sons du contrôleur : ids {[hex(i) for i in ids]}")
    say("sons du contrôleur : " + ", ".join(f"{r['dc_id']} <- GC {r['game_id']}" for r in rows))
    for lot in lots():
        lot.add_sounds(m, gc, say)
    if "a" in DONE:                                      # RAM son : sons de la forme 1 rendus muets (rapport du lot 193a)
        ids = _load("enemy193a").se_ids()
        for g in SILENT_A:
            e = s.entries[0x38 + ids.index(g)]
            e.raw[:] = keep.raw
            e.chunk = 0
        used = sorted({e.chunk for e in s.entries if e.chunk is not None})
        remap = {c: i for i, c in enumerate(used)}
        s.chunks = [s.chunks[c] for c in used]
        for e in s.entries:
            if e.chunk is not None:
                e.chunk = remap[e.chunk]
        say(f"sons muets de la forme 1 : {', '.join(f'{g:#x}' for g in SILENT_A)}")
    out = mlt.build(m)
    end = mlt.aica_end(mlt.parse(out))
    say(f"sons : {SE_OUT} = SE_BOSS01.MLT + ceux d'Olga Flow ; fin AICA {end:#x} (limite {zone154.AICA_LIMIT:#x})")
    if end > zone154.AICA_LIMIT:
        raise SystemExit("sons d'Olga Flow : trop de RAM son")
    return out


def models(base):
    def run(gc, iso, work, say):
        out = base(gc, iso, work, say)
        more = {}
        for lot in lots():
            if hasattr(lot, "selftest") and not lot.selftest(work, say):
                raise SystemExit(f"essai de {lot.__name__} en échec")
            if hasattr(lot, "convert_models"):
                more.update(lot.convert_models(gc, work, say))
            if hasattr(lot, "gc_data"):                  # écrit work/gc_data193a.cpp ou gc_data193b.cpp
                lot.gc_data(gc, work, say)
        c = _load("enemy193c")
        (work / "gc_data193c.cpp").write_text(c.gc_data_source((gc / c.PART_AREA).read_bytes(),
                                                               (gc / c.PART_COMMON).read_bytes(), say), encoding="utf-8")
        more.update(forms(gc, work, say))
        more.update(tube(gc, work, say))
        more.update(effects(gc, say))
        more.update(cameras(gc, iso, say))
        more[SE_OUT] = sounds(gc, iso, say)
        for f in ADX:
            more["/PSO/" + f.upper()] = (gc / f).read_bytes()
        zone167.EXTRA_FILES.update(more)
        return out
    return run


def cameras(gc, iso, say):
    """Les quatre motions de Bo06OpCam.rel (lot 193c), au format du BML de caméra du DC."""
    return _load("enemy193c").cameras(gc, iso.read_file(CAM_TEMPLATE), say)


# ---- placements du jeu libre ----------------------------------------------------------------------------------
def rules(base):
    def run(floor):
        r = base(floor)
        if floor == FLOOR:                               # jeu hors ligne GC : sortie vers la fin de l'épisode (0x02BC)
            # la sortie est dans la section 1 (salle 2, origine -10000) : sa position GC est déjà la bonne
            r = {**r, **{t: (None, "drop") for t in DROPPED}, ENDING_WARP: r[0x0201]}
        if floor == SEASIDE:
            kind, warp = r[0x0201]

            def to_olga(x):                              # fin de la Côte (paramètre 6 à 0) : l'arène ; l'arrivée : le CCA
                end = struct.unpack_from("<i", x, 0x3C)[0] == 0      # lu avant warp(), qui l'efface
                warp(x)
                if end:
                    struct.pack_into("<i", x, 0x34, FLOOR)
            r = {**r, 0x0201: (kind, to_olga)}
        return r
    return run


def module_sources(work, gc=None):
    """Sources du module : contrôleur, puis chaque lot (sa core.json), et les données GC générées dans `work`."""
    out = [f"ext/enemy193/{s}" for s in json.loads((BOSS / "core.json").read_text())["sources"]]
    for x in "abc":
        p = EP2 / "ext" / f"enemy193{x}" / "core.json"
        if x in DONE:
            out += [f"ext/enemy193{x}/{s}" for s in json.loads(p.read_text())["sources"]]
    for x in "abc":                                      # doublure de chaque lot absent
        if x not in DONE:
            out.append(f"ext/enemy193/lots_stub_{x}.cpp")
    if "a" not in DONE:                                  # traîne : écrite par le lot 193a (zanzo193.cpp)
        out.append("ext/enemy193/zanzo_stub.cpp")
    if "c" in DONE:
        out.append(str(pathlib.Path(work) / "gc_data193c.cpp") if gc else "ext/enemy193c/ptcl_dc.cpp")
    for x in "ab":                                       # sans disque GC : paramètres de combat du DC (repli)
        if not gc and x in DONE:
            out.append(f"ext/enemy193{x}/bp_dc.cpp")
    for x in "ab":                                       # données GC des formes, si leur outil en écrit
        if gc and x in DONE and hasattr(_load(f"enemy193{x}"), "gc_data"):
            out.append(str(pathlib.Path(work) / f"gc_data193{x}.cpp"))
    return out


def enemy_table(work):
    p = work / "zone154_tables.cpp"
    s = p.read_text(encoding="utf-8")
    end = "    { 0xFFFF, 0, 250000.0f, 0 },\n"
    s, n = re.subn(r"ext154_enemy_create\[ENE_TEMPLE \+ (\d+)\]",
                   lambda m: f"ext154_enemy_create[ENE_TEMPLE + {int(m[1]) + 1}]", s)
    if n != 1 or s.count(end) != 1 or s.count("struct CE154 {") != 1:
        raise SystemExit("zone154_tables.cpp : table des ennemis inattendue")
    s = s.replace(end, f"    {{ {OLGA:#x}, (unsigned long)ext193_plot_create, 250000.0f, {CHILDREN} }},\n" + end)
    s = s.replace("struct CE154 {", "void *ext193_plot_create(void *rec);\nstruct CE154 {")
    p.write_text(s, encoding="utf-8")
    zone154.CREATE = zone154.CREATE + [(OLGA, "ext193_plot_create", CHILDREN)]


def floors(work):
    """ext/zone190 avec l'étage 0xD ouvert (variante 18), copié dans `work` : les phases 190 à 192 restent sans arène."""
    src = (zone190.EXT / "zone190.cpp").read_text(encoding="utf-8")
    old = "{ 6, 1, 1, 9 }, { 0, 0, 0, 10 }, { 7, 1, 1, 3 },"
    new = f"{{ 6, 1, 1, 9 }}, {{ {VARIANT}, 1, 1, 10 }}, {{ 7, 1, 1, 3 }},"
    if src.count(old) != 1:
        raise SystemExit("zone190.cpp : table des étages inattendue")
    w = pathlib.Path(work)
    (w / "zone190_193.cpp").write_text(src.replace(old, new), encoding="utf-8")
    man = json.loads((zone190.EXT / "core.json").read_text(encoding="utf-8"))
    man["sources"] = [str(w / "zone190_193.cpp")]
    man["comment"] = "généré par tools/dc/zone193.py : " + man["comment"]
    (w / "zone190_193.json").write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    i = zone154.INCLUDES.index(zone190.EXT / "core.json")
    zone154.INCLUDES[i] = w / "zone190_193.json"


SPLIT = "1200,600"        # phase 338 : objets de la salle 2 au-dessus de 1200 points, en morceaux de 600 (hors champ, écartés)


def configure(work, gc=None):
    zone192.MODULES[MODULE] = module_sources(work, gc)
    zone192.configure(work, gc)
    zone154.ZONE_WORDS["area_table"].update({"1": "&ext193_area_init", "2": "&ext193_area_release"})
    zone154.ZONE_WORDS["area_load_demo_camera_models_table"]["0"] = "&ext193_demo_entries"
    zone154.INCLUDES += [EXT / "core.json", BOSS / "core.json"]
    for x in "abc":
        p = EP2 / "ext" / f"enemy193{x}" / "core.json"
        if x in DONE:
            zone154.INCLUDES.append(p)
    cores = [BOSS / "core.json"] + [EP2 / "ext" / f"enemy193{x}" / "core.json" for x in "abc"]
    covered = {f"ext/{c.parent.name}/{x}" for c in cores if c.parent.name[-1] in DONE + "3" for x in json.loads(c.read_text())["sources"]}
    extra = [s for s in zone192.MODULES[MODULE] if s not in covered]
    p = pathlib.Path(work) / "extra193.json"                # doublures et données générées, liées dans le module
    p.write_text(json.dumps({"name": "zone193-extra", "comment": "généré par tools/dc/zone193.py", "base": "8CF80000",
                             "limit": "8CFFFC00", "stub_at": "8C296D00",
                             "sources": [s if s.startswith("/") else str(EP2 / s) for s in extra]}, indent=1) + "\n")
    zone154.INCLUDES.append(p)
    zone154.EXTRA_MAPS, zone154.LIGHT_ZONES = zone154.EXTRA_MAPS + [(MAP, MAP)], zone154.LIGHT_ZONES + [LIGHT]
    if len(zone154.LIGHT_ZONES) != VARIANT + 1:
        raise SystemExit(f"variante {VARIANT} attendue, {len(zone154.LIGHT_ZONES) - 1} trouvée")
    zone154.MAP_ARGS[MAP] = ("--split-direct", SPLIT, "--split-big", SPLIT)
    zone154.NO_SKY.add(MAP)                               # pas de ciel (fichiers S) sur GC
    zone154.TYPES[OLGA], zone154.VARIANTS[OLGA, 0], zone154.INSTANCE[OLGA] = "Olga Flow", "Olga Flow", INSTANCE
    enemy_table(work)
    floors(work)
    zone190.MAPS[FLOOR] = (VARIANT, [MAP])
    zone190.READY.add(FLOOR)
    zone190.rules = rules(zone190.rules)
    if gc:
        zone154.EXTRA_MODELS = models(zone154.EXTRA_MODELS)


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone193-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
