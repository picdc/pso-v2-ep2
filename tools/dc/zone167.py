#!/usr/bin/env python3
"""Phase 167 (docs/dc/279-jungle-est-cote.md) : Jungle Est et Côte, dans une deuxième quête, avec Mericarol et Gi Gue.

  python3 -I tools/dc/zone167.py build --cdi CDI --gc-files DIR --gdi DIR [--work DIR]
  python3 -I tools/dc/zone167.py selftest --work DIR

Reprend tools/dc/zone166.py, dont la quête ne change pas. Deux variantes de carte de plus dans la zone 0x12
(map_jungle03_00, map_jungle05_00), six jeux de placements hors ligne. Il ne reste que deux étages libres : ces parcours
vont dans une quête à eux, ajoutée au menu de la guilde. Les ennemis propres à une carte ne sont chargés que là.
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


zone166 = _load("zone166")
zone165, zone164, zone161, zone154, zone152 = (zone166.zone165, zone166.zone164, zone166.zone161, zone166.zone154,
                                               zone166.zone152)
zone163, zone144, enemy154b = zone164.zone163, zone164.zone144, zone164.enemy154b
enemy167a, enemy167b = _load("enemy167a"), _load("enemy167b")

EXT = EP2 / "ext" / "zone167"
MAPS = [("map_jungle03", "map_jungle03_00"), ("map_jungle05", "map_jungle05_00")]      # variantes 4 et 5
LIGHTS = [0x19, 0x1B]
SPLIT_BIG = "1200,400"                                 # docs/dc/429-nappe-jungle-est.md
EAST = [(f, 4, "map_jungle03_00", f"map_jungle03_0{k}_off") for k, f in enumerate((0x11, 0x10, 0x0A))]
COAST = [(f, 5, "map_jungle05_00", f"map_jungle05_0{k}_off") for k, f in enumerate((0x09, 0x08, 0x07))]
AREAS = [("Jungle East", 3), ("Seaside", 3)]
TYPES = {0xD6: "Mericarol / Merikle / Mericus", 0xDA: "Gi Gue"}
VARIANTS = {(0xD6, 0): "Mericarol", (0xD6, 1): "Merikle", (0xD6, 2): "Mericus", (0xDA, 0): "Gi Gue"}
INSTANCE = {0xD6: 0x460, 0xDA: 0x474 + 0x20 + 0x58}
CREATE = [(0xD6, "ext167b_mericarol_create", 0), (0xDA, "ext167a_gigue_create", 0)]
ASSETS = ["ext167_mericarol", "ext167_coast"]
WOOD = 0x0213
MERI_BANK, MERI_FIRST = enemy167b.SE_FIRST >> 16, enemy167b.SE_FIRST & 0xFFFF
QUEST = zone144.Quest(name="zone167", title="Ep.II eastern jungle",
                      short="Episode II on the DC:\nJungle East and\nSeaside.",
                      long=("Talk to the guard near\nthe telepipe gate to pick\nan area and a route. The\n"
                            "warp leads to the\nJungle East (phase 167)."))


def enemy_tables(work):
    """Tables d'ennemis de la phase 161, plus Mericarol et Gi Gue ; le Gibbles ne se charge que sur la Montagne."""
    p = work / "zone154_tables.cpp"
    s = p.read_text(encoding="utf-8")

    def sub(s, a, b, n=1):
        if s.count(a) != n:
            raise SystemExit(f"zone154_tables.cpp : {a!r} trouvé {s.count(a)} fois")
        return s.replace(a, b)
    s = sub(s, "ext154_enemy_create[ENE_TEMPLE + 6]", f"ext154_enemy_create[ENE_TEMPLE + {6 + len(CREATE)}]")
    s = sub(s, "ext154_enemy_assets[ASSET_TEMPLE + 6]", f"ext154_enemy_assets[ASSET_TEMPLE + {6 + len(ASSETS)}]")
    s = sub(s, "(unsigned long)ext154a_gibbles_load_assets, (unsigned long)ext154a_gibbles_release_assets",
            "(unsigned long)ext167_gibbles_load_assets, (unsigned long)ext167_gibbles_release_assets")
    s = sub(s, "    { 0xFFFF, 0, 250000.0f, 0 },\n",
            "".join(f"    {{ {t:#x}, (unsigned long){f}, 250000.0f, {k} }},\n" for t, f, k in CREATE)
            + "    { 0xFFFF, 0, 250000.0f, 0 },\n")
    s = sub(s, "    { 0, 0 },\n", "".join(f"    {{ (unsigned long){a}_load_assets, (unsigned long){a}_release_assets }},\n"
                                          for a in ASSETS) + "    { 0, 0 },\n")
    decl = "".join(f"void *{f}(void *rec);\n" for _t, f, _k in CREATE)
    decl += "".join(f"void {a}_load_assets(void);\nvoid {a}_release_assets(void);\n" for a in ["ext167_gibbles"] + ASSETS)
    s = sub(s, "struct CE154 {", decl + "struct CE154 {")
    p.write_text(s, encoding="utf-8")


