#!/usr/bin/env python3
"""Phase 215 (docs/dc/333-fonds-marins-ennemis.md) : Sinow Zoa / Zele (0xE0) et Deldepth (0xDB) dans les Fonds marins.

  python3 -I tools/dc/zone215.py build --cdi IMAGE.cdi --gdi DIR/disc.gdi --gc-files DIR [--work DIR]

Reprend tools/dc/zone230.py (Dolmolm, qui reprend zone199.py) ; ext215_area_init / _release enrobent celles de la 230. Les deux familles réécrites aux phases 213 (ext/enemy213) et 214 (ext/enemy214) passent de LATER
à LIVE : leurs placements GC restent aux étages 10 et 11.

- Code : un module, ZONE215_CODE.BIN (mécanisme de la phase 192, docs/dc/312-modules.md), chargé par ext/zone215 à l'entrée
  des Fonds marins seulement. Il contient les classes, leurs fiches GC (gc_data213.cpp, gc_data214.cpp) et rien d'autre.
- 0xE0 : Epsilon dans la Tour, Sinow Zoa aux Fonds marins. La table de création vise ext215_e0_create (aiguillage par la
  variante). Les fiches des Fonds marins portent 0 enfant (la table dit 4, pour l'Epsilon des quêtes).
- Modèles : /PSO/ZONE213_ZOA.BML et /PSO/ZONE214_DELD.BML (complets, clés de motion réduites 0x80 ; 0,05). Celui de
  Deldepth n'est chargé qu'en haut (étage 10) : le bas n'en a pas au GC.
- Sons : dans SE_TOWER.MLT (la banque des Fonds marins, ext/zone199). Zoa : banque 3, 0x50..0x56 (muettes) ; Deldepth :
  banque 4, 0x24..0x27 (à la suite). SE_BASE défini en tête d'une copie de zoa.cpp et de deldepth.cpp (dossier de travail).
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


zone230 = _load("zone230")
zone199 = zone230.zone199
zone154, zone161, zone167, zone184, zone190 = zone199.zone154, zone199.zone161, zone199.zone167, zone199.zone184, zone199.zone190
zone175 = zone199.zone175
enemy213, enemy214 = _load("enemy213"), _load("enemy214")

EXT = EP2 / "ext" / "zone215"
ZOA, DELD = 0xE0, 0xDB
NEW = {DELD: "Deldepth", ZOA: "Sinow Zoa"}
MODULE = "ZONE215_CODE"                                  # nom aussi dans ext/zone215/zone215.cpp
E0_CREATE = "ext215_e0_create"
CREATE = [(DELD, "ext214_deldepth_create", 0)]           # 0xE0 a déjà sa ligne (Epsilon, 4 enfants) : elle passe par l'aiguillage
INSTANCE = {DELD: 0x3F8 + 0x24 + 0x2C + 0x2C}            # objet, contrôleur, animateur, sphère (doc 332)
VARIANTS = {(ZOA, 0): "Epsilon / Sinow Zoa", (ZOA, 1): "Sinow Zele", (DELD, 0): "Deldepth"}   # 0xE0 p6 0 : Tour ou Fonds marins
# clés de motion réduites pour les deux (0x80 ; 0,05, comme la phase 213) : le code du module passe au tas (doc 333)
ZOA_KEYS, DELD_MODEL, DELD_KEYS = enemy213.KEYS, "full", enemy213.KEYS

# ---- sons : SE_TOWER.MLT, partage validé par la coordination. Banque 3 : 0x00..0x43 Tour, 0x58..0x5F Gibbles, 0x60..0x65
# Dolmolm (phase 230), 0x66..0x6F Morfos (Lieux, à venir), 0x70..0x74 objets, 0x76..0x7F Gi Gue ; muettes pour nous :
# 0x50..0x57 et 0x75. Sinow Zoa / Zele : 0x50..0x56 (entrées muettes remplacées, méthode de zone230.sounds).
# Deldepth : banque 4, à la suite (comme le Mericarol de la phase 167) : 0x40024..0x40027.
SE_AREA = enemy213.SE_AREA                               # jeu GC des Fonds marins (zones 28 et 29)
ZOA_SE, DELD_SE = 0x30050, 0x40024
SE_MUTED = [*range(0x50, 0x58), 0x75]                    # banque 3 : muettes laissées aux Fonds marins


def se_lots():
    """[(nom, premier numéro, ids GC)] ; places vérifiées : muettes de la banque 3, ou à la suite en banque 4."""
    lots = [("Sinow Zoa", ZOA_SE, enemy213.se_ids()), ("Deldepth", DELD_SE, [int(x, 0) for x in enemy214.tag("se214")])]
    zoa = [(ZOA_SE & 0xFFFF) + i for i in range(len(lots[0][2]))]
    deld = (DELD_SE & 0xFFFF) + len(lots[1][2]) - 1
    if ZOA_SE >> 16 != 3 or not set(zoa) <= set(SE_MUTED) or DELD_SE >> 16 != 4 or deld > 0x7F:
        raise SystemExit(f"sons des Fonds marins : {[(n, hex(b), len(ids)) for n, b, ids in lots]}")
    return lots


def bank_view(t, b):
    """[(réglages, octets de l'échantillon)] de la banque b, sans l'adresse AICA de l'échantillon (+4 bits 0..6, +6) : la banque 4
    se déplace quand la banque 3 grandit. Comparaison indépendante de la numérotation des échantillons."""
    S = t.bank(b).sosb
    return [(bytes(e.raw[:4]) + struct.pack("<H", e.reg0 & ~0x7F) + bytes(e.raw[8:]),
             None if e.chunk is None else bytes(S.chunks[e.chunk])) for e in S.entries]


def sounds(base):
    """Ajoute les sons des deux familles à SE_TOWER.MLT (faite par zone184.sounds, complétée par zone230.sounds) : la banque 3
    seulement à la place d'entrées muettes, la banque 4 à la suite ; tout le reste relu identique (Tour, Dolmolm)."""
    def run(mlt, m, gt, groups, tpl, say):
        done = base(mlt, m, gt, groups, tpl, say)
        from convert import aica, sebank                 # noqa: E402
        old = zone167.EXTRA_FILES[zone184.SE_OUT]
        t, t0 = mlt.parse(old), mlt.parse(old)
        before = {b: bank_view(t0, b) for b in (3, 4)}
        S3 = t.bank(3).sosb
        mute = S3.entries[SE_MUTED[-1]].chunk
        if any(S3.entries[k].chunk != mute for k in SE_MUTED):
            raise SystemExit("SE_TOWER.MLT : entrées 0x50..0x57, 0x75 non muettes")
        if len(t.bank(4).sosb.entries) != DELD_SE & 0xFFFF:
            raise SystemExit(f"SE_TOWER.MLT : banque 4 à {len(t.bank(4).sosb.entries):#x} entrées, Deldepth attendu à {DELD_SE:#x}")
        sset = gt.area_set[SE_AREA]
        if gt.area_set[SE_AREA + 1] != sset:
            raise SystemExit("PsoV3.dol : Fonds marins haut et bas de jeux de sons différents")
        total, touched = 0, {3: set(), 4: set()}
        for name, first, ids in se_lots():
            bank, S = first >> 16, t.bank(first >> 16).sosb
            for i, g in enumerate(ids):
                sfx = gt.sfx_id(g, sset)
                if sfx is None:
                    raise SystemExit(f"son GC {g:#x} hors du jeu {sset}")
                pcm, rate, _ = sebank.gc_sfx_pcm(groups, sfx)
                pcm = aica.resample(pcm, rate, tpl.rate)
                pcm = pcm[:min(max(aica.active_length(pcm, 256), 1), 0xFFFF)]
                k = mlt.add_sample(S, tpl, pcm)
                at = (first & 0xFFFF) + i
                if bank == 3:
                    S.entries[at] = S.entries.pop(k)
                elif k != at:
                    raise SystemExit(f"banque 4 : entrée {k:#x}, attendue {at:#x}")
                touched[bank].add(at)
                total += len(S.chunks[-1])
            say(f"  sons {name} : {len(ids)} entrées de banque {bank}, {first:#x}..{first + len(ids) - 1:#x} (jeu GC {sset})")
        out = mlt.build(t)
        back = mlt.parse(out)
        end, old_end = mlt.aica_end(back), mlt.aica_end(t0)
        after = {b: bank_view(back, b) for b in (3, 4)}
        kept = all(after[b][k] == before[b][k] for b in (3, 4) for k in range(len(before[b])) if k not in touched[b])
        dolm = all(after[3][k] == before[3][k] for k in range(0x60, 0x66))
        say(f"sons : {zone184.SE_OUT} + Sinow Zoa / Zele et Deldepth ({total} octets d'échantillons) ; fin AICA {old_end:#x} -> "
            f"{end:#x} (limite {zone154.AICA_LIMIT:#x}, marge {zone154.AICA_LIMIT - end}) ; Tour et Dolmolm relus identiques : "
            f"{'oui' if kept and dolm else 'NON'}")
        if (end > zone154.AICA_LIMIT or mlt.build(back) != out or not kept or not dolm
                or len(after[3]) != len(before[3]) or len(after[4]) != len(before[4]) + len(touched[4])
                or [u.bank for u in back.units] != [u.bank for u in t0.units]):
            raise SystemExit("sons des Fonds marins : trop de RAM son, ou relecture différente")
        zone167.EXTRA_FILES[zone184.SE_OUT] = out
        return done                                      # banques de SE_JUNGLE changées : aucune ici
    return run


# ---------------------------------------------------------------------------------------------
# Placements
# ---------------------------------------------------------------------------------------------

def live():
    """Les deux familles passent de LATER à LIVE dans zone199 (le temps de la construction)."""
    for t in NEW:
        zone199.LIVE[t] = zone199.LATER.pop(t)


def no_children(enes, gc_e, name):
    """Fiches des Fonds marins : Sinow Zoa n'a pas d'enfant. zone154.children y écrirait 4 (l'Epsilon de la Tour)."""
    gc = [gc_e[i:i + 0x48] for i in range(0, len(gc_e) - 0x47, 0x48)]
    bad = [struct.unpack_from("<H", x, 6)[0] for x in gc if struct.unpack_from("<H", x)[0] == ZOA and struct.unpack_from("<H", x, 6)[0]]
    if bad:
        raise SystemExit(f"{name} : Sinow Zoa avec enfants dans la fiche GC {bad}")
    out = []
    for x in enes:
        if struct.unpack_from("<H", x)[0] == ZOA:
            x = bytearray(x)
            struct.pack_into("<H", x, 6, 0)
            x = bytes(x)
        out.append(x)
    return out


def describe(enes):
    """{type: [(salle, vague, x, z, param6)]} des deux familles."""
    out = {}
    for x in enes:
        t = struct.unpack_from("<H", x)[0]
        if t in NEW:
            room, wave = struct.unpack_from("<HH", x, 0xC)
            px, _py, pz = struct.unpack_from("<3f", x, 0x14)
            out.setdefault(t, []).append((room, wave, round(px), round(pz), struct.unpack_from("<h", x, 0x40)[0]))
    return out


DELD_LOW = {"map_seabed02_02"}                            # bas, carte _02 (phase 381) : modèle chargé, la carte est plus légère


def zone_set(base):
    def run(S, mapdir, floor, mp, name, enemy, say):
        objs, enes, evt = base(S, mapdir, floor, mp, name, enemy, say)
        if floor in zone199.FLOORS:
            enes = no_children(enes, S[enemy + "e.dat"], name)
            if floor != zone199.UPPER and mp not in DELD_LOW and DELD in describe(enes):
                raise SystemExit(f"{name} : Deldepth en bas ; ext/zone215 ne charge son modèle qu'en haut")
            for t, rows in sorted(describe(enes).items()):
                zele = sum(1 for r in rows if r[4] > 0) if t == ZOA else 0
                say(f"  {name} : {NEW[t]} {len(rows) - zele}" + (f", Sinow Zele {zele}" if t == ZOA else "") + " ; "
                    + " ".join(f"s{r[0]}v{r[1]}({r[2]},{r[3]}){'Z' if t == ZOA and r[4] > 0 else ''}" for r in rows))
        return objs, enes, evt
    return run


# ---------------------------------------------------------------------------------------------
# Table de création, modèles, module
# ---------------------------------------------------------------------------------------------

def enemy_table(work):
    """Deldepth à la fin de la table commune ; la ligne 0xE0 (Epsilon) passe par l'aiguillage."""
    zone175.enemy_table(work, zone175.Settings({"CREATE": [(t, 0, k) for t, _f, k in CREATE]}))
    p = pathlib.Path(work) / "zone154_tables.cpp"
    s = p.read_text(encoding="utf-8")
    subs = [(f"{{ {t:#x}, 0x00000000, ", f"{{ {t:#x}, (unsigned long){f}, ") for t, f, _k in CREATE]
    subs += [(f"{{ {ZOA:#x}, (unsigned long)ext184c_epsilon_create, ", f"{{ {ZOA:#x}, (unsigned long){E0_CREATE}, ")]
    subs.append(("struct CE154 {", "".join(f"void *{f}(void *rec);\n" for f in [f for _t, f, _k in CREATE] + [E0_CREATE])
                 + "struct CE154 {"))
    for a, b in subs:
        if s.count(a) != 1:
            raise SystemExit(f"zone154_tables.cpp : {a!r} trouvé {s.count(a)} fois")
        s = s.replace(a, b)
    p.write_text(s, encoding="utf-8")
    n = len(zone154.CREATE) - len(CREATE)
    old = [(t, f, k) for t, f, k in zone154.CREATE[:n]]
    if [(f, k) for t, f, k in old if t == ZOA] != [("ext184c_epsilon_create", 4)]:
        raise SystemExit(f"table de création : ligne 0xE0 inattendue {[x for x in old if x[0] == ZOA]}")
    zone154.CREATE = [(t, E0_CREATE if t == ZOA else f, k) for t, f, k in old] + CREATE


def se_source(work, ext, name, se):
    """Copie de ext/NAME avec SE_BASE défini en tête (places de la phase 215) ; ses en-têtes par un lien vers ext/include."""
    d = pathlib.Path(work) / "src215" / name.split(".")[0]
    d.mkdir(parents=True, exist_ok=True)
    inc = d / "include"
    if inc.is_symlink() or inc.exists():
        inc.unlink()
    inc.symlink_to(ext / "include")
    p = d / name
    p.write_text(f"#define SE_BASE {se:#x}                           // phase 215 : SE_TOWER.MLT (docs/dc/333)\n"
                 + (ext / name).read_text(encoding="utf-8"), encoding="utf-8")
    return p


def deldepth_source(work):
    return se_source(work, enemy214.EXT, "deldepth.cpp", DELD_SE)


def zoa_source(work):
    return se_source(work, enemy213.EXT, "zoa.cpp", ZOA_SE)


def module_sources(work, gc):
    """Sources du module : classes, fiches de combat (GC, ou repli sans disque)."""
    w = pathlib.Path(work)
    return [str(zoa_source(work)), str(enemy213.EXT / "bp213.cpp"),
            str(w / "gc_data213.cpp") if gc else str(enemy213.EXT / "gc_none.cpp"),
            str(deldepth_source(work)), str(enemy214.EXT / "bp214.cpp"),
            str(w / "gc_data214.cpp") if gc else str(enemy214.EXT / "gc_none.cpp")]


def module_manifest(work, gc):
    srcs = module_sources(work, gc)
    p = pathlib.Path(work) / "module215.json"
    p.write_text(json.dumps({"name": "zone215-module", "comment": "généré par tools/dc/zone215.py", "base": "8CF80000",
                             "limit": "8CFFFC00", "stub_at": "8C296D00", "sources": srcs, "modules": {MODULE: srcs}},
                            indent=1, ensure_ascii=False) + "\n")
    return p


def selftests(work, say):
    """Essais qemu des deux classes, chacun dans son dossier ; sys.modules rendu tel quel (enemy154b, enemy167b)."""
    keep = {k: sys.modules.get(k) for k in ("enemy154b", "enemy167b")}
    try:
        ok = enemy213.selftest_all(pathlib.Path(work) / "s213", say) and enemy214.selftest_all(pathlib.Path(work) / "s214", say)
    finally:
        for k, v in keep.items():
            if v is not None:
                sys.modules[k] = v
    if not ok:
        raise SystemExit("essai qemu de Sinow Zoa ou de Deldepth en échec")


def lots(gc, work, say):
    """Essais, tables GC et modèles : {fichier du disque: octets} ; coût en tas estimé."""
    w = pathlib.Path(work)
    selftests(w, say)
    zh, _zv, _f = enemy213.build_data(w, gc, ZOA_KEYS, say)
    dh, _dv = enemy214.build_data(w, gc, DELD_MODEL, DELD_KEYS, say)
    zoa_fixed = zh + 1088 + 72 + 12                          # modèle et motions, TBinModel, texlist de Zele, table de nœuds
    deld_fixed, deld_one = enemy214.heap_cost(dh)
    LOTS_HEAP.update(zoa=(zoa_fixed, 0x454), deld=(deld_fixed, deld_one))
    out = {"/PSO/" + enemy213.DC_BML: (w / enemy213.DC_BML).read_bytes(), "/PSO/" + enemy214.DC_BML: (w / enemy214.DC_BML).read_bytes()}
    say(f"Fonds marins, modèles : {', '.join(f'{k} {len(v)} octets' for k, v in out.items())} ; tas fixe : Sinow Zoa {zoa_fixed}, "
        f"Deldepth {deld_fixed} ; par ennemi : Zoa {0x454}, Deldepth {deld_one}")
    return out


LOTS_HEAP = {}


def models(base):
    def run(gc, iso, work, say):
        out = base(gc, iso, work, say)
        more = lots(pathlib.Path(gc), work, say)
        if set(more) & (set(zone167.EXTRA_FILES) | set(out)):
            raise SystemExit("modèles des Fonds marins déjà présents")
        zone167.EXTRA_FILES.update(more)
        return out
    return run


def configure(work, gc=None):
    zone230.configure(work, gc)
    live()
    zone154.TYPES.update({DELD: NEW[DELD]})
    zone154.INSTANCE.update(INSTANCE)
    zone154.VARIANTS.update(VARIANTS)
    enemy_table(work)
    zone190.zone_set = zone_set(zone190.zone_set)
    zone154.ZONE_WORDS["area_table"].update({"1": "&ext215_area_init", "2": "&ext215_area_release"})
    zone154.INCLUDES.append(EXT / "core.json")
    zone154.INCLUDES.append(module_manifest(work, gc))
    if gc:
        zone154.EXTRA_MODELS = models(zone154.EXTRA_MODELS)
        zone154.EDIT_MLT = sounds(zone154.EDIT_MLT)


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone215-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
