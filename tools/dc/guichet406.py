#!/usr/bin/env python3
"""Phases 406 et 407 (docs/dc/505-guichet-pnj.md) : recruter un PNJ équipier au guichet de la guilde (ext/guichet406).

  (absente)                          le menu est dans l'image, PNJ au niveau du joueur
  --guichet off                      menu d'origine
  --guichet-niveau joueur|modele     niveau du PNJ : celui du joueur (défaut), ou base du modèle + 0, 25, 50, 150
  --quetes-servies DIR               phase 492 : quêtes DC servies (newserv system/quests) relues pour la table des places ;
                                     sans elle, tools/dc/pnj492.py SERVIES

Phase 492 (docs/dc/638-pnj-places-reservees.md) : la table ext492_places est écrite dans la copie de guichet406.cpp, avant le
code (zone154.BEFORE_CODE) : places prises par les PNJ des scripts de quête du disque construit et des quêtes servies.

tools/dc/image260.py appelle configure() : les options sont retirées de la ligne de commande avant les argparse.
"""
import importlib.util
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
MANIFESTE = EP2 / "ext" / "guichet406" / "core.json"
LIGNE = "long ext407_niveau = 1;"
TABLE = "Place492 ext492_places[64] = {{0xFFFF, 0}};"
NIVEAUX = {"joueur": 1, "modele": 2}


def take(argv, value):
    """Retire les options de argv ; rend None (off) ou « joueur » | « modele »."""
    g, n = value(argv, "--guichet"), value(argv, "--guichet-niveau")
    if g not in (None, "off"):
        raise SystemExit("--guichet : seule valeur, off")
    if n is not None and n not in NIVEAUX:
        raise SystemExit("--guichet-niveau : joueur ou modele")
    if g == "off":
        if n:
            raise SystemExit("--guichet-niveau sans le guichet")
        return None
    return n or "joueur"


def source(niveau, table=None):
    """guichet406.cpp avec le niveau choisi et la table des places (dict numéro -> masque ; None : vide)."""
    t = (MANIFESTE.parent / "guichet406.cpp").read_text(encoding="utf-8")
    if t.count(LIGNE) != 1 or t.count(TABLE) != 1:
        raise SystemExit("guichet406.cpp : ligne du niveau ou de la table introuvable")
    t = t.replace(LIGNE, LIGNE.replace("1;", f"{NIVEAUX[niveau]};"))
    if table:
        if len(table) >= 64:
            raise SystemExit(f"table des places : {len(table)} numéros, 63 au plus")
        t = t.replace(TABLE, TABLE.replace("{{0xFFFF, 0}}", "{" + _pnj().source_c(table) + "}"))
    return t


def _pnj():
    if "pnj492" not in sys.modules:
        s = importlib.util.spec_from_file_location("pnj492", HERE / "pnj492.py")
        sys.modules["pnj492"] = importlib.util.module_from_spec(s)
        s.loader.exec_module(sys.modules["pnj492"])
    return sys.modules["pnj492"]


def manifest(niveau, work):
    d = pathlib.Path(work) / "guichet406"
    d.mkdir(parents=True, exist_ok=True)
    (d / "guichet406.cpp").write_text(source(niveau), encoding="utf-8")
    (d / "core.json").write_text(MANIFESTE.read_text(encoding="utf-8"), encoding="utf-8")
    return d / "core.json"


def places(niveau, work, servies, rom=None):
    """Fonction de zone154.BEFORE_CODE : table des places tirée des scripts, écrite dans la copie de guichet406.cpp."""
    def ecrire(add, repl, iso, _work, say):
        P = _pnj()
        ctx = P.Contexte(rom)
        norme = lambda p: "/" + p.lstrip("/")                                       # noqa: E731
        disque = {norme(p): b for p, b in P.quetes_du_disque(iso.files, iso.read_file).items()}
        for d in (repl, add):                                                       # comme l'image : remplacés, puis ajoutés
            disque.update({norme(p): b for p, b in P.quetes_du_disque(d, d.__getitem__).items()})
        td, dd = P.table_fichiers(disque, ctx)
        if servies:
            ts = P.fusion(P.table_servies(servies, ctx)[0])
            if ts != P.SERVIES:
                say(f"phase 492 : quêtes servies de {servies} différentes de pnj492.SERVIES (refaire « pnj492.py servies »)")
        else:
            ts = P.SERVIES
        t = P.fusion(td, ts)
        (pathlib.Path(work) / "guichet406" / "guichet406.cpp").write_text(source(niveau, t), encoding="utf-8")
        pleines = sorted(n for n, m in t.items() if m == P.TOUTES)
        say(f"phase 492 : places des PNJ de quête, {sum(1 for v in dd.values() if v[2])} scripts du disque à PNJ sur {len(dd)}, "
            f"quêtes servies {'relues dans ' + str(servies) if servies else 'de pnj492.SERVIES'} ; {len(t)} numéros, "
            f"{len(pleines)} sans place libre")
        (pathlib.Path(work) / "places492.json").write_text(json.dumps({str(n): m for n, m in t.items()}) + "\n", encoding="utf-8")
    return ecrire


def configure(work, zone154, value, argv=None):
    argv = sys.argv if argv is None else argv
    servies = value(argv, "--quetes-servies")
    niveau = take(argv, value)
    if niveau and work:
        zone154.INCLUDES.append(manifest(niveau, work))
        zone154.BEFORE_CODE.append(places(niveau, work, servies))
    elif servies:
        raise SystemExit("--quetes-servies sans le guichet")
    print("phase 406 : guichet, " + (f"recrutement de PNJ, niveau du {niveau}" if niveau else "menu d'origine"))
    if work:
        (pathlib.Path(work) / "guichet.json").write_text(json.dumps({"niveau": niveau}) + "\n", encoding="utf-8")
    return niveau


if __name__ == "__main__":
    raise SystemExit(__doc__)
