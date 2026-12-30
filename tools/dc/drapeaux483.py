#!/usr/bin/env python3
"""Phase 483 (docs/dc/629) : drapeaux de quête des quêtes DC servies, et numéros libres des drapeaux renumérotés.

  python3 -I tools/dc/drapeaux483.py QUESTS_DIR [--json SORTIE]

Pour chaque quête DC servie (*-dc-*.bin ou .bind) : opcodes 0x13 à 0x17 (gset, gclear, grev, glet, gget, seuls à viser un drapeau
de quête sur la Ver.2), désassemblés par quest216 (opcodes de nos extensions compris). Contrôle : les numéros visés par
quest216.FLAG_REMAP ne sont employés que par leur quête, et aucun drapeau d'origine renuméroté n'y reste ; les fins ajoutées
(quest452.END_483) sont posées par leur quête et ouvrent la suivante.
"""
import argparse
import collections
import importlib.util
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
NAMES = {0x13: "gset", 0x14: "gclear", 0x15: "grev", 0x16: "glet", 0x17: "gget"}
# Drapeaux du jeu DC (doc 315a §4.1, doc 628 §1) : code du jeu, liste hors ligne (QTOFFTITLELIST +0x1D0/+0x1D2), extensions.
GAME = {0x0B, 0x0C, *range(0x14, 0x38), 0x41, *range(0x42, 0x64), *range(0x64, 0x96)}


def _load(name):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


def inventory(quests):
    """{« dossier/qNNNN »: {"numero": n, "gset": [...], ...}} de toutes les quêtes DC servies sous quests."""
    quest216, quest452, zone144, quest450 = (_load(n) for n in ("quest216", "quest452", "zone144", "quest450"))
    rom = (EP2 / "decomp/build/baserom.bin").read_bytes()
    fmts = zone144.op_formats(rom)
    full = dict(fmts)
    for op, (_n, f, _h, _d) in quest216.NEW_OPS.items():
        full.setdefault(quest216.dc_index(op), (f, None))
    files = collections.defaultdict(list)
    for p in sorted(pathlib.Path(quests).rglob("*-dc-*.bin*")):
        m = re.match(r"(.+)-dc-([a-z])\.(bin|bind)$", p.name)
        if m:
            files[(p.parent.name, m.group(1))].append((m.group(2), p))
    res = {}
    for (cat, name), lst in sorted(files.items()):
        lst.sort(key=lambda x: "ejgfs".find(x[0]) if x[0] in "ejgfs" else 9)
        raw = lst[0][1].read_bytes()
        if lst[0][1].suffix == ".bin":
            raw = quest450.unprs(raw)
        q = quest216.Quest(raw)
        code = bytes(q.code)
        prog = quest216.disasm(code, q.labels, full, quest452.data_spans(code, q.labels, fmts))
        d = collections.defaultdict(set)
        for _a, op, args in prog:
            if op in NAMES:
                d[NAMES[op]].add(args[0])
        res[f"{cat}/{name}"] = {"numero": q.number, **{k: sorted(v) for k, v in d.items()}}
    return res


def used(entry):
    return {f for k in NAMES.values() for f in entry.get(k, [])}


def check(inv):
    """[faute] : numéro renuméroté employé ailleurs, drapeau d'origine encore là, numéro du jeu DC visé."""
    quest216 = _load("quest216")
    faults = []
    for key, m in quest216.FLAG_REMAP.items():
        mine = [k for k, v in inv.items() if v["numero"] == key and re.search(r"/q9\d{3}$", k)]
        if not mine:
            faults.append(f"clé {key} : quête servie absente")
        for new in m.values():
            if new in GAME:
                faults.append(f"{new:#x} : drapeau du jeu DC")
            others = [k for k, v in inv.items() if k not in mine and new in used(v)]
            if others:
                faults.append(f"{new:#x} employé aussi par {others}")
        for k in mine:
            left = set(m) & used(inv[k])
            if left:
                faults.append(f"{k} : drapeaux d'origine restés {sorted(hex(x) for x in left)}")
            if not set(m.values()) <= used(inv[k]):
                faults.append(f"{k} : numéros neufs absents")
    return faults


def check_fins(inv):
    """[faute] : chaque quête de quest452.END_483 pose son drapeau de fin ; aucune autre quête servie ne le touche, sauf les
    natives DC du Gouvernement (government-console-ep1/qNNN de newserv, mêmes drapeaux que le BB) ; le drapeau ouvre une case
    suivante : une quête de CHAIN_483 ou la native DC qui suit la native de la même case."""
    quest452 = _load("quest452")
    natives = {v["numero"]: k for k, v in inv.items() if re.fullmatch(r"government-console-ep1/q\d{3}", k)}
    faults, seen = [], 0
    for n, f in quest452.END_483.items():
        k = f"government-console-ep1/q{9000 + n}"
        if k not in inv:                                   # q9187 n'est pas servie (doc 629 §1)
            continue
        seen += 1
        if f not in inv[k].get("gset", []):
            faults.append(f"{k} : fin {f:#x} non posée")
        others = [x for x, v in inv.items() if x != k and x not in natives.values() and f in used(v)]
        if others:
            faults.append(f"{f:#x} employé aussi par {others}")
        if f in GAME:
            faults.append(f"{f:#x} : drapeau du jeu DC")
        case = inv[k]["numero"]                            # numéro d'en-tête : celui de la native de la même case
        if f not in inv.get(natives.get(case, ""), {}).get("gset", []):
            faults.append(f"{k} : la native q{case} ne pose pas {f:#x}")
        if f"F_{f:04X}" not in quest452.CHAIN_483.values() and case + 1 not in natives and n != 188:
            faults.append(f"{k} : sa fin {f:#x} n'ouvre aucune quête servie")
    if seen < 8:
        faults.append(f"fins ajoutées : {seen} quêtes servies sur 8")
    return faults


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("quests")
    ap.add_argument("--json", type=pathlib.Path)
    a = ap.parse_args()
    inv = inventory(a.quests)
    if a.json:
        a.json.write_text(json.dumps(inv, indent=1, ensure_ascii=False))
    faults = check(inv) + check_fins(inv)
    print(f"{len(inv)} quêtes DC ; " + ("contrôle : OK" if not faults else "FAUTES :\n  " + "\n  ".join(faults)))
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
