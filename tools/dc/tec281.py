#!/usr/bin/env python3
"""Phase 281 (docs/dc/366-puissance-techniques.md) : puissance des techniques du GC, écrite dans l'exécutable du DC.

Puissance d'une technique (joueurs et ennemis, même code) :
- niveau < 15 : base + pas × niveau ;
- niveau ≥ 15 : forme[1] × niveau + forme[0] (hors mode bataille).
DC : base = 1er flottant de la ligne de `technique_spawn_cast_effects_data_8C310238` + 0x10 (pas 0x40) ; formes =
`tech_level_forms` 8C310708 (19 × 2 s16) ; pas = immédiat d'un `mov #imm` dans chaque `TTec*_init_params`.
GC (PsoV3.dol) : base = 1er flottant de la ligne 804CC5BC + tech × 0x2C ; pas = s16 de la même ligne en +0x24 ;
formes = 804CC900 (19 × 2 s16). Gros-boutiste. Aucune ligne du code GC n'est reprise.

GiFoie (pas ≪ 3) et Megid (pas ≪ 2) ont leur pas en décalage, pas en immédiat : gardés (doc 366 §3).
Écrit seulement en `--equilibrage gc` (tables sans difficulté : `equilibrage.gc_any()`).

  python3 -I tools/dc/tec281.py --gc-files DIR      # écarts seulement
"""
import argparse
import hashlib
import json
import pathlib
import struct

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
LOAD = 0x8C010000
EXE = EP2 / "decomp" / "build" / "relink" / "dp_address.relink.bin"   # comme tools/dc/equi242.py
TECHS = 19
DC_ROWS, DC_ROW = 0x8C310248, 0x40
DC_FORMS = 0x8C310708
GC_ROWS, GC_ROW, GC_STEP = 0x804CC5BC, 0x2C, 0x24
GC_FORMS = 0x804CC900
NAMES = ["Foie", "GiFoie", "RaFoie", "Barta", "GiBarta", "RaBarta", "Zonde", "GiZonde", "RaZonde", "Grants",
         "Deband", "Jellen", "Zalure", "Shifta", "Ryuker", "Resta", "Anti", "Reverser", "Megid"]
# technique -> (adresse du mot `mov #pas, rN` dans TTec*_init_params, pas du DC)
DC_STEPS = {0: (0x8C0B14B0, 25), 2: (0x8C0B8A1C, 12), 3: (0x8C0AD714, 10), 4: (0x8C0B1FC4, 28), 5: (0x8C0B7B60, 40),
            6: (0x8C0BBBC0, 34), 7: (0x8C0B3344, 20), 8: (0x8C0B90CA, 25), 9: (0x8C0B3CCE, 75)}
KEPT = {1: 8, 18: 4}        # pas en décalage (GiFoie, Megid)


def dol_read(dol, addr, n):
    off, adr, size = (struct.unpack_from(">18I", dol, o) for o in (0, 0x48, 0x90))
    for o, a, z in zip(off, adr, size):
        if a <= addr and addr + n <= a + z:
            return dol[o + addr - a:o + addr - a + n]
    raise ValueError(f"{addr:08X} hors des sections du DOL")


def gc_table(dol):
    """[(base, pas)] et [(forme0, forme1)] du GC, 19 techniques."""
    rows = [dol_read(dol, GC_ROWS + GC_ROW * t, GC_ROW) for t in range(TECHS)]
    power = [(struct.unpack_from(">f", r)[0], struct.unpack_from(">h", r, GC_STEP)[0]) for r in rows]
    forms = list(struct.iter_unpack(">2h", dol_read(dol, GC_FORMS, 4 * TECHS)))
    return power, forms


def dc_table(exe):
    rd = lambda a, f: struct.unpack_from(f, exe, a - LOAD)  # noqa: E731
    base = [rd(DC_ROWS + DC_ROW * t, "<f")[0] for t in range(TECHS)]
    forms = [rd(DC_FORMS + 4 * t, "<2h") for t in range(TECHS)]
    return base, forms


def sha1(exe, addr, n):
    return hashlib.sha1(exe[addr - LOAD:addr - LOAD + n]).hexdigest()


