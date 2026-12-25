#!/usr/bin/env python3
"""Phase 250 (docs/dc/370-regles-gc.md) : bloc d'options des règles GC, commun à Lieux et Objets.

Le bloc : 48 octets en 8C2B7D40 (ext/regles250/include/regles.h), un par règle, 1 = règle GC (défaut), 0 = Ver.2.
Les octets 32 à 35 ne sont pas des règles : le mot 8C2B7D60 est EXT298_PORTE (doc 413).
Il est écrit au démarrage par le talon de l'extension : onze mots de ext/regles250/core.json.

Construction : tools/dc/zone216.py (donc toute chaîne qui le reprend) appelle configure(). Elle retire de la ligne de
commande les options « --regle-off N » (répétables, N de 0 à 31 et de 36 à 47), écrit la copie de travail regles250.json avec ces
octets à 0, et l'ajoute aux manifestes liés. Exemple :

  python3 -I tools/dc/zone219.py build ... --regle-off 16 --regle-off 17

Contrôle : python3 -I tools/dc/regles250.py check  (usages regle(N) dans ext/ contre le tableau du doc 370).
"""
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
EXT = EP2 / "ext" / "regles250"
HEADER = EXT / "include" / "regles.h"
CORE = EXT / "core.json"
DOC = EP2 / "docs" / "dc" / "370-regles-gc.md"
LIEUX, TROU = range(0, 16), range(32, 36)      # le reste : Objets ; TROU : EXT298_PORTE
# Modules des règles, liés après le bloc (un dossier ext/NOM/core.json chacun).
MODULES = ["regles251", "regles252", "regles253", "regles255", "regles288", "regles289", "regles290", "regles291", "regles301", "regles303", "regles350", "regles325", "regles352", "regles353", "regles403", "regles432"]   # regles254 : inclus par ext/items176 (cas 6 de 8C1C93B8)
USE = re.compile(r"\bregle\(\s*([^)\s]*)\s*\)")


def layout():
    """Adresse et taille du bloc, lues dans l'en-tête (seule source)."""
    t = HEADER.read_text(encoding="utf-8")
    addr = int(re.search(r"#define EXT_REGLES\s+0x([0-9A-Fa-f]{8})", t).group(1), 16)
    n = int(re.search(r"#define EXT_REGLES_N\s+(\d+)", t).group(1))
    return addr, n


def values(off=()):
    addr, n = layout()
    b = bytearray([1] * n)
    for k in off:
        if not 0 <= k < n or k in TROU:
            raise SystemExit(f"--regle-off {k} : numéro hors du bloc (0 à {n - 1}, sauf {TROU[0]} à {TROU[-1]})")
        b[k] = 0
    return bytes(b)


def manifest(work, off=()):
    """Copie de travail de ext/regles250/core.json, octets de off à 0."""
    addr, n = layout()
    man = json.loads(CORE.read_text(encoding="utf-8"))
    b = values(off)
    words = {addr + 4 * i: int.from_bytes(b[4 * i:4 * i + 4], "little") for i in range(n // 4) if 4 * i not in TROU}
    if sorted(int(h["at"], 16) for h in man["hooks"]) != sorted(words):
        raise SystemExit(f"{CORE} : mots du bloc différents de l'en-tête ({addr:08X}, {n} octets)")
    for h in man["hooks"]:
        h["value"] = f"{words[int(h['at'], 16)]:08X}"
    man["sources"] = []
    man["comment"] += f" ; règles désactivées : {sorted(off) or 'aucune'}"
    p = pathlib.Path(work) / "regles250.json"
    p.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return p


def take_off(argv):
    """Retire de argv les paires « --regle-off N » (avant l'analyse de zone154) ; rend les numéros."""
    off, out, i = set(), [], 0
    while i < len(argv):
        if argv[i] == "--regle-off" or argv[i].startswith("--regle-off="):
            v = argv[i].partition("=")[2] if "=" in argv[i] else (argv[i + 1] if i + 1 < len(argv) else "")
            i += 1 if "=" in argv[i] else 2
            try:
                off.add(int(v, 0))
            except ValueError:
                raise SystemExit(f"--regle-off {v!r} : numéro attendu")
        else:
            out.append(argv[i])
            i += 1
    argv[:] = out
    return off


def configure(work, zone154, argv=None):
    off = take_off(sys.argv if argv is None else argv)
    p = manifest(work, off)
    for q in [p] + [EP2 / "ext" / m / "core.json" for m in MODULES]:
        if q not in zone154.INCLUDES:
            zone154.INCLUDES.append(q)
    addr, n = layout()
    print(f"phase 250 : bloc des règles GC en {addr:08X}..{addr + n:08X} ; désactivées : {sorted(off) or 'aucune'}")
    return off


def table(doc=DOC):
    """Lignes du tableau du doc 370 : {numéro: {nom, session, phase, fonction}}."""
    rows = {}
    for line in doc.read_text(encoding="utf-8").splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(c) >= 6 and c[0].isdigit():
            rows[int(c[0])] = dict(nom=c[1], session=c[2], phase=c[3], fonction=c[4], etat=c[5])
    return rows


def usages(root=EP2 / "ext"):
    """Usages regle(N) dans les sources et en-têtes de ext/ : {N: [fichiers]} ; un N non numérique est une erreur."""
    out, bad = {}, []
    for p in sorted(root.rglob("*")):
        if p.suffix not in (".c", ".cpp", ".h") or p.resolve() == HEADER.resolve() or not p.is_file():
            continue
        for m in USE.finditer(p.read_text(encoding="utf-8", errors="replace")):
            rel = str(p.relative_to(root.parent))
            if m.group(1).isdigit():
                out.setdefault(int(m.group(1)), []).append(rel)
            else:
                bad.append(f"{rel} : regle({m.group(1)}) (numéro en chiffres attendu)")
    return out, bad


def problems(doc=DOC, root=EP2 / "ext"):
    _a, n = layout()
    rows, (used, bad) = table(doc), usages(root)
    err = list(bad)
    for k, files in sorted(used.items()):
        r = rows.get(k)
        if k >= n or k in TROU:
            err.append(f"regle({k}) : hors du bloc de {n} octets ({files[0]})")
        elif not r or not r["nom"] or r["nom"].startswith("("):
            err.append(f"regle({k}) : pas de ligne remplie dans le doc 370 ({files[0]})")
        elif not re.search(r"8C[0-9A-F]{6}", r["fonction"]):
            err.append(f"regle({k}) : fonction Ver.2 absente du doc 370")
    for k, r in rows.items():
        if k >= n or k in TROU:
            err.append(f"doc 370 : ligne {k} hors du bloc")
        elif (k in LIEUX) != (r["session"] == "Lieux"):
            err.append(f"doc 370 : ligne {k} donnée à {r['session']}")
    return err


if __name__ == "__main__":
    if sys.argv[1:] != ["check"]:
        raise SystemExit(__doc__)
    used, _b = usages()
    for e in problems():
        print("ERREUR :", e)
    print(f"usages : {dict(sorted(used.items())) or 'aucun'}")
    sys.exit(1 if problems() else 0)
