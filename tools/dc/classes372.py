#!/usr/bin/env python3
"""Phases 372 et 373 (docs/dc/472, 473) : classes GC HUcaseal (9), FOmar (10) et RAmarl (11), tables à 12 lignes ;
modèles et textures : tools/dc/modeles373.py.

  (absente)          défaut : présentes en équilibrage gc avec la sauvegarde v25, absentes sinon
  --classes-gc on    exige les deux ; refus sinon
  --classes-gc off   rien dans l'image

Décisions de l'utilisateur (2026-12-23) : classes réservées à l'équilibrage gc, jamais avec --sauvegarde v2.

Les tables du jeu ont 9 lignes, suivies d'autres données. L'outil en écrit des copies à 12 lignes dans
DOSSIER_DE_TRAVAIL/classes372/tables372.cpp (données des disques, jamais versionnées) et change les mots qui les visent :
- plafonds, base et attaque : PsoV3.dol ; gains et EXP : PlyLevelTbl.cpt ; apparences par défaut : PsoV3.dol ;
- stats du niveau 100 et objets de départ : lignes du DC de la classe de même base (HUcast, FOmarl, RAmar) ;
- lignes 0 à 8 : celles que l'image a déjà (exécutable, plus les plafonds et l'attaque de tools/dc/ply243.py).
"""
import importlib.util
import json
import pathlib
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
OPTION = "--classes-gc"
CORE = EP2 / "ext" / "classes372" / "core.json"
REPLI = EP2 / "ext" / "repli378" / "core.json"
EXE = EP2 / "decomp" / "build" / "relink" / "dp_address.relink.bin"
LOAD = 0x8C010000
NOMS = {9: "HUcaseal", 10: "FOmar", 11: "RAmarl"}
MEME_BASE = {9: 2, 10: 6, 11: 3}                       # HUcast, FOmarl, RAmar : même ligne de base au GC (contrôlé)
L100, BASE_PTRS, RESIST, DELTA_PTRS = 0x8C29350C, 0x8C32F5A8, 0x8C2936D0, 0x8C32F5CC
FLAGS, HEIGHTS, INV = 0x8C2F7A88, 0x8C2F7AAC, 0x8C2EF440
GC_BASE, GC_FLAGS, GC_HEIGHTS, GC_DEFAUT = 0x804471C8, 0x804D3D1C, 0x804D3D4C, 0x804D9524
# symbole -> mots littéraux du jeu qui visent la table d'origine (adresse attendue)
MOTS = {"ext372_plafonds": (0x8C2933C8, (0x8C1A76B0, 0x8C1A76D4)), "ext372_niveau100": (L100, (0x8C1A76F8,)),
        "ext372_base": (BASE_PTRS, (0x8C1A7718,)), "ext372_resist": (RESIST, (0x8C1A773C,)),
        "ext372_attaque": (0x8C2937F0, (0x8C1A7760,)), "ext372_gains": (DELTA_PTRS, (0x8C1A77A0, 0x8C1A7804, 0x8C1A7850)),
        "ext372_tailles": (HEIGHTS, (0x8C035308,)), "ext372_objets": (INV, (0x8C027A94, 0x8C027ADC))}


def _load(name):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


ply243 = _load("ply243")
modeles373 = _load("modeles373")                       # phase 373 : fichiers et tables de modèles
creation374 = _load("creation374")                     # phase 374 : écran de création
pnj317 = _load("pnj317")                               # lecture d'une option de la ligne de commande


def fail(msg):
    raise SystemExit(f"phase 372 : {msg}")


def apparence(dol, c):
    """Apparence par défaut de la classe GC c (0x50 octets, ordre du DC) ; aussi pour les PNJ du guichet (phase 499)."""
    gc = lambda a, n: ply243.dol_read(dol, a, n)
    d = gc(GC_DEFAUT + 0x50 * c, 0x50)
    if d[0x31] != c or d[0x34:0x38] != gc(GC_FLAGS + 4 * c, 4):
        fail(f"apparence par défaut de {NOMS[c]} introuvable")
    return (d[:0x18] + d[0x18:0x1C][::-1] + d[0x1C:0x34] + d[0x34:0x38][::-1]
            + struct.pack("<8H2f", *struct.unpack(">8H2f", d[0x38:])))


