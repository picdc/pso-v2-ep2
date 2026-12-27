"""Phase 454 (docs/dc/594) : menu des quêtes servies à la V2.5 dans une partie épisode 1 et dans une partie épisode 2.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/menu454.py IMAGE.gdi NOM [--episodes 1,2] [--coeur 12] [--sortie DIR]

Pour chaque épisode, une partie neuve (serveur neuf ; épisode 1 : compte sans conditions de quête, pour q9124) : A crée la partie (épisode 1 : « Ver.2 » ; épisode 2 : « Ver.2 Episode 2 »),
va au guichet, lit la liste des catégories (A2 envoyé par le serveur, lu dans son journal), puis ouvre chaque catégorie l'une après
l'autre (sortie du menu par B, nouveau passage au guichet) et lit la liste des quêtes. Attendu (V25Episode du JSON servi par
quest452) : dans les catégories à filtre d'épisode, les quêtes de l'épisode 2 dans la partie épisode 2 seulement, celles de
l'épisode 1 dans la partie épisode 1 seulement. Flycast sans fenêtre, dans un espace réseau vide (pilote) ; identités inventées."""
import argparse
import contextlib
import json
import pathlib
import re
import sys
import traceback

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI)]
import enligne  # noqa: E402
import quatre370 as Q  # noqa: E402
import tour416  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import NEWSERV, Panne, Partie  # noqa: E402
from quetes_v25 import envois, liste  # noqa: E402

SERVI = 9000
FILTRE = 0x080                                             # drapeau de catégorie : quêtes d'un autre épisode cachées (newserv)


def attendus():
    """({numéro servi: épisode}, {nom de catégorie: filtrée}) : JSON servis (V25Episode), catégories de config.example.json."""
    base = NEWSERV / "newserv/system/quests"
    ep = {int(p.stem[1:]): json.loads(p.read_text()).get("V25Episode") for p in base.glob(f"*/q{SERVI // 1000}???.json")}
    cfg = (NEWSERV / "newserv/system/config.example.json").read_text()
    cats = {nm: bool(int(f, 16) & FILTRE) for f, _d, nm in re.findall(r'\[(0x[0-9a-fA-F]+), "([^"]+)", "([^"]+)"', cfg)}
    return ep, cats


def au_guichet(a, srv):
    """Devant le guichet, A jusqu'à la liste des catégories ; rend {id: nom}."""
    tour416.devant(a, tour416.cherche(a, "Cloakroom"))
    deja = len(envois(srv))
    for _ in range(10):
        a.bouton("A", apres=90)
        cats = liste(envois(srv, deja), 0xA2)
        if cats:
            a.images(60)
            a.bouton("A", apres=120)                       # la liste arrive avec le texte « We can assist… » (quete453)
            return {i: x[1] for i, x in cats.items()}
    raise Panne("guichet : aucune liste de catégories")


def ouvrir(a, srv, rang):
    """Catégorie au rang donné : {id: nom} des quêtes envoyées."""
    for _ in range(rang):
        a.bouton("DOWN", apres=20)
    deja = len(envois(srv))
    a.bouton("A", apres=120)
    for _ in range(10):
        qs = liste(envois(srv, deja), 0xA2)
        if qs:
            return {i: x[1] for i, x in qs.items()}
        a.images(60)
    raise Panne(f"catégorie {rang} : aucune liste de quêtes")


def sortir(a):
    for _ in range(6):
        a.bouton("B", apres=40)
    a.images(120)


def partie(o, ep, coeur):
    r = dict(episode=ep, categories={}, listes={})
    with Partie(o.gdi, f"{o.nom}-ep{ep}-a", None, coeur, serveur=True, console=1) as a:
        try:
            Q.preparer(a, "RAcaseal", 3000)
            if ep == 1:                                    # q9124 : AvailableIf du GC (événement 3) ; compte sans conditions (quete453)
                lu = lambda: re.search(r"Login: Account:([0-9A-F]{8})", (a.d / "serveur/newserv.log").read_text(errors="replace"))  # noqa: E731
                enligne.attendre(a, lu, "compte au journal du serveur")
                a.ordre(f"update-account {lu()[1]} flags=DISABLE_QUEST_REQUIREMENTS")
            (enligne.creer_partie if ep == 1 else creer_ep2)(a)
            cats = au_guichet(a, a)
            r["categories"] = cats
            a.photo("categories")
            for k, (i, nm) in enumerate(cats.items()):
                if k:
                    sortir(a)
                    au_guichet(a, a)
                r["listes"][nm] = ouvrir(a, a, k)
                a.photo(f"liste{k}")
                print(f"     ép. {ep}, « {nm} » :", sorted(r["listes"][nm]), flush=True)
        except Exception as x:  # noqa: BLE001
            r["panne"] = repr(x)
            print("PANNE", repr(x), traceback.format_exc()[-900:], flush=True)
            with contextlib.suppress(Exception):
                a.photo("panne")
    return r


def juger(r, ep_quetes, filtrees):
    """Écarts : quête servie d'un autre épisode dans une catégorie filtrée, ou quête servie de l'épisode absente."""
    ep = r["episode"]
    vus = {q for qs in r["listes"].values() for q in qs if q >= SERVI}
    hors = sorted(q for nm, qs in r["listes"].items() if filtrees.get(nm) for q in qs if q in ep_quetes and ep_quetes[q] != ep)
    absentes = sorted(q for q, e in ep_quetes.items() if e == ep and q not in vus)
    return dict(hors_episode=hors, absentes=absentes, servies_vues=sorted(vus))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--episodes", default="1,2")
    ap.add_argument("--coeur", default="12")
    ap.add_argument("--sortie", type=pathlib.Path)
    o = ap.parse_args()
    ep_quetes, filtrees = attendus()
    ok, out = True, {}
    for ep in map(int, o.episodes.split(",")):
        r = partie(o, ep, o.coeur)
        r["juge"] = juger(r, ep_quetes, filtrees)
        r["ok"] = "panne" not in r and not r["juge"]["hors_episode"] and not r["juge"]["absentes"]
        ok &= r["ok"]
        out[ep] = r
        print("RÉUSSI" if r["ok"] else "RATÉ", f"épisode {ep} :", r["juge"], r.get("panne", ""), flush=True)
    if o.sortie:
        o.sortie.mkdir(parents=True, exist_ok=True)
        (o.sortie / "menu454.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
