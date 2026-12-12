#!/usr/bin/env python3
"""Targeted relocation (step L5) and inventory of what the zone or the floor indexes (phase 148,
docs/dc/253-zones-19-1.md).

L5: a table of the image (data or .bss) is copied into the extension (tools/dc/extension.py, 8CF80000) with
more entries; every reference to it is rewritten by the extension (a "word" hook written by the stub at
boot); code bounds are changed by the extension too (instruction halfwords, grouped into word hooks).
The references come from the pointer table (tools/pointers.py, phase 147): every word P whose value
falls in the table. Words that point just before or at the end of the table (another object, a bound)
must be listed in the manifest ("ignore"), else the tool stops. mova, bsr/bra and relative jump tables
into a table stop the tool too.

Manifest (JSON, ext/zones148/zones.json):
  base, limit, stub_at   passed to the extension manifest
  include                extension manifests (proof functions, detours) linked with the tables
  prefix                 prefix of the C names of the copies (ext148_)
  tables                 {name, at, entry, count, new_count, entries: {index: {copy: i} | {hex: ".."}},
                          bss: true (zero array, nothing copied), ignore: [word addresses]}
                         phase 152: an entry may add "words" {word index: "&symbol" | "8 hex digits"}
                         applied after copy/hex (or alone: zero entry), word-aligned tables only; a
                         symbol is an extension symbol, its address is written by the linker
  edits                  {at, expect, value}: halfwords (instructions) in hex, "E011 3407" ; "unit": "b"
                         for bytes
The original tables do not change: the copies hold the old entries plus the new ones.

Subcommands:
  python3 tools/dc/relocate.py inventory [--check]      symbols/zone-floor-index.csv (tables by zone and by
                                                     floor, code bounds and switches; method in docs/253)
  python3 tools/dc/relocate.py plan MANIFEST            references found, decisions, hooks (no output file)
  python3 tools/dc/relocate.py build MANIFEST --out DIR [--cdi IN --cdi-out OUT]
        generates DIR/gen/tables.cpp and DIR/gen/ext.json, runs tools/dc/extension.py (DIR/ext/), then checks:
        each rewritten reference read back after the hooks, each copy equal to its table plus the new
        entries, each edit read back, no hook outside the plan, no other difference with the relink A.
  python3 tools/dc/relocate.py check MANIFEST --out DIR the same checks on an existing DIR

Needs build/relink/ (tools/relink.sh, sha1 cf11fa9e...) and build/disc/dp_address.dec, like tools/pointers.py.
Outputs contain the game: keep DIR out of the repository.
"""
import argparse
import csv
import importlib.util
import json
import os
import pathlib
import re
import struct
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent          # pso-v2-ep2/tools/dc
EP2 = HERE.parents[1]                                     # pso-v2-ep2
ROOT = (EP2 / "decomp").resolve()                         # pso-v2-decomp (lien decomp/)
LOAD = 0x8C010000
INVENTORY = EP2 / "analysis" / "zone-floor-index.csv"