def data_manifest(work):
    """Sources tirées du disque GC (combat, particules), écrites par models()."""
    p = work / "data167.json"
    p.write_text(json.dumps({"name": "zone167-data", "comment": "généré par tools/dc/zone167.py", "base": "8CF80000",
                             "limit": "8CFFFC00", "stub_at": "8C296D00",
                             "sources": [str(work / "gc_data167a.cpp"), str(work / "gc_data167b.cpp")]}) + "\n")
    return p


def models(base):
    def run(gc, iso, work, say):
        if not enemy167a.selftest(work, say) or not enemy167b.selftest_all(work, say):
            raise SystemExit("essai d'un ennemi de la phase 167 en échec")
        out = base(gc, iso, work, say)
        out.update(enemy167a.convert_models(gc, work, say))
        (work / "gc_data167a.cpp").write_text(enemy167a.gc_data_source(
            (gc / enemy167a.BP_FILE).read_bytes(), (gc / enemy167a.PARTICLES).read_bytes(), say), encoding="utf-8")
        enemy167b.build_data(work, gc, "low", enemy167b.KEYS, say)
        out["/PSO/" + enemy167b.DC_BML] = (work / enemy167b.DC_BML).read_bytes()
        return out
    return run


def meri_sounds(base):
    """Sons du Mericarol dans la banque 4, après le nid : la banque 3 est pleine (numéros jusqu'à 0x7F)."""
    def run(mlt, m, gt, groups, tpl, say):
        from convert import sebank                      # noqa: E402
        done = base(mlt, m, gt, groups, tpl, say)
        rows = sebank.add_gc_sounds(m, MERI_BANK, groups, gt, enemy167b.se_ids(), enemy167b.SE_SET,
                                    pitch=enemy167b.SE_PITCH)
        ids = [int(r["dc_id"], 16) for r in rows]
        if ids != list(range(enemy167b.SE_FIRST, enemy167b.SE_FIRST + len(ids))) or ids[-1] & 0xFFFF > 0x7F:
            raise SystemExit(f"sons du Mericarol : ids {[hex(i) for i in ids]}")
        say(f"  banque {MERI_BANK} : {len(rows)} sons du Mericarol, {ids[0]:#x}..{ids[-1]:#x}")
        return done | {MERI_BANK}
    return run


def append_menu(rel, q):
    """QtOffTitleList avec une entrée de plus, juste après celle de la première quête."""
    root = zone144.rel_root(rel)
    ptr, count = struct.unpack_from("<2I", rel, root)
    if ptr != 0 or root != count * 0x1D8:
        raise SystemExit(f"QtOffTitleList : table {ptr:#x}, racine {root:#x}, {count} entrées")
    name = lambda i: rel[i * 0x1D8 + 0x1C0:i * 0x1D8 + 0x1D0].split(b"\0")[0]      # noqa: E731
    hit = [i for i in range(count) if name(i) == zone154.QUEST.name.encode()]
    if len(hit) != 1 or count + 1 > 64:
        raise SystemExit(f"QtOffTitleList : {zone154.QUEST.name} trouvée {len(hit)} fois, {count} entrées")
    k = hit[0] + 1
    e = (zone144.text(q.title, 0x20) + zone144.text(q.short, 0x80) + zone144.text(q.long, 0x120)
         + zone144.text(q.name, 0x10) + struct.pack("<hhI", -1, -1, 0))
    from convert import rel as relmod                   # noqa: E402
    body = rel[:k * 0x1D8] + e + rel[k * 0x1D8:root] + struct.pack("<2I", 0, count + 1)
    return relmod.build(body, [root + 0x1D8], root + 0x1D8, False), k


