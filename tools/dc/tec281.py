#!/usr/bin/env python3
"""Phase 281 (docs/dc/366-puissance-techniques.md) : puissance des techniques du GC, écrite dans l'exécutable du DC.

Puissance d'une technique (joueurs et ennemis, même code) :
- niveau < 15 : base + pas × niveau ;
- niveau ≥ 15 : forme[1] × niveau + forme[0] (hors mode bataille).
DC : base = 1er flottant de la ligne de `technique_spawn_cast_effects_data_8C310238` + 0x10 (pas 0x40) ; formes =
`tech_level_forms` 8C310708 (19 × 2 s16) ; pas = immédiat d'un `mov #imm` dans chaque `TTec*_init_params`.
GC (PsoV3.dol) : base = 1er flottant de la ligne 804CC5BC + tech × 0x2C ; pas = s16 de la même ligne en +0x24 ;
formes = 804CC900 (19 × 2 s16). Gros-boutiste. Aucune ligne du code GC n'est reprise.

Phase 302 (docs/dc/422-pas-des-techniques.md) : les TTec*_init_params des techniques d'attaque sont détournées vers des
copies recompilées (ext/items176) : un pas écrit dans la fonction d'origine n'est jamais lu. Le pas est donc retouché dans la
source de la copie. Megid n'a pas de copie : une est ajoutée. L'exécutable garde ses pas du DC.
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
KEPT = {1: 8, 18: 4}        # pas en décalage (GiFoie, Megid) : pas d'immédiat à écrire, corrigés par la source (phase 302)
# technique -> TTec*_init_params (symbols/functions.csv)
INITS = {0: "8C0B1448", 1: "8C0B28BC", 2: "8C0B89AC", 3: "8C0AD6AC", 4: "8C0B1F5C", 5: "8C0B7AF0", 6: "8C0BBB58",
         7: "8C0B32DC", 8: "8C0B9054", 9: "8C0B3C58", 18: "8C0B5A90"}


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


def step_edit(old, new):
    line = "        params.power += (float)(level * {});\n"
    return {"find": line.format(old), "replace": line.format(new)}


def recompiled_steps(work, zone154, power_gc):
    """Phase 302 : pas du GC dans les copies recompilées. Rend (techniques faites, fonctions de preuve et branchements à ajouter)."""
    old = {**{t: s for t, (_a, s) in DC_STEPS.items()}, **KEPT}
    done, seen = [], {}
    for i, p in enumerate(zone154.INCLUDES):
        p = pathlib.Path(p)
        man = json.loads(p.read_text(encoding="utf-8"))
        hit = False
        for f in man.get("proof_functions", []):
            for t, addr in INITS.items():
                if f["orig"].upper() != addr:
                    continue
                if t in seen:
                    raise SystemExit(f"tec281 : {NAMES[t]} recompilée deux fois ({seen[t]}, {p})")
                seen[t] = p
                if power_gc[t][1] != old[t]:
                    f["edits"] = f["edits"] + [step_edit(old[t], power_gc[t][1])]
                    done.append(t)
                    hit = True
        if hit:                                          # copie de travail : les chemins relatifs sont résolus
            for k in ("sources", "include"):
                if k in man:
                    man[k] = [str((p.parent / x).resolve()) for x in man[k]]
            if man.get("exe_data") or man.get("modules"):
                raise SystemExit(f"tec281 : {p}, clés à chemins non prévues")
            out = pathlib.Path(work) / f"{p.stem}-pas302.json"
            out.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
            zone154.INCLUDES[i] = out
    funcs, hooks = [], []
    if 18 not in seen and power_gc[18][1] != old[18]:
        funcs.append({"proof": "tests/mwshc/units/TTecMegid.cpp", "func": "init_params", "orig": INITS[18],
                      "label": "ext302_megid_init_params", "edits": [step_edit(old[18], power_gc[18][1])]})
        hooks.append({"kind": "detour", "at": INITS[18], "target": "ext302_megid_init_params"})
        done.append(18)
    return done, funcs, hooks


def power(base, step, form, level):
    """Puissance hors mode bataille (même règle sur les deux jeux)."""
    return base + step * level if level < 15 else form[1] * level + form[0]


def configure(work, gc_dir, zone154):
    """En gc (equilibrage.gc_any()), ajoute un manifeste « exe_data ». Rend la liste des écarts écrits."""
    import importlib.util
    import sys
    for name in ("equilibrage", "equilibrage271"):
        if name not in sys.modules:
            spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
            sys.modules[name] = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(sys.modules[name])
    if not sys.modules["equilibrage"].gc_any():
        print("phase 281 : techniques du DC gardées (équilibrage ep)")
        return []
    exe = EXE.read_bytes()
    dol = (pathlib.Path(gc_dir) / "PsoV3.dol").read_bytes()
    print(sys.modules["equilibrage271"].check_dol(dol))              # phase 326
    its = items(exe, dol)
    work = pathlib.Path(work)
    done, funcs, hooks = recompiled_steps(work, zone154, gc_table(dol)[0])
    dead = {DC_STEPS[t][0] & ~3 for t in done if t in DC_STEPS}      # fonction détournée : mot jamais lu, pas écrit
    its = [x for x in its if x[0] not in dead]
    entries = []
    for addr, b, orig, what in its:
        f = work / f"tec281_{addr:08X}.bin"
        f.write_bytes(b)
        entries.append({"at": f"{addr:08X}", "file": str(f), "orig_sha1": orig, "what": "phase 281 : " + what})
    man = {"name": "tec281", "comment": "phase 281 : puissance des techniques du GC (tools/dc/tec281.py)",
           "exe_data": entries}
    if funcs:
        man.update(base="8CF80000", limit="8CFFFC00", stub_at="8C296D00", sources=[], proof_functions=funcs, hooks=hooks)
    p = work / "tec281.json"
    p.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    zone154.INCLUDES.append(p)
    print(f"phase 281 : puissance des techniques du GC, {len(its)} écarts écrits")
    print("phase 302 : pas du GC dans les copies recompilées : " + (", ".join(NAMES[t] for t in sorted(done)) or "aucune"))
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
        gstep = gp[t][1]
        dc = [power(db[t], dstep, df[t], lv - 1) for lv in (1, 15, 30)]
        g = [power(gp[t][0], gstep, gf[t], lv - 1) for lv in (1, 15, 30)]
        print(f"  {NAMES[t]:8} {dc} -> {g}")


if __name__ == "__main__":
    main()
