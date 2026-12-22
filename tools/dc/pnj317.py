#!/usr/bin/env python3
"""Phase 317 (docs/dc/437-pnj-image-commune.md) : les PNJ équipiers de la phase 170 dans l'image commune.

  (absente)              défaut : equipiers, experience, armes, ranimer (les choix par défaut de tools/dc/npc170.py)
  --pnj off              rien de la phase 170 dans l'image
  --pnj LISTE            patchs choisis parmi equipiers, experience, armes, ranimer, infini ; ou « tout »
  --pnj-atomiseurs N     atomiseurs lunaires par PNJ (0 à 10, défaut 3)

Les patchs deviennent une unité de l'extension (8CF80000), pas du code dans le dictionnaire vide :
- ext/npc170/npc170.cpp est lié dans l'extension ; ses trois mots (vtable, pool, table 6x69) sont des branchements ;
- les trampolines en assembleur des anciens patchs (ExpShare, NpcRevive, NpcInfiniteItems) sont assemblés par cet outil,
  vérifiés indépendants de leur adresse, et posés en données de l'extension (tableau de mots) ;
- les octets changés dans le code du jeu sont ceux de npc170.OLD, écrits en mots avec « expect » ; le mot qui visait le
  trampoline du dictionnaire (8C296BA0, 8C296C00, 8C296C80) vise maintenant celui de l'extension.

tools/dc/image260.py (donc tools/dc/zone249.py) appelle configure() : les options sont retirées de la ligne de commande
avant les argparse ; le choix est écrit dans le journal et dans DOSSIER_DE_TRAVAIL/pnj.json.
"""
import importlib.util
import json
import pathlib
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
OPTION, ATOM = "--pnj", "--pnj-atomiseurs"
SRC = EP2 / "ext" / "npc170" / "npc170.cpp"
ATOM_LINE = 'extern "C" long npc170_atomizers = 3;'
# trampoline du dictionnaire (npc170.OLD) -> symbole dans l'extension
TRAMPS = {"experience": "npc317_exp", "ranimer": "npc317_spark", "infini": "npc317_infinite"}


def _npc170():
    if "npc170" not in sys.modules:
        spec = importlib.util.spec_from_file_location("npc170", HERE / "npc170.py")
        m = importlib.util.module_from_spec(spec)
        argv, sys.argv = sys.argv, ["npc170"]
        try:
            spec.loader.exec_module(m)
        finally:
            sys.argv = argv
        sys.modules["npc170"] = m
    return sys.modules["npc170"]


def _value(argv, name):
    """Retire « name V » ou « name=V » de argv ; rend V ou None."""
    found = [i for i, a in enumerate(argv) if a == name or a.startswith(name + "=")]
    if len(found) > 1:
        raise SystemExit(f"{name} donnée {len(found)} fois")
    if not found:
        return None
    i = found[0]
    if argv[i] == name:
        if i + 1 >= len(argv) or argv[i + 1].startswith("--"):
            raise SystemExit(f"{name} : valeur manquante")
        v = argv[i + 1]
        del argv[i:i + 2]
    else:
        v = argv[i].split("=", 1)[1]
        del argv[i]
    return v


def take(argv):
    """Retire les options de argv ; rend (patchs, atomiseurs)."""
    npc = _npc170()
    s = _value(argv, OPTION)
    n = _value(argv, ATOM)
    if s is None:
        patches = list(npc.DEFAULT)
    elif s.strip() == "off":
        patches = []
    else:
        if not s.strip():
            raise SystemExit(f"{OPTION} : liste vide (pour tout couper : {OPTION} off)")
        patches = npc.parse_patches(s)
        if len(set(patches)) != len(patches):
            raise SystemExit(f"{OPTION} : patch répété")
    try:
        atomizers = 3 if n is None else int(n)
    except ValueError:
        raise SystemExit(f"{ATOM} : entier attendu")
    if not 0 <= atomizers <= 10:
        raise SystemExit(f"{ATOM} : 0 à 10")
    if n is not None and "equipiers" not in patches:
        raise SystemExit(f"{ATOM} sans le patch equipiers")
    return [p for p in npc.PATCHES if p in patches], atomizers


def trampoline(text, work):
    """Octets du trampoline, assemblé à deux adresses : ils doivent être les mêmes (code indépendant de l'adresse)."""
    npc = _npc170()
    a = npc.assemble(text, 0x8CF80000, pathlib.Path(work) / "a")
    b = npc.assemble(text, 0x8CF80104, pathlib.Path(work) / "b")
    if a != b:
        raise SystemExit("trampoline dépendant de son adresse")
    return a


def words_of(a, old, new, exe):
    """Écriture (a, old, new) en mots alignés : [(adresse, attendu, nouveau)]."""
    lo, hi = a & ~3, (a + len(new) + 3) & ~3
    cur = bytearray(exe[lo - 0x8C010000:hi - 0x8C010000])
    if cur[a - lo:a - lo + len(old)] != old:
        raise SystemExit(f"{a:08X} : octets en place inattendus")
    want = bytearray(cur)
    want[a - lo:a - lo + len(new)] = new
    return [(x, struct.unpack_from("<I", cur, x - lo)[0], struct.unpack_from("<I", want, x - lo)[0])
            for x in range(lo, hi, 4)]