def tables(exe, raw_cpt, dol):
    """{symbole: octets, ou liste de 12 (adresse du jeu | (symbole, décalage))} ; lignes 0 à 8 comme l'image gc."""
    rd = lambda a, n: exe[a - LOAD:a - LOAD + n]
    gc = lambda a, n: ply243.dol_read(dol, a, n)
    out = {}
    caps = ply243.caps_bytes(exe, dol)
    att = ply243.gc_attack(dol)
    l100 = rd(L100, 9 * 0x24)
    base, inv = (list(struct.unpack("<9I", rd(a, 36))) for a in (BASE_PTRS, INV))
    flags, haut = rd(FLAGS, 36), rd(HEIGHTS, 72)
    deltas, defaut = b"", b""
    for c, m in MEME_BASE.items():
        g = gc(ply243.GC_CAPS + ply243.CAP * c, 16)
        caps += struct.pack("<8H4x8H", *struct.unpack(">8H", g) * 2)
        a = gc(ply243.GC_ATTACK + ply243.ATT * c, ply243.ATT)
        if any(a[0x14:]):
            fail(f"attaque, classe {c} : fin non nulle")
        att += struct.pack("<4hfIf", *struct.unpack_from(">4hfIf", a)) + bytes(0x1C)
        l100 += l100[0x24 * m:0x24 * (m + 1)]
        if struct.unpack(">7H", gc(GC_BASE + 16 * c, 14)) != struct.unpack("<7H", rd(base[m], 14)):
            fail(f"base de {NOMS[c]} différente de celle de la classe {m}")
        base.append(base[m])
        inv.append(inv[m])
        flags += struct.pack("<I", *struct.unpack(">I", gc(GC_FLAGS + 4 * c, 4)))
        haut += struct.pack("<2f", *struct.unpack(">2f", gc(GC_HEIGHTS + 8 * c, 8)))
        for g, e in ((x[:8], x[8]) for x in ply243.gc_deltas(raw_cpt, 12)[c]):
            deltas += struct.pack("<8BI", *g, e)
        defaut += apparence(dol, c)
    out["ext372_plafonds"], out["ext372_niveau100"], out["ext372_attaque"] = caps, l100, att
    out["ext372_resist"] = rd(RESIST, 9 * 0x20) + bytes(3 * 0x20)
    out["ext372_flags"], out["ext372_tailles"], out["ext372_defaut"] = flags, haut, defaut
    out["ext372_gains_gc"] = deltas
    out["ext372_base"], out["ext372_objets"] = base, inv
    out["ext372_gains"] = (list(struct.unpack("<9I", rd(DELTA_PTRS, 36)))
                           + [("ext372_gains_gc", k * ply243.LEVELS * ply243.ENTRY) for k in range(3)])
    return out


def source(t):
    lines = ["// Généré par tools/dc/classes372.py (phase 372) à partir des disques : dossier de travail, jamais versionné.",
             'extern "C" {']
    for name, v in t.items():
        if isinstance(v, bytes):
            w = struct.unpack(f"<{len(v) // 4}I", v)
            lines.append(f"unsigned long {name}[{len(w)}] = {{")
            lines += ["    " + ", ".join(f"0x{x:X}" for x in w[i:i + 10]) + "," for i in range(0, len(w), 10)]
        else:
            lines.append(f"void *{name}[{len(v)}] = {{")
            lines += [f"    (void *)({x[0]} + {x[1] // 4})," if isinstance(x, tuple) else f"    (void *)0x{x:08X}," for x in v]
        lines.append("};")
    return "\n".join(lines + ["}"]) + "\n"