def items(exe, dol):
    """[(adresse, octets, sha1 d'origine, quoi)] : seules les valeurs qui changent."""
    (gp, gf), (db, df) = gc_table(dol), dc_table(exe)
    for t, (a, step) in DC_STEPS.items():
        w = struct.unpack_from("<H", exe, a - LOAD)[0]
        if w >> 12 != 0xE or w & 0xFF != step:
            raise SystemExit(f"tec281 : {NAMES[t]}, mot {a:08X} = {w:04X}, attendu mov #{step}")
    out = []
    for t in range(TECHS):
        base, step = gp[t]
        if base != db[t]:
            a = DC_ROWS + DC_ROW * t
            out.append((a, struct.pack("<f", base), sha1(exe, a, 4), f"{NAMES[t]} : base {db[t]:g} -> {base:g}"))
        if t in DC_STEPS:
            a, old = DC_STEPS[t]
            if not 0 <= step <= 127:
                raise SystemExit(f"tec281 : {NAMES[t]}, pas GC {step} hors d'un mov #imm")
            if step != old:        # mot aligné qui contient le mov (contrôle par mots de tools/dc/relocate.py)
                w = a & ~3
                b = bytearray(exe[w - LOAD:w - LOAD + 4])
                b[a - w] = step
                out.append((w, bytes(b), sha1(exe, w, 4), f"{NAMES[t]} : pas {old} -> {step} (mov en {a:08X})"))
    if gf != df:
        b = b"".join(struct.pack("<2h", *f) for f in gf)
        out.append((DC_FORMS, b, sha1(exe, DC_FORMS, len(b)), "tech_level_forms du GC (niveau ≥ 15)"))
    return out


def power(base, step, form, level):
    """Puissance hors mode bataille (même règle sur les deux jeux)."""
    return base + step * level if level < 15 else form[1] * level + form[0]


def configure(work, gc_dir, zone154):
    """En gc (equilibrage.gc_any()), ajoute un manifeste « exe_data ». Rend la liste des écarts écrits."""
    import importlib.util
    import sys
    if "equilibrage" not in sys.modules:
        spec = importlib.util.spec_from_file_location("equilibrage", HERE / "equilibrage.py")
        sys.modules["equilibrage"] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules["equilibrage"])
    if not sys.modules["equilibrage"].gc_any():
        print("phase 281 : techniques du DC gardées (équilibrage ep)")
        return []
    exe = EXE.read_bytes()
    its = items(exe, (pathlib.Path(gc_dir) / "PsoV3.dol").read_bytes())
    work = pathlib.Path(work)
    entries = []
    for addr, b, orig, what in its:
        f = work / f"tec281_{addr:08X}.bin"
        f.write_bytes(b)
        entries.append({"at": f"{addr:08X}", "file": str(f), "orig_sha1": orig, "what": "phase 281 : " + what})
    man = {"name": "tec281", "comment": "phase 281 : puissance des techniques du GC (tools/dc/tec281.py)",
           "exe_data": entries}
    p = work / "tec281.json"
    p.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    zone154.INCLUDES.append(p)
    print(f"phase 281 : puissance des techniques du GC, {len(its)} écarts écrits")
    return [w for *_x, w in its]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gc-files", required=True)
    ap.add_argument("--exe", default=str(EXE))
    a = ap.parse_args()
    exe = pathlib.Path(a.exe).read_bytes()
    dol = (pathlib.Path(a.gc_files) / "PsoV3.dol").read_bytes()
    for addr, b, _o, what in items(exe, dol):
        print(f"{addr:08X} {len(b):3} octets : {what}")
    (gp, gf), (db, df) = gc_table(dol), dc_table(exe)
    print("\npuissance aux niveaux 1 / 15 / 30 (DC -> GC) :")
    for t in list(DC_STEPS) + list(KEPT):
        dstep = DC_STEPS[t][1] if t in DC_STEPS else KEPT[t]
        gstep = gp[t][1] if t in DC_STEPS else KEPT[t]
        dc = [power(db[t], dstep, df[t], lv - 1) for lv in (1, 15, 30)]
        g = [power(gp[t][0], gstep, gf[t], lv - 1) for lv in (1, 15, 30)]
        print(f"  {NAMES[t]:8} {dc} -> {g}")


if __name__ == "__main__":
    main()
