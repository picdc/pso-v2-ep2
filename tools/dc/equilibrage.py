#!/usr/bin/env python3
"""Phase 257 (docs/dc/377-option-equilibrage.md) : option de construction « équilibrage GC », commune à toutes les tables.

  --equilibrage gc        défaut (phase 287) : tables du GC pour les 4 difficultés
  --equilibrage ep        les tables du disque (Enhancement Pack), comme avant la phase 257
  --equilibrage gc:LISTE  tables du GC pour les difficultés de LISTE, lettres parmi N H V U (gc:U, gc:VU)

tools/dc/zone216.py (donc toute chaîne qui la reprend, dont tools/dc/image260.py) appelle configure() : l'option est retirée
de la ligne de commande avant les argparse, le choix est écrit dans le journal et dans DOSSIER_DE_TRAVAIL/equilibrage.json.

Tables :
  gc(difficulte)  difficulte 0..3 (ou N H V U) : tables par difficulté (ItemPT, ItemRT, BattleParam), ligne par ligne
  gc_any()        tables sans difficulté (ItemPMT, PlyLevelTbl) : GC dès qu'une difficulté est en gc
Sans configure() (outil lancé seul), tout vaut gc, comme le défaut (phase 287).
"""
import json
import pathlib
import sys

LETTERS = "NHVU"
OPTION = "--equilibrage"
DEFAUT = "gc"                 # phase 287 : décision de l'utilisateur du 2026-12-22
CHOICE = frozenset(range(4))  # difficultés en gc (0 Normal, 1 Hard, 2 Very Hard, 3 Ultimate)
RAW = DEFAUT


def parse(value):
    """'ep' -> {} ; 'gc' -> {0,1,2,3} ; 'gc:VU' -> {2,3}. Toute autre valeur : SystemExit."""
    v = value.strip()
    if v == "ep":
        return frozenset()
    if v == "gc":
        return frozenset(range(4))
    if v.startswith("gc:") and v[3:] and all(c in LETTERS for c in v[3:]):
        return frozenset(LETTERS.index(c) for c in v[3:])
    raise SystemExit(f"{OPTION} {value!r} : ep, gc ou gc:LISTE attendu (LISTE : lettres parmi N H V U, ex. gc:U, gc:VU)")


def take(argv):
    """Retire de argv « --equilibrage X » ou « --equilibrage=X » ; rend X (None si absente). Deux fois : SystemExit."""
    out, found, i = [], [], 0
    while i < len(argv):
        a = argv[i]
        if a == OPTION:
            if i + 1 >= len(argv):
                raise SystemExit(f"{OPTION} : valeur manquante")
            found.append(argv[i + 1])
            i += 2
        elif a.startswith(OPTION + "="):
            found.append(a.partition("=")[2])
            i += 1
        else:
            out.append(a)
            i += 1
    if len(found) > 1:
        raise SystemExit(f"{OPTION} donnée {len(found)} fois : {found}")
    argv[:] = out
    return found[0] if found else None


def set_choice(value):
    global CHOICE, RAW
    CHOICE, RAW = parse(value), value


def gc(difficulte):
    """Table par difficulté : True si cette difficulté prend la table GC."""
    d = LETTERS.index(difficulte) if isinstance(difficulte, str) else difficulte
    if d not in range(4):
        raise ValueError(f"difficulté {difficulte!r}")
    return d in CHOICE


def gc_any():
    """Table sans difficulté (ItemPMT, PlyLevelTbl) : GC dès qu'une difficulté est en gc."""
    return bool(CHOICE)


def describe():
    return {"option": RAW, "gc": [LETTERS[d] for d in sorted(CHOICE)], "gc_any": gc_any()}


def configure(work, argv=None):
    """Lit l'option (une fois par construction), l'écrit dans le journal et dans WORK/equilibrage.json."""
    v = take(sys.argv if argv is None else argv)
    set_choice(DEFAUT if v is None else v)
    p = pathlib.Path(work) / "equilibrage.json"
    p.write_text(json.dumps(describe(), ensure_ascii=False) + "\n", encoding="utf-8")
    d = describe()
    print(f"phase 257 : équilibrage {d['option']} ; tables GC pour {''.join(d['gc']) or 'aucune difficulté'}"
          f" ; ItemPMT et PlyLevelTbl : {'GC' if d['gc_any'] else 'disque'}")
    return d


if __name__ == "__main__":
    raise SystemExit(__doc__)