def manifest(work, exe, raw_cpt, dol):
    """Écrit WORK/classes372/{tables372.cpp, ext.json} ; rend le chemin du manifeste."""
    d = pathlib.Path(work) / "classes372"
    d.mkdir(parents=True, exist_ok=True)
    (d / "tables372.cpp").write_text(source(tables(exe, raw_cpt, dol)), encoding="utf-8")
    (d / "modeles373.cpp").write_text(modeles373.source(exe, dol, ply243.dol_read), encoding="utf-8")
    (d / "tables374.cpp").write_text(creation374.source(exe, dol, ply243.dol_read), encoding="utf-8")
    m = json.loads(CORE.read_text(encoding="utf-8"))
    m["sources"] = [str(CORE.parent / s) for s in m["sources"]] + ["tables372.cpp", "modeles373.cpp", "tables374.cpp"]
    m["hooks"] += [{"kind": "word", "at": f"{at:08X}", "expect": f"{old:08X}", "target": sym, "comment": "table à 12 classes, ou à 17 lignes de modèles, ou écran de création"}
                   for sym, (old, places) in {**MOTS, **modeles373.MOTS, **creation374.MOTS}.items() for at in places]
    p = d / "ext.json"
    p.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return p


def choix(argv, gc_any, sauvegarde):
    """Retire l'option de argv ; rend True si les classes vont dans l'image."""
    v = pnj317._value(argv, OPTION)
    if v not in (None, "on", "off"):
        fail(f"{OPTION} {v!r} : on ou off attendu")
    possible = gc_any and sauvegarde == "v25"
    if v == "on" and not possible:
        fail(f"{OPTION} on demande --equilibrage gc et --sauvegarde v25")
    return possible and v != "off"


def brancher(zone154, extra, gc_dir):
    """Phase 373 : fichiers neufs dans extra (EXTRA_FILES de zone167), PLZSMPNJ.AFS par PATCH_FILES, plus tard dans la construction."""
    avant, patch, change = zone154.EXTRA_MODELS, zone154.PATCH_FILES, {}

    def modeles(gc_, iso, work_, say):
        out = avant(gc_, iso, work_, say) if avant else {}
        modeles373.EXE = EXE.read_bytes()
        neufs, z = modeles373.fichiers(gc_dir, iso, (gc_dir / "PsoV3.dol").read_bytes(), ply243.dol_read, say)
        if set(neufs) & (set(extra) | set(out)):
            fail("fichier déjà écrit par la chaîne")
        extra.update(neufs)
        change.update(z)
        return out

    def patchs(iso, say):
        out = dict(patch(iso, say)) if patch else {}
        if not change or set(change) & set(out):
            fail("PLZSMPNJ.AFS : pas construite, ou déjà changée par la chaîne")
        w146 = _load("weapon146")
        out.update(change)
        out.update(creation374.fichiers(lambda p: out[p] if p in out else iso.read_file("/" + p), gc_dir, EXE.read_bytes(), w146))
        return out
    zone154.EXTRA_MODELS, zone154.PATCH_FILES = modeles, patchs


def configure(work, gc_dir, zone154, gc_any, sauvegarde, argv=None):
    on = choix(sys.argv if argv is None else argv, gc_any, sauvegarde)
    if on and work and gc_dir:
        gc_dir = pathlib.Path(gc_dir)
        zone154.INCLUDES.append(manifest(work, EXE.read_bytes(), (gc_dir / "PlyLevelTbl.cpt").read_bytes(),
                                         (gc_dir / "PsoV3.dol").read_bytes()))
        brancher(zone154, _load("zone167").EXTRA_FILES, gc_dir)
    elif not on:
        zone154.INCLUDES.append(REPLI)             # phase 378 : ces classes, reçues en ligne, deviennent HUcast, FOnewm, RAmar
    print(f"phase 372 : classes {', '.join(NOMS.values())} " + ("présentes" if on else "absentes"))
    return on


if __name__ == "__main__":
    raise SystemExit(__doc__)