def plan(patches, work, exe=None):
    """(hooks du manifeste, {symbole: octets} des trampolines)."""
    npc = _npc170()
    exe = npc.read_dec() if exe is None else exe
    hooks, tramps = [], {}
    if "equipiers" in patches:
        for at, orig, sym, what in npc.HOOKS:
            hooks.append({"kind": "word", "at": f"{at:08X}", "expect": f"{orig:08X}", "target": sym.lstrip("_"),
                          "comment": f"phase 170, equipiers : {what}"})
    for k in patches:
        if k == "equipiers":
            continue
        zone_addr = None
        for a, old, new in npc.OLD[k]:
            if "\n" in new:                                  # trampoline du dictionnaire : dans l'extension
                zone_addr = a
                tramps[TRAMPS[k]] = trampoline(new, pathlib.Path(work) / "asm" / TRAMPS[k])
        for a, old, new in npc.OLD[k]:
            if "\n" in new:
                continue
            new = bytes.fromhex(new)
            old = bytes.fromhex(old) if old else exe[a - npc.LOAD:a - npc.LOAD + len(new)]
            for x, e, v in words_of(a, old, new, exe):
                h = {"kind": "word", "at": f"{x:08X}", "expect": f"{e:08X}"}
                if v == zone_addr:
                    h["target"] = TRAMPS[k]
                else:
                    h["value"] = f"{v:08X}"
                h["comment"] = f"phase 170, {k}"
                hooks.append(h)
    return hooks, tramps


def tramp_source(tramps):
    lines = ["// Généré par tools/dc/pnj317.py (phase 317) à partir des trampolines de tools/dc/npc170.py : ne pas éditer.",
             "// Code SH-4 indépendant de son adresse, posé en données de l'extension (le talon écrit et vide les caches",
             "// sur toute la charge, docs/dc/247).", 'extern "C" {']
    for name, b in sorted(tramps.items()):
        w = struct.unpack(f"<{len(b) // 4}I", b)
        lines.append(f"unsigned long {name}[{len(w)}] = {{")
        lines += ["    " + ", ".join(f"0x{x:08X}" for x in w[i:i + 6]) + "," for i in range(0, len(w), 6)]
        lines.append("};")
    lines.append("}")
    return "\n".join(lines) + "\n"


def manifest(patches, atomizers, work, exe=None):
    """Écrit DOSSIER/pnj317/ext.json (et ses sources générées) ; rend son chemin, ou None sans patch."""
    if not patches:
        return None
    d = pathlib.Path(work) / "pnj317"
    d.mkdir(parents=True, exist_ok=True)
    hooks, tramps = plan(patches, d, exe)
    sources = []
    if "equipiers" in patches:
        if atomizers == 3:
            sources.append(str(SRC))
        else:
            t = SRC.read_text(encoding="utf-8")
            if t.count(ATOM_LINE) != 1:
                raise SystemExit(f"{SRC} : ligne des atomiseurs introuvable")
            # 0 irait en .bss, que le paquet ne charge pas avec une valeur : -1 (le code teste > 0)
            v = atomizers if atomizers else -1
            (d / "npc170.cpp").write_text(t.replace(ATOM_LINE, ATOM_LINE.replace("= 3;", f"= {v};")), encoding="utf-8")
            sources.append("npc170.cpp")
    if tramps:
        (d / "tramp317.cpp").write_text(tramp_source(tramps), encoding="utf-8")
        sources.append("tramp317.cpp")
    man = {"name": "pnj317",
           "comment": "Phase 317 (docs/dc/437-pnj-image-commune.md) : PNJ équipiers de la phase 170 (docs/dc/290-pnj.md), "
                      f"patchs {', '.join(patches)} ; généré par tools/dc/pnj317.py.",
           "base": "8CF80000", "limit": "8CFFFC00", "stub_at": "8C296D00",
           "sources": sources, "hooks": hooks}
    p = d / "ext.json"
    p.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return p


def configure(work, zone154, argv=None):
    """Lit les options ; ajoute l'unité à la chaîne si un patch est choisi. Rend (patchs, atomiseurs)."""
    patches, atomizers = take(sys.argv if argv is None else argv)
    if work:
        p = manifest(patches, atomizers, work)
        if p:
            zone154.INCLUDES.append(p)
        (pathlib.Path(work) / "pnj.json").write_text(
            json.dumps({"pnj": patches, "atomiseurs": atomizers if "equipiers" in patches else None}) + "\n",
            encoding="utf-8")
    print("phase 317 : PNJ équipiers " + (f"{', '.join(patches)}" + (f" ; {atomizers} atomiseurs par PNJ"
                                                                      if "equipiers" in patches else "")
                                          if patches else "absents (--pnj off)"))
    return patches, atomizers


if __name__ == "__main__":
    raise SystemExit(__doc__)