def load_module(name):
    spec = importlib.util.spec_from_file_location(name, (HERE if (HERE / f"{name}.py").exists() else ROOT / "tools") / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    argv, sys.argv = sys.argv, [name]
    try:
        spec.loader.exec_module(m)
    finally:
        sys.argv = argv
    return m


def fail(msg):
    raise SystemExit(f"relocate.py : {msg}")


def hx(s):
    return int(str(s), 16)


# ================================================================================================
# Inventory (T001)
# ================================================================================================
# Data indexed by the zone (value of 8C032B10 get_current_map_area) or by the floor (8C45C904 current_floor).
# (kind, address, name, index, entry size, count, note, one more zone, one more floor). The references are
# counted by tools/pointers.py at generation time. Code sites (bounds, switches) are found by code_sites().
TABLES = [
    # ---- tables indexed by the zone, 18 entries, followed by another object: to move for a 19th zone
    ("table_zone", 0x8C313A80, "area_table", "zone", 12, 18, "{nom, init, release} ; area_dispatch_init/release", "déplacer +1 entrée", "-"),
    ("table_zone", 0x8C2F7920, "object_create_tables", "zone", 4, 18, "tables de création des objets", "déplacer +1 entrée", "-"),
    ("table_zone", 0x8C2FA308, "enemy_create_tables", "zone", 4, 18, "tables de création des ennemis et PNJ", "déplacer +1 entrée", "-"),
    ("table_zone", 0x8C2F8CA8, "area_object_asset_lists", "zone", 4, 18, "paires {charge, libère} des objets", "déplacer +1 entrée", "-"),
    ("table_zone", 0x8C2FA8F4, "area_enemy_asset_lists", "zone", 4, 18, "paires {charge, libère} des ennemis", "déplacer +1 entrée", "-"),
    ("table_zone", 0x8C32FCB8, "map_variations_normal", "zone", 8, 18, "{paires de noms, nombre} ; aussi lue par map_variations_randomize pour les étages 0..0x11", "déplacer +1 entrée ; borne de map_variations_get_pairs", "-"),
    ("table_zone", 0x8C32FEB8, "map_variations_ultimate", "zone", 8, 18, "idem en Ultimate", "déplacer +1 entrée", "-"),
    ("table_zone", 0x8C32F8B4, "area_gsl_file_names", "zone", 4, 18, "archive GSL ouverte par area_open_gsl_archive", "déplacer +1 entrée", "-"),
    ("table_zone", 0x8C293AD6, "area_footstep_sounds", "zone", 8, 18, "AreaSoundConfig (pas, herbe, eau)", "déplacer +1 entrée", "-"),
    ("table_zone", 0x8C28FC28, "area_direct_compile_buffer_sizes", "zone", 4, 18, "tampon du d.rel", "déplacer +1 entrée", "-"),
    ("table_zone", 0x8C290048, "area_name_index_table", "zone", 4, 18, "indice du nom dans language_text[0xB] (get_area_name_text)", "déplacer +1 entrée ; texte nouveau dans le fichier de textes", "-"),
    ("table_zone", 0x8C31D6C0, "fog_area_switch_table", "zone", 4, 18, "entrée de fogentry.dat / fogentry_a.dat", "déplacer +1 entrée ; entrée de brouillard dans le fichier si nouvelle", "-"),
    ("table_zone", 0x8C30F2B4, "area_load_demo_camera_models_table", "zone", 8, 18, "{liste, nombre} de caméras de démonstration", "déplacer +1 entrée", "-"),
    ("table_zone", 0x8C3169C0, "(area_env_sound_tables)", "zone", 4, 18, "sans nom : TObjEnvSound_ctor 8C100F14, un pointeur par zone (0 = rien)", "déplacer +1 entrée", "-"),
    # ---- tables with spare entries
    ("table_zone", 0x8C30E348, "(camera_zone_params)", "zone", 0x1C, 22, "sans nom : via le mot 8C30ECE8 ; camera_system_init, TCameraModePlayer_init_view ; 22 entrées, 18..21 = défaut", "rien jusqu'à la zone 0x15 (marge de 4)", "-"),
    ("table_zone", 0x8C2F8E18, "subcommand_class_flags", "zone", 1, 20, "classes de sous-commandes 6x admises ; octets 18 et 19 = 0 (rien n'est admis)", "entrée 18 à poser (0x04 comme les zones de combat) ; au-delà de 0x13 déplacer", "-"),
    ("table_zone", 0x8C3081D8, "area_se_bank_names", "zone", 4, 16, "banques se_<zone>.mlt ; lue seulement par les init des grottes, mines et ruines avec leur zone", "rien si l'init charge sa banque par son nom (comme VERSUS) ; sinon déplacer", "-"),
    # ---- files indexed by the zone
    ("file_zone", 0x8C4294E4, "light_entries (lightentry.bin)", "zone + 18 en Ultimate", 0x44, 0x36, "fichier du disque lu dans le tas ; 0x36 entrées", "entrée 0x12 = CITY Ultimate : alias vers une zone d'origine (phase 148) ou fichier agrandi et indice changé", "-"),
    ("file_zone", 0x8C2912D8, "fogentry.dat / fogentry_a.dat", "fog_area_switch_table[zone]", 0, 0, "fichier du disque ; indice donné par la table", "rien pour une copie ; sinon entrée de plus dans le fichier", "-"),
    ("file_zone", 0x8C32FA78, "map_file_names_normal (noms de cartes)", "variante", 8, 72, "{base, variante} ; visées par map_variations_*", "nouvelles paires dans l'extension pour une carte nouvelle", "-"),
    ("code_zone", 0x8C1642C4, "item_drop_resolve_area", "zone de butin", 0, 0, "item_drop_resolve_area 8C1642C4 : en quête, zones 16..17 -> zone de TItemDropSub ; sinon zone passée au module d'objets du disque", "borne (16..18 en phase 148)", "-"),
    # ---- tables indexed by the floor (.bss and heap)
    ("table_floor", 0x8C47F758, "map_object_set_counts", "étage", 4, 18, "nombre d'objets placés par étage", "-", "déplacer +1 (bss) ; ~30 bornes 0x11"),
    ("table_floor", 0x8C47F7A0, "map_enemy_set_counts", "étage", 4, 18, "nombre d'ennemis placés par étage", "-", "déplacer +1 (bss) ; ~30 bornes 0x11"),
    ("table_floor", 0x8C47F7E8, "map_floor_set_flags", "étage", 2, 18, "drapeaux des fichiers de placements", "-", "déplacer +1 (bss) ; memset 0x24"),
    ("table_floor", 0x8C4F23C0, "map_variations", "étage", 8, 18, "variante par étage ; commande 64 en ligne : 0x80 octets = 16 étages ; lue aussi par la zone dans TSceneSora_load_assets et TLobby (zone 0x12 -> quest_floor_maps[0])", "lecture hors borne sans effet (supposé)", "déplacer +1 (bss) ; memset 0x90"),
    ("table_floor", 0x8C4F2450, "quest_floor_maps", "étage", 12, 18, "{zone, variante 1, variante 2} ; actif si quest_floor_maps_active", "zone > 0x11 admise par quest_map_designate_ex (phase 148)", "déplacer +1 (bss) ; memset 0xD8 ; boucles 0x12"),
    ("table_floor", 0x8C473540, "floor_switch_flags", "étage", 0x20, 18, "256 drapeaux d'interrupteur par étage", "-", "déplacer +1 (bss) ; memset 0x240 ; bornes 0x11"),
    ("table_floor", 0x8C4EC6A0, "set_event_files", "étage", 4, 18, "fichiers .evt", "-", "déplacer +1 (bss) ; boucles 0x12"),
    ("table_floor", 0x8C4EC100, "quest_floor_handlers", "étage", 4, 18, "label de quête par étage", "-", "déplacer +1 (bss) ; boucles 0x12"),
    ("table_floor", 0x8C4EB164, "quest_floor_designation", "étage", 2, 18, "désignation de quête (0, 1, 2, 3)", "-", "déplacer +1 (bss) ; memset 0x24"),
    ("table_floor", 0x8C4E64E8, "rader_map_part_buffers", "étage", 4, 18, "parties vues de la carte radar", "-", "déplacer +1 (bss) ; boucles 0x12"),
    ("heap_floor", 0x8C4ECDC4, "floor_items_table0 / table1 / array (tas)", "étage", 0, 0, "listes d'objets au sol : 0x48 = 18 pointeurs, 0x24 listes ; tailles dans floor_items_system_init", "-", "tailles d'allocation et bornes 0x12/0x24"),
]

ZONE_FUNCS = {0x8C032B10}
FLOOR_WORDS = {0x8C45C904, 0x8C4809C0, 0x8C4809C4, 0x8C4809CC, 0x8C47F744}   # current_floor, area_dispatch, map_d_dat_sets_floor
ZONE_WORDS = {0x8C47F740, 0x8C528360}                                         # map_d_dat_area, new_floor_win_area
FLOOR_ARRAYS = {0x8C47F758, 0x8C47F7A0, 0x8C47F7E8, 0x8C4F23C0, 0x8C4F2450, 0x8C473540, 0x8C4EC6A0, 0x8C4EC100,
                0x8C4EB164, 0x8C4E64E8, 0x8C4ECDC0, 0x8C4ECDC4, 0x8C4ECDC8}
FLOOR_CONSTS = {0x11, 0x12, 0x24, 0x90, 0xD8, 0x240}


class Code:
    def __init__(self):
        self.img = (ROOT / "build" / "disc" / "dp_address.dec").read_bytes()
        self.end = LOAD + len(self.img)
        self.funcs = sorted((int(r["address"], 16), int(r["size"] or 0), r["name"])
                            for r in csv.DictReader(open(ROOT / "symbols" / "functions.csv")))
        self.fname = {a: n for a, _, n in self.funcs}
        self.sig = {int(r["address"], 16): r["signature"] for r in csv.DictReader(open(ROOT / "symbols" / "signatures.csv"))}

    def u16(self, a):
        return struct.unpack_from("<H", self.img, a - LOAD)[0]

    def u32(self, a):
        return struct.unpack_from("<I", self.img, a - LOAD)[0]

    def params(self, a):
        """r4..r7 named area/zone (Z) or floor (F) in symbols/signatures.csv."""
        m = re.search(r"\((.*)\)", self.sig.get(a, ""))
        out = {}
        if not m or m.group(1).strip() in ("", "void"):
            return out
        k = 4
        for p in m.group(1).split("|"):
            p = p.strip()
            if re.search(r"\bf(32|64)\b|float|double", p):
                continue
            nm = p.split()[-1].lstrip("*") if p.split() else ""
            if k <= 7:
                if nm in ("area", "zone", "area_num", "map_area"):
                    out[k] = ("Z", 1, 0)
                elif nm in ("floor", "floor_num"):
                    out[k] = ("F", 1, 0)
            k += 1
        return out

    def sites(self):
        """Linear data flow per function (no control flow, over-reports by design): a register holds the zone
        (Z) after a call to get_current_map_area or a load of map_d_dat_area, the floor (F) after a load of
        current_floor / area_dispatch, or a parameter so named. Yields (kind, func, pc, taint, detail, value):
        'use' table base + tainted register, 'cmp' tainted register against a constant."""
        for a, s, n in self.funcs:
            if not (LOAD <= a < self.end) or s <= 0:
                continue
            R = dict(self.params(a))
            macl = None
            for pc in range(a, min(a + s, self.end) - 1, 2):
                h = self.u16(pc)
                nn, mm, top = (h >> 8) & 15, (h >> 4) & 15, h >> 12

                def T(r):
                    x = R.get(r)
                    return x if x and x[0] in "ZF" else None
                if top == 0xD:
                    t = ((pc + 4) & ~3) + (h & 0xFF) * 4
                    R[nn] = ("P", self.u32(t)) if LOAD <= t < self.end else None
                elif top == 0x9:
                    t = pc + 4 + (h & 0xFF) * 2
                    v = self.u16(t) if LOAD <= t < self.end else 0
                    R[nn] = ("K", v - 0x10000 if v & 0x8000 else v)
                elif top == 0xE:
                    v = h & 0xFF
                    R[nn] = ("K", v - 0x100 if v & 0x80 else v)
                elif h >> 8 == 0xC7:
                    R[0] = ("P", ((pc + 4) & ~3) + (h & 0xFF) * 4)
                elif top == 6 and (h & 15) in (3, 0xC, 0xD, 0xE, 0xF):
                    R[nn] = R.get(mm)
                elif top == 6 and (h & 15) in (0, 1, 2):
                    src = R.get(mm)
                    R[nn] = None
                    if src and src[0] == "P" and src[1] in FLOOR_WORDS:
                        R[nn] = ("F", 1, 0)
                    elif src and src[0] == "P" and src[1] in ZONE_WORDS:
                        R[nn] = ("Z", 1, 0)
                elif top == 5:
                    src = R.get(mm)
                    R[nn] = ("F", 1, 0) if src and src[0] == "P" and src[1] + (h & 15) * 4 in FLOOR_WORDS else None
                elif h & 0xFE00 == 0x8400:
                    R[0] = None
                elif top == 4 and (h & 0xFF) in (0x00, 0x08, 0x18, 0x28, 0x20):
                    t = T(nn)
                    sh = {0x00: 1, 0x08: 2, 0x18: 8, 0x28: 16, 0x20: 1}[h & 0xFF]
                    if t:
                        R[nn] = (t[0], t[1] << sh, t[2] << sh)
                    elif R.get(nn) and R[nn][0] == "K":
                        R[nn] = ("K", R[nn][1] << sh)
                    else:
                        R[nn] = None
                elif top == 4 and (h & 0xFF) in (0x01, 0x09, 0x19, 0x29, 0x21):
                    R[nn] = None
                elif top == 4 and (h & 0xFF) == 0x0B:
                    tg = R.get(nn)
                    tv = tg[1] if tg and tg[0] == "P" else None
                    for r in range(8):
                        R[r] = None
                    if tv in ZONE_FUNCS:
                        R[0] = ("Z", 1, 0)
                    macl = None
                elif top == 0xB:
                    for r in range(8):
                        R[r] = None
                elif top == 7:
                    v = h & 0xFF
                    v = v - 0x100 if v & 0x80 else v
                    t = T(nn)
                    if t:
                        R[nn] = (t[0], t[1], t[2] + v)
                    elif R.get(nn) and R[nn][0] in "KP":
                        R[nn] = (R[nn][0], R[nn][1] + v)
                elif top == 3 and (h & 15) == 0xC:
                    tn, tm, pn, pm = T(nn), T(mm), R.get(nn), R.get(mm)
                    if (tn and pm and pm[0] == "P") or (tm and pn and pn[0] == "P"):
                        t, p = (tn, pm) if tn else (tm, pn)
                        yield ("use", n, pc, t, "add", p[1])
                        R[nn] = ("P", p[1])
                    elif tn and pm and pm[0] == "K":
                        R[nn] = (tn[0], tn[1], tn[2] + pm[1])
                    elif tm and pn and pn[0] == "K":
                        R[nn] = (tm[0], tm[1], tm[2] + pn[1])
                    else:
                        R[nn] = None
                elif top == 3 and (h & 15) == 8:
                    R[nn] = T(nn)
                elif top == 0 and (h & 15) in (0xC, 0xD, 0xE):
                    t0, tm, p0, pm = T(0), T(mm), R.get(0), R.get(mm)
                    if (t0 and pm and pm[0] == "P") or (tm and p0 and p0[0] == "P"):
                        t, p = (t0, pm) if t0 else (tm, p0)
                        yield ("use", n, pc, t, "@(r0,Rm)", p[1])
                    R[nn] = None
                elif top == 0 and (h & 15) in (4, 5, 6):
                    t0, tn, p0, pn = T(0), T(nn), R.get(0), R.get(nn)
                    if (t0 and pn and pn[0] == "P") or (tn and p0 and p0[0] == "P"):
                        t, p = (t0, pn) if t0 else (tn, p0)
                        yield ("use", n, pc, t, "store @(r0,Rn)", p[1])
                elif (top == 0 and (h & 15) == 7) or (top == 2 and (h & 15) in (0xE, 0xF)):
                    tn, tm = T(nn), T(mm)
                    k = R.get(mm) if tn else R.get(nn)
                    macl = None
                    if (tn or tm) and k and k[0] == "K":
                        t = tn or tm
                        macl = (t[0], t[1] * k[1], t[2] * k[1])
                elif top == 0 and (h & 0xFF) == 0x1A:
                    R[nn] = macl
                elif h >> 8 == 0x88:
                    t = T(0)
                    if t:
                        v = h & 0xFF
                        yield ("cmp", n, pc, t, "cmp/eq", (v - 0x100 if v & 0x80 else v) - t[2])
                elif top == 3 and (h & 15) in (0, 2, 3, 6, 7):
                    op = {0: "eq", 2: "hs", 3: "ge", 6: "hi", 7: "gt"}[h & 15]
                    tn, tm, kn, km = T(nn), T(mm), R.get(nn), R.get(mm)
                    if tn and km and km[0] == "K":
                        yield ("cmp", n, pc, tn, f"x {op} K", km[1] - tn[2])
                    elif tm and kn and kn[0] == "K":
                        yield ("cmp", n, pc, tm, f"K {op} x", kn[1] - tm[2])
                elif top == 2 and (h & 15) in (9, 0xA, 0xB, 0xD):
                    R[nn] = None
                elif top == 0 and (h & 15) in (2, 3, 0xA) and (h & 0xFF) not in (0x0B, 0x09, 0x08, 0x19, 0x28, 0x38, 0x48, 0x58):
                    R[nn] = None
                elif top == 0xC and (h >> 8) & 15 in (9, 0xA, 0xB):
                    R[0] = None

    def floor_consts(self):
        """Functions that use a floor array (pool literal) and an immediate 0x11, 0x12, 0x24 (18 x 2), or a
        memset size 0x90 / 0xD8 / 0x240 (18 x 8, x 12, x 0x20): loop bounds and sizes of the floor arrays."""
        for a, s, n in self.funcs:
            if not (LOAD <= a < self.end) or s <= 0:
                continue
            uses, hits = False, []
            for pc in range(a, min(a + s, self.end) - 1, 2):
                h = self.u16(pc)
                if h >> 12 == 0xD:
                    t = ((pc + 4) & ~3) + (h & 0xFF) * 4
                    uses |= LOAD <= t < self.end and self.u32(t) in FLOOR_ARRAYS
                elif h >> 12 == 0xE and (h & 0xFF) in FLOOR_CONSTS:
                    hits.append((pc, h & 0xFF))
                elif h >> 12 == 0x9:
                    t = pc + 4 + (h & 0xFF) * 2
                    if LOAD <= t < self.end and self.u16(t) in FLOOR_CONSTS:
                        hits.append((pc, self.u16(t)))
            if uses and hits:
                yield n, a, hits


def inventory_rows():
    ptr = load_module("pointers")
    m = ptr.Model()
    words = m.classify()
    rows = []
    for kind, at, name, index, entry, count, note, pz, pf in TABLES:
        refs = ""
        if kind.startswith("table_"):         # the array itself is at `at` (not a pointer to the heap)
            r, _inside = ptr.refs(m, words, at, at + entry * count)
            mot = [x for x in r if x[1] == "mot"]
            refs = f"{len(mot)} : " + " ".join(f"{x[0]:08X}" for x in mot)
        rows.append(dict(kind=kind, address=f"{at:08X}", name=name, index=index, entry=f"{entry:#x}" if entry else "",
                         count=count or "", refs=refs, function="", detail=note, plus_zone=pz, plus_floor=pf))
    code = Code()
    by = {}
    for kind, f, pc, t, det, v in code.sites():
        if kind != "cmp":
            continue
        by.setdefault((t[0], f), []).append((pc, det, v))
    for (z, f), L in sorted(by.items(), key=lambda kv: (kv[0][0] != "Z", min(x[0] for x in kv[1]))):
        vals = sorted({v for _, _, v in L})
        if z == "F" and not any(v in (0x11, 0x12) for v in vals):
            continue
        rel = any(d != "cmp/eq" for _, d, _ in L)
        if z == "Z":
            kind = "bound_zone" if rel else "switch_zone"
            pz = ("zone 0x12 hors de la plage : branche « autre zone »" if rel
                  else "zone 0x12 égale à aucune : branche par défaut")
            pf = "-"
        else:
            kind = "bound_floor"
            pz, pf = "-", "borne à changer (0x11 -> 0x12)"
        detail = " ; ".join(f"{pc:08X} {d} {v:#x}" for pc, d, v in sorted(L))
        a = min(pc for pc, _, _ in L)
        fa = max(x for x, _, _ in code.funcs if x <= a)
        rows.append(dict(kind=kind, address=f"{fa:08X}", name=f, index="zone" if z == "Z" else "étage", entry="",
                         count="", refs="", function=f, detail=detail, plus_zone=pz, plus_floor=pf))
    seen = {(r["function"], r["kind"]) for r in rows}
    for f, a, hits in code.floor_consts():
        if (f, "bound_floor") in seen:
            continue
        rows.append(dict(kind="loop_floor", address=f"{a:08X}", name=f, index="étage", entry="", count="", refs="",
                         function=f, detail=" ; ".join(f"{pc:08X} #{v:#x}" for pc, v in hits),
                         plus_zone="-", plus_floor="boucle ou taille à changer"))
    return rows


INV_HEADER = ("# analysis/zone-floor-index.csv -- tools/dc/relocate.py inventory (phase 148, docs/dc/253-zones-19-1.md).\n"
              "# Ce que la zone (get_current_map_area) ou l'étage (current_floor) indexe : tables (refs = mots P qui visent\n"
              "# la table, tools/pointers.py), fichiers, bornes et switch du code (flux de données linéaire par fonction,\n"
              "# relu à la main pour les tables ; sur-déclaration possible pour le code). plus_zone / plus_floor : ce qu'il\n"
              "# faut pour une 19e zone, pour un 19e étage.\n")
INV_FIELDS = ["kind", "address", "name", "index", "entry", "count", "refs", "function", "detail", "plus_zone", "plus_floor"]


def inventory_text(rows):
    import io
    out = io.StringIO()
    w = csv.DictWriter(out, INV_FIELDS, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow(r)
    return INV_HEADER + out.getvalue()


# ================================================================================================
# Relocation (T002)
# ================================================================================================
def load_manifest(path):
    path = pathlib.Path(path).resolve()
    man = json.loads(path.read_text())
    man["_path"] = path
    man.setdefault("prefix", "ext148_")
    for t in man.get("tables", []):
        t["_at"] = hx(t["at"])
        t["_old"] = t["entry"] * t["count"]
        t["_new"] = t["entry"] * t["new_count"]
        t["_sym"] = man["prefix"] + re.sub(r"[^A-Za-z0-9_]", "_", t["name"])
        if t["new_count"] < t["count"]:
            fail(f"{t['name']} : new_count < count")
    return man


def halfwords(s, unit):
    vals = [int(x, 16) for x in s.split()]
    if unit == "b":
        return bytes(vals)
    return b"".join(struct.pack("<H", v) for v in vals)


def plan(man, say=print):
    """References of every table (tools/pointers.py) and the hooks they need. Returns a dict."""
    ptr = load_module("pointers")
    m = ptr.Model()
    words = m.classify()
    img = m.img.b
    tables = man.get("tables", [])
    spans = [(t["_at"], t["_at"] + t["_old"], t) for t in tables]
    out = dict(refs=[], inner=[], ignored=[], tables=tables)
    for t in tables:
        lo, hi = t["_at"], t["_at"] + t["_old"]
        r, inside = ptr.refs(m, words, lo, hi)
        ign = {hx(x) for x in t.get("ignore", [])}
        seen_ign = set()
        n = 0
        for a, kind, val, src, note in r:
            v = int(val.split("+")[0], 16)
            if a in ign:
                seen_ign.add(a)
                out["ignored"].append((t["name"], a, kind, v, note))
                continue
            if kind == "mot":
                off = v - lo
                if v != lo + off or not lo <= v < hi:
                    fail(f"{t['name']} : {a:08X} -> {v:08X} hors de la table")
                host = [s for s in spans if s[0] <= a < s[1]]
                if host:
                    out["inner"].append((t, a, off, host[0][2]))
                else:
                    out["refs"].append((t, a, v, off, note))
                n += 1
            else:
                fail(f"{t['name']} : référence {kind} en {a:08X} ({val}, {note}) : à décider dans le manifeste (ignore)")
        if ign - seen_ign:
            fail(f"{t['name']} : 'ignore' sans référence : {sorted(f'{x:08X}' for x in ign - seen_ign)}")
        if n == 0:
            fail(f"{t['name']} : aucune référence trouvée")
        say(f"table {t['name']} {lo:08X}..{hi:08X} ({t['count']} x {t['entry']:#x}) -> {t['new_count']} entrées : "
            f"{n} référence(s) ; {inside} pointeur(s) contenu(s) (copiés tels quels) ; ignorés : "
            + (", ".join(f"{a:08X}" for a in sorted(seen_ign)) or "aucun"))
    # a hook of an included manifest inside a moved table would patch the old copy, which nobody reads
    # any more (phase 145 puts a word into enemy_create_tables, 8C2FA348): refused
    ext_mod = load_module("extension")
    for x in man.get("include", []):
        for h in ext_mod.load_manifest(man["_path"].parent / x)["hooks"]:
            a = hx(h["at"])
            for lo, hi, t in spans:
                if lo - 8 < a < hi:
                    fail(f"branchement {a:08X} de {x} dans la table déplacée {t['name']} : à porter sur la copie")
    for e in man.get("edits", []):
        at = hx(e["at"])
        old, new = halfwords(e["expect"], e.get("unit", "h")), halfwords(e["value"], e.get("unit", "h"))
        cur = img[at - LOAD: at - LOAD + len(old)]
        if cur != old or len(old) != len(new):
            fail(f"modification {at:08X} : image {cur.hex()} au lieu de {old.hex()}")
    out["img"] = img
    return out


def table_syms(t):
    """Phase 152: {byte offset in the copy: symbol} of the "words" of the entries that name a symbol."""
    out = {}
    for k, spec in t.get("entries", {}).items():
        for w, v in spec.get("words", {}).items():
            if str(v).startswith("&"):
                out[int(k) * t["entry"] + 4 * int(w)] = str(v)[1:]
    return out


def table_bytes(t, img, sym=None):
    """The copy: the old table, then the new entries (copy of an entry, or bytes). Phase 152: "words" of an
    entry (a raw value, or "&symbol": its address in `sym`, 0 without it)."""
    lo = t["_at"]
    old = img[lo - LOAD: lo - LOAD + t["_old"]]
    if t.get("bss"):
        return bytes(t["_new"])
    out = bytearray(old) + bytes(t["_new"] - t["_old"])
    for k, spec in t.get("entries", {}).items():
        i = int(k)
        if not 0 <= i < t["new_count"]:
            fail(f"{t['name']} : entrée {i} hors de 0..{t['new_count'] - 1}")
        if "copy" in spec:
            j = int(spec["copy"])
            e = bytes(out[j * t["entry"]:(j + 1) * t["entry"]])
        elif "hex" in spec:
            e = bytes.fromhex(spec["hex"])
        elif "words" in spec:
            e = bytes(t["entry"])
        else:
            fail(f"{t['name']} : entrée {i} sans copy, hex ni words")
        if len(e) != t["entry"]:
            fail(f"{t['name']} : entrée {i} de {len(e)} octets")
        if spec.get("words"):
            if t["_at"] % 4 or t["entry"] % 4:
                fail(f"{t['name']} : 'words' demande une table alignée sur 4")
            e = bytearray(e)
            for w, v in spec["words"].items():
                w = int(w)
                if not 0 <= 4 * w < t["entry"]:
                    fail(f"{t['name']} : mot {w} hors de l'entrée {i}")
                v = str(v)
                if v.startswith("&"):
                    val = (sym or {}).get(v[1:], 0)
                else:
                    val = int(v, 16)
                struct.pack_into("<I", e, 4 * w, val)
            e = bytes(e)
        out[i * t["entry"]:(i + 1) * t["entry"]] = e
    missing = [i for i in range(t["count"], t["new_count"]) if str(i) not in t.get("entries", {})]
    if missing:
        fail(f"{t['name']} : entrées nouvelles sans contenu : {missing}")
    return bytes(out)


def c_array(t, data):
    """C++ definition of the copy (mwshc). Words if the table is word-aligned, else halfwords or bytes."""
    if t["_at"] % 4 == 0 and len(data) % 4 == 0:
        ty, n, fmt = "unsigned long", 4, "<I"
    elif t["_at"] % 2 == 0 and len(data) % 2 == 0:
        ty, n, fmt = "unsigned short", 2, "<H"
    else:
        ty, n, fmt = "unsigned char", 1, "<B"
    vals = [struct.unpack_from(fmt, data, i)[0] for i in range(0, len(data), n)]
    syms = table_syms(t)                       # phase 152: words that hold the address of a symbol
    if syms and n != 4:
        fail(f"{t['name']} : symboles dans une table non alignée sur 4")
    txt = [f"(unsigned long){syms[4 * k]}" if 4 * k in syms else f"{v:#x}" for k, v in enumerate(vals)]
    body = ",\n".join("    " + ", ".join(txt[i:i + 8]) for i in range(0, len(txt), 8))
    decl = "".join(f"extern \"C\" char {x}[];\n" for x in sorted(set(syms.values())))
    return (f"// {t['name']} {t['_at']:08X} : {t['count']} -> {t['new_count']} entrées de {t['entry']:#x} octets\n"
            f"{decl}extern \"C\" {ty} {t['_sym']}[{len(vals)}] = {{\n{body}\n}};\n")


def generate(man, p, gen):
    """gen/tables.cpp and gen/ext.json (hooks of the references and of the edits)."""
    gen.mkdir(parents=True, exist_ok=True)
    img = p["img"]
    copies = {t["name"]: bytearray(table_bytes(t, img)) for t in p["tables"]}
    # words inside a moved table that point into a moved table: the copy points to the copy (none in phase 148)
    inner_fix = []
    for t, a, off, host in p["inner"]:
        inner_fix.append((host["name"], a - host["_at"], t["_sym"], off))
    src = ["// Généré par tools/dc/relocate.py (phase 148, docs/dc/253-zones-19-1.md) : copies agrandies des tables.",
           "// Ne pas versionner : les valeurs viennent de l'image.", "// @flags -O4", ""]
    for t in p["tables"]:
        if any(h == t["name"] for h, _, _, _ in inner_fix):
            fail(f"{t['name']} : pointeur interne vers une table déplacée (non pris en charge)")
        src.append(c_array(t, bytes(copies[t["name"]])))
    (gen / "tables.cpp").write_text("\n".join(src))
    hooks = []
    for t, a, v, off, note in p["refs"]:
        hooks.append({"kind": "word", "at": f"{a:08X}", "expect": f"{v:08X}", "target": t["_sym"], "offset": f"{off:X}",
                      "comment": f"{t['name']} : {note}"})
    # edits: grouped into aligned words
    ram = bytearray(img)
    touched = set()
    for e in man.get("edits", []):
        at = hx(e["at"])
        new = halfwords(e["value"], e.get("unit", "h"))
        ram[at - LOAD: at - LOAD + len(new)] = new
        touched |= {(at + i) & ~3 for i in range(len(new))}
    for w in sorted(touched):
        o, nw = struct.unpack_from("<I", img, w - LOAD)[0], struct.unpack_from("<I", ram, w - LOAD)[0]
        why = [e.get("comment", "") for e in man.get("edits", []) if hx(e["at"]) & ~3 <= w < hx(e["at"]) + len(e["expect"]) // 2 + 4]
        hooks.append({"kind": "word", "at": f"{w:08X}", "expect": f"{o:08X}", "value": f"{nw:08X}",
                      "comment": "borne : " + (why[0].split(" :")[0] if why else "")})
    mp = man["_path"]
    ext = {"name": man.get("name", "relocate") + "-gen",
           "comment": f"Généré par tools/dc/relocate.py depuis {os.path.relpath(mp, EP2)}",
           "base": man.get("base", "8CF80000"), "limit": man.get("limit", "8CFFFC00"),
           "stub_at": man.get("stub_at", "8C296D00"),
           "sources": ["tables.cpp"],
           "include": [str((mp.parent / x).resolve()) for x in man.get("include", [])],
           "hooks": hooks}
    (gen / "ext.json").write_text(json.dumps(ext, indent=1, ensure_ascii=False) + "\n")
    return ext, copies, ram


def build(man, out, cdi=None, cdi_out=None, say=print):
    p = plan(man, say)
    gen = out / "gen"
    ext, copies, _ram = generate(man, p, gen)
    say(f"généré : {gen / 'tables.cpp'} ({len(p['tables'])} tables), {gen / 'ext.json'} "
        f"({len(ext['hooks'])} mots : {len(p['refs'])} références, {len(ext['hooks']) - len(p['refs'])} pour les bornes)")
    cmd = [sys.executable, "-I", str(HERE / "extension.py"), str(gen / "ext.json"), "--out", str(out / "ext")]
    if cdi:
        cmd += ["--cdi", str(cdi), "--cdi-out", str(cdi_out)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    (out / "extension.log").write_text(r.stdout + r.stderr)
    if r.returncode:
        fail("extension.py :\n" + (r.stdout + r.stderr)[-3000:])
    say(f"extension.py : {out / 'ext' / 'report.txt'}")
    return check(man, out, say, p)


def check(man, out, say=print, p=None):
    """After the extension: RAM = executable + payload + hooks, as the stub leaves it."""
    p = p or plan(man, lambda s="": None)
    ext_mod = load_module("extension")
    img = p["img"]
    exe = (out / "ext" / "exe.bin").read_bytes()
    pk = (out / "ext" / "package.bin").read_bytes()
    magic, ver, base, size, bss, csum, n, _z = struct.unpack_from("<8I", pk, 0)
    if magic != ext_mod.MAGIC:
        fail("paquet invalide")
    hooks = dict(struct.iter_unpack("<II", pk[32:32 + 8 * n]))
    payload = pk[32 + 8 * n: 32 + 8 * n + size]
    sym = {}
    for line in (out / "ext" / "ext.map").read_text().splitlines():
        v, nm = line.split()[:2]
        sym[nm.lstrip("_")] = int(v, 16)
    ram = bytearray(exe)
    for a, v in hooks.items():
        struct.pack_into("<I", ram, a - LOAD, v)

    def rd(a, k):
        if base <= a < base + size:
            return payload[a - base: a - base + k]
        if base + size <= a < base + size + bss:
            return bytes(k)                        # .bss of the extension, zeroed by the stub
        return bytes(ram[a - LOAD: a - LOAD + k])
    ok = True
    expected = set()
    # 1. copies
    for t in p["tables"]:
        new = sym.get(t["_sym"])
        if new is None:
            fail(f"{t['_sym']} absent de ext.map")
        miss = [x for x in table_syms(t).values() if x not in sym]
        if miss:
            fail(f"{t['name']} : symboles absents de ext.map : {miss}")
        want = table_bytes(t, img, sym)
        got = rd(new, len(want))
        orig = img[t["_at"] - LOAD: t["_at"] - LOAD + t["_old"]]
        kept = [i for i in range(t["count"]) if str(i) not in t.get("entries", {})]   # entries not replaced
        e = t["entry"]
        same_old = t.get("bss") or all(got[i * e:(i + 1) * e] == orig[i * e:(i + 1) * e] for i in kept)
        good = got == want and same_old
        ok &= bool(good)
        t["_newat"] = new
        say(f"- copie {t['name']} : {t['_at']:08X} -> {new:08X} ({t['_new']} octets) : "
            f"{'anciennes entrées identiques' if good else 'DIFFÉRENTE'}"
            + (f" ({len(kept)}/{t['count']}), entrées posées {sorted(int(k) for k in t.get('entries', {}))} conformes" if good else ""))
    # 2. references read back
    nref = 0
    for t, a, v, off, note in p["refs"]:
        got = struct.unpack_from("<I", ram, a - LOAD)[0]
        good = got == t["_newat"] + off and struct.unpack_from("<I", img, a - LOAD)[0] == v
        ok &= good
        nref += good
        expected.add(a)
        if not good:
            say(f"  ÉCHEC référence {a:08X} : {got:08X} au lieu de {t['_newat'] + off:08X}")
    say(f"- références réécrites relues : {nref}/{len(p['refs'])}")
    # 3. edits
    nedit = 0
    for e in man.get("edits", []):
        at = hx(e["at"])
        new = halfwords(e["value"], e.get("unit", "h"))
        good = bytes(ram[at - LOAD: at - LOAD + len(new)]) == new
        ok &= good
        nedit += good
        expected |= {(at + i) & ~3 for i in range(len(new))}
    say(f"- bornes relues : {nedit}/{len(man.get('edits', []))}")
    # 4. hooks of the included manifests (detours, words)
    inc = []
    for x in man.get("include", []):
        sub = ext_mod.load_manifest(man["_path"].parent / x)
        for h in sub["hooks"]:
            a = hx(h["at"])
            inc += [a, a + 4, a + 8] if h["kind"] == "detour" else [a]
    expected |= set(inc)
    stray = sorted(set(hooks) - expected)
    missing = sorted(expected - set(hooks))
    ok &= not stray and not missing
    say(f"- mots posés par le talon : {len(hooks)} = {len(p['refs'])} références + {len(expected) - len(p['refs']) - len(inc)} "
        f"de bornes + {len(inc)} des manifestes inclus" + (f" ; HORS PLAN {[f'{x:08X}' for x in stray]}" if stray else "")
        + (f" ; MANQUANTS {[f'{x:08X}' for x in missing]}" if missing else ""))
    # 5. no other difference with the relink A, original tables intact
    patches = [(hx(a), len(bytes.fromhex(b))) for a, b in re.findall(r"^([0-9A-F]{8}) ([0-9a-f]+)$",
                                                                        (out / "ext" / "main.patch").read_text(), re.M)]
    diff = [LOAD + i for i in range(0, len(img), 4) if ram[i:i + 4] != img[i:i + 4]]
    other = [x for x in diff if x not in hooks and not any(a <= x < a + k for a, k in patches)]
    ok &= not other
    say(f"- RAM après le talon contre le relink A : {len(diff)} mots différents, tous des mots posés ou des patchs de "
        f"tools/dc/extension.py ({', '.join(f'{a:08X}+{k}' for a, k in patches)})" + (f" ; AUTRES {other[:6]}" if other else ""))
    intact = all(bytes(ram[t["_at"] - LOAD: t["_at"] - LOAD + t["_old"]]) == img[t["_at"] - LOAD: t["_at"] - LOAD + t["_old"]]
                 for t in p["tables"])
    ok &= intact
    say(f"- tables d'origine dans la RAM : {'intactes' if intact else 'MODIFIÉES'} ({len(p['tables'])} tables)")
    # 6. old ranges: no pointer word left on them, outside the decisions of the manifest
    ptr = load_module("pointers")
    m = ptr.Model()
    words = m.classify()
    left = []
    for t in p["tables"]:
        lo, hi = t["_at"], t["_at"] + t["_old"]
        ign = {hx(x) for x in t.get("ignore", [])}
        for w in words:
            if w.cls == "P" and lo <= struct.unpack_from("<I", ram, w.a - LOAD)[0] < hi and not lo <= w.a < hi \
                    and w.a not in ign:
                left.append((t["name"], w.a))
    ok &= not left
    say(f"- mots P qui visent encore une table d'origine (hors 'ignore') : {len(left)}"
        + (f" {[(n, f'{a:08X}') for n, a in left[:6]]}" if left else ""))
    say(f"contrôle : {'OK' if ok else 'ÉCHEC'}")
    if not ok:
        fail("contrôle en échec")
    return dict(hooks=hooks, ram=ram, sym=sym, tables=p["tables"], refs=p["refs"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["inventory", "plan", "build", "check"])
    ap.add_argument("manifest", nargs="?")
    ap.add_argument("--out")
    ap.add_argument("--cdi")
    ap.add_argument("--cdi-out")
    ap.add_argument("--check", action="store_true", help="inventory: compare with symbols/zone-floor-index.csv")
    a = ap.parse_args()
    if a.cmd == "inventory":
        rows = inventory_rows()
        text = inventory_text(rows)
        kinds = {}
        for r in rows:
            kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
        print("inventaire : " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())))
        if a.check:
            same = INVENTORY.exists() and INVENTORY.read_text() == text
            print(f"{INVENTORY.relative_to(EP2)} : {'identique' if same else 'DIFFÉRENT'}")
            return 0 if same else 1
        INVENTORY.write_text(text)
        print(f"écrit : {INVENTORY.relative_to(EP2)}")
        return 0
    if not a.manifest:
        fail("manifeste attendu")
    man = load_manifest(a.manifest)
    if a.cmd == "plan":
        p = plan(man)
        for t, at, v, off, note in p["refs"]:
            print(f"  {at:08X}  {v:08X} -> {t['_sym']}+{off:X}  {note}")
        for name, at, kind, v, note in p["ignored"]:
            print(f"  {at:08X}  ignoré ({name}, {kind} {v:08X}) {note}")
        for e in man.get("edits", []):
            print(f"  {hx(e['at']):08X}  {e['expect']} -> {e['value']}  {e.get('comment', '')}")
        return 0
    if not a.out:
        fail("--out attendu")
    out = pathlib.Path(a.out).resolve()
    if str(out).startswith(str(EP2) + os.sep) or str(out).startswith(str(ROOT) + os.sep):
        fail("la sortie contient le jeu : la garder hors du dépôt")
    out.mkdir(parents=True, exist_ok=True)
    if a.cmd == "build":
        build(man, out, a.cdi, a.cdi_out)
    else:
        check(man, out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