class Second:
    """Réglages de la deuxième quête, le temps d'un appel."""
    KEYS = [(zone164, "ROUTES", lambda: EAST + COAST), (zone166, "AREAS", lambda: AREAS), (zone154, "QUEST", lambda: QUEST)]

    def __enter__(self):
        self.old = [(o, k, getattr(o, k)) for o, k, _ in self.KEYS]
        for o, k, v in self.KEYS:
            setattr(o, k, v())

    def __exit__(self, *_a):
        for o, k, v in self.old:
            setattr(o, k, v)


class Patched:
    """Le disque, avec des fichiers déjà changés."""
    def __init__(self, iso, files):
        self.iso, self.repl, self.files = iso, files, iso.files

    def read_file(self, p):
        return self.repl[p] if p in self.repl else self.iso.read_file(p)


EXTRA_FILES = {}                     # autres fichiers du disque, hors du calcul de mémoire de la jungle


def quest_files(S, iso, rom, mapdir, say):
    add, rep = zone164.quest_files(S, iso, rom, mapdir, say)
    real, menu = zone144.patch_menu, {p: append_menu(b, QUEST) for p, b in rep.items()}
    with Second():
        zone144.patch_menu = lambda b, q: (b, -1)
        try:
            more, _ = zone164.quest_files(S, Patched(iso, rep), rom, mapdir, say)
        finally:
            zone144.patch_menu = real
    if set(more) & set(add):
        raise SystemExit("les deux quêtes ont un fichier en commun")
    say(f"menu de la guilde : {QUEST.name} au rang {sorted({k for _b, k in menu.values()})}")
    add.update(more)
    add.update(EXTRA_FILES)
    return add, {p: b for p, (b, _k) in menu.items()}


def check_quest(iso, rom, S, say):
    ok = zone164.check_quest(iso, rom, S, say)
    with Second():
        ok &= zone164.check_quest(iso, rom, S, say)
    return ok


def configure(work, gc=None):
    zone163.SRCS = zone163.SRCS + [EXT / "zone167.cpp"]
    zone166.configure(work, gc)
    zone154.EXTRA_MAPS, zone154.LIGHT_ZONES = zone154.EXTRA_MAPS + MAPS, zone154.LIGHT_ZONES + LIGHTS
    zone154.MAP_ARGS[MAPS[0][1]] = ("--split-big", SPLIT_BIG)      # phase 309 : nappe de reflets
    zone154.TYPES.update(TYPES)
    zone154.VARIANTS.update(VARIANTS)
    zone154.INSTANCE.update(INSTANCE)
    zone154.CREATE = zone154.CREATE + CREATE
    zone154.ASSETS = [a.replace("ext154a_gibbles", "ext167_gibbles") for a in zone154.ASSETS] + ASSETS
    zone154.OBJ_CREATE = zone154.OBJ_CREATE + [(WOOD, "ext167_wood_create")]
    zone152.OBJECTS[WOOD] = (WOOD, "keep")
    zone154.EXTRA_SE = zone154.EXTRA_SE + [(g, "Gi Gue") for g in enemy167a.se_ids()]
    zone154.EDIT_MLT, zone154.EXTRA_MODELS = meri_sounds(zone154.EDIT_MLT), models(zone154.EXTRA_MODELS)
    zone154.QUEST_FILES, zone154.QUEST_CHECK = quest_files, check_quest
    enemy_tables(work)
    zone154.INCLUDES.append(EXT / "core.json")
    kind = "core.json" if gc else "ext.json"            # ext.json : la classe et ses données de repli
    zone154.INCLUDES += [EP2 / "ext" / d / kind for d in ("enemy167a", "enemy167b")]
    if gc:
        zone154.INCLUDES.append(data_manifest(work))


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone167-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
