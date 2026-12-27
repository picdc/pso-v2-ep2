"""Phase 373 (docs/dc/578) : la quête q494 « MAXIMUM ATTACK 2 Ver2 » en ligne, à deux ou quatre consoles ; mémoire à la Jungle Est.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/quete373.py IMAGE.gdi NOM [--nb 2] [--graine 1031] [--etage 7] [--atp 3000] [--classes …] [--coeurs 4,5,6,7]

Le newserv d'essai a la quête 9494, seule de la catégorie de la Tour (dernière du menu) : fichiers faits par quest416.served, hors du
dépôt. Une autre quête seule dans la catégorie marche aussi : q224 à l'étage 17 (phase 377). Toute l'équipe est au Labo : on ne rejoint pas une partie dont la quête est commencée. A la prend au guichet. Puis A passe à
l'étage et se bat ; les autres y arrivent un par un pendant le combat ; l'étage est vidé, consoles comparées. Mémoire : sonde370."""
import argparse
import contextlib
import json
import pathlib
import re
import struct
import sys
import threading
import traceback
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import deux346 as D  # noqa: E402
import enligne  # noqa: E402
import multi  # noqa: E402
import piege  # noqa: E402
import quatre370 as Q  # noqa: E402
import sonde370 as S  # noqa: E402
import temple359 as T  # noqa: E402
import tour416  # noqa: E402
import tours348  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from quete390 import EN_QUETE  # noqa: E402
from version import journal  # noqa: E402

MERICAROL, EPSILON, EPSILON_X = 0xD6, 0xE0, 15000
VARIANTE, ESPECES = 0x430, ("MERICAROL", "MERIKLE", "MERICUS")
TOUCHES = "A,A,UP,A,A,A,A"                                 # guichet du Labo : dernière catégorie, première quête, départ


def prendre(k, a, autres, t):
    for p in autres:                                       # le guichet attend que toute l'équipe soit devant
        tours348.au_guichet(a, p)
    tour416.guichet(a, ["A", "A"])
    a.images(200)
    for i, x in enumerate(TOUCHES.split(",")):
        a.photo(f"q{i}")
        a.bouton(x, apres=90 if x in "AB" else 20)
    ps = [a, *autres]
    list(t.map(lambda p: enligne.attendre(p, lambda: p.r32(EN_QUETE) and enligne.moi(p), "départ de la quête"), ps))
    list(t.map(lambda p: p.images(400), ps))
    list(t.map(lambda p: tour416.avancer(p, 14, "intro", une_sur=6), ps))
    if not all(p.r32(EN_QUETE) for p in ps):
        raise Panne("pas en quête")
    k.ps = ps
    k.releves("quête commencée")


def tirages(p, etage):
    """Mericarol de l'étage à l'espèce tirée au sort (param6 hors de 0 à 2, doc 581), d'après les fiches de placement."""
    n, t = sum(struct.unpack(f"<{D.ETATS}I", p.lire(D.FICHES, 4 * D.ETATS))), p.r32(D.ENNEMIS)
    fiches = [struct.unpack_from("<H6x2H52xh", p.lire(t, 72 * n), 72 * i) for i in range(n)]
    return {i for genre, e, i, p6 in fiches if genre == MERICAROL and e == etage and not 0 <= p6 <= 2}


def arrets(p, etage):
    """Ceux de temple359, sans la salle d'Epsilon à la Tour (x 20000) : combat de fin de q223 et q224, déjà vu au doc 518."""
    return [x for x in T.arrets(p) if etage != 17 or x[0] < EPSILON_X]


def restants(p, etage):
    return [x for x in T.restants(D.releve(p), etage) if etage != 17 or x[1] != hex(EPSILON)]


def suivre_variantes(k, vu, tires):
    """Note la variante des Mericarol au tirage, sur chaque console, dès qu'ils sortent."""
    releve = D.releve

    def lire(p):
        r = releve(p)
        if threading.current_thread() is threading.main_thread() and any(i in r["vivants"] and i not in vu for i in tires):
            for q in k.ps:                                 # les autres fils attendent : une seule lecture par console
                for i, v in (r if q is p else releve(q))["vivants"].items():
                    if i in tires:
                        vu.setdefault(i, {})[k.noms[q]] = q.r32(v["o"] + VARIANTE)
            print("     variantes", {hex(i): v for i, v in vu.items()}, flush=True)
        return r
    D.releve = lire


def jouer(o):
    c, k, r = o.coeurs.split(","), Q.Banc(o.etage, o.atp), dict(etage=o.etage, nb=o.nb, atp=o.atp, classes=o.classes, variantes={})
    classes, k.nb = o.classes.split(","), o.nb
    with contextlib.ExitStack() as pile, ThreadPoolExecutor(4) as t:
        b = pile.enter_context(Partie(o.gdi, o.nom + "-b", None, c[1], serveur=True, console=1))
        a = pile.enter_context(Partie(o.gdi, o.nom + "-a", None, c[0], chez=b, console=2))
        autres = [b] + [pile.enter_context(Partie(o.gdi, f"{o.nom}-{n}", None, c[i], chez=b, console=i + 1)) for i, n in ((2, "c"), (3, "d"))[:o.nb - 2]]
        k.noms = dict(zip([a, *autres], "ABCD"))
        try:
            Q.preparer(a, classes[0], o.atp)
            if o.graine:                                   # refusé en partie, et sans client : quand A est au comptoir du salon
                comptoir = enligne.au_comptoir
                enligne.au_comptoir = lambda p: (comptoir(p), b.ordre(f"cc $rand {o.graine}"))
            creer_ep2(a)
            if o.graine:
                enligne.au_comptoir = comptoir
                if not journal(b, f"random seed {int(o.graine, 16):08X} from client override"):      # une commande refusée ne se voit qu'au journal
                    raise Panne("graine refusée par le serveur")
            for i, p in enumerate(autres, 1):
                Q.preparer(p, classes[i], o.atp)
                multi.rejoindre(p)
            prendre(k, a, autres, t)
            r["carte"] = a.r32(D.VARIANTES + 8 * o.etage)
            enligne.aller(a, o.etage)
            k.ps = [a]
            k.releves("A sur l'étage")
            T.SANS_VAGUE.update(T.sans_vague(a, o.etage))
            points = arrets(a, o.etage)
            print("     carte", r["carte"], "arrêts", len(points), "sans vague", len(T.SANS_VAGUE), flush=True)
            for x in list(points):                         # jusqu'à une vague, laissée vivante : les autres arrivent en plein combat
                D.aller_sur(a, *x, 40)
                a.images(120)
                v = [y for y in D.releve(a)["vivants"].values() if not y["mort"]]
                if v:
                    break
                points.remove(x)
            print("     vague de", len(v), flush=True)
            r["tirages"] = sorted(tirages(a, o.etage))
            print("     Mericarol au tirage", [hex(i) for i in r["tirages"]], flush=True)
            T.sans_mort_subite(a)                          # le gaz d'un Mericarol tuerait A pendant l'arrivée des autres
            suivre_variantes(k, r["variantes"], r["tirages"])
            for i, p in enumerate(autres, 1):
                n = k.noms[p]
                with k.combat(f"{n} vient sur l'étage"):
                    enligne.aller(p, o.etage)
                T.sans_mort_subite(p)
                k.ps.append(p)
                k.releves(f"{n} arrive")
                D.aller_sur(p, *T.struct.unpack("<3f", a.lire(enligne.moi(a) + D.POS, 12)), 200)
                k.accord(f"{n} sur l'étage")
            for p in k.ps:
                p.photo("ensemble")
            total = T.bilan(D.releve(k.ps[0]), o.etage)[1]     # sans Epsilon : au-delà, la tournée passe par le téléporteur de sortie
            eps = len(T.restants(D.releve(k.ps[0]), o.etage)) - len(restants(k.ps[0], o.etage))
            for _ in range(4):
                k.vider(t, points, (total - eps) / total)
                if not restants(k.ps[0], o.etage):
                    break
                points = arrets(k.ps[0], o.etage)
            k.accord("étage vidé")
            r["fin"], r["restants"] = k.pas[-1]["bilans"], restants(k.ps[0], o.etage)
            r["en_quete"] = [p.r32(EN_QUETE) for p in k.ps]
            print("     fin", r["fin"], r["restants"], r["en_quete"], flush=True)
            for p in k.ps:
                p.photo("fin")
        except Exception as x:  # noqa: BLE001 — l'état des consoles est utile
            r["panne"] = repr(x)
            print("PANNE", repr(x), traceback.format_exc()[-900:], flush=True)
            for p, n in k.noms.items():
                if p.p.poll() is None and p.x.poll() is None:
                    with contextlib.suppress(Exception):
                        p.photo("panne")
                        if (piege.lu(p) or {}).get("spc", "ffffffff") != "ffffffff":
                            print("EXCEPTION", n, piege.lu(p), flush=True)
                            piege.memoire(p, p.d / "memoire.bin")
        r["pas"], r["memoire"] = k.pas, k.memoire
        r["serveur"] = journal(b, r"Error (processing|in client)|Ignored error|not updated|Cannot load Episode 2|do not match|does not match")[:60]
        r["especes"] = {int(i, 16) + 0x1000: e for i, e in re.findall(r"target E-(\w+), type (\w+)", (b.d / "serveur/newserv.log").read_text(errors="replace"))}
        (b.d / "resultat.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    print(*r["serveur"][:12], sep="\n")
    m = [x for x in k.memoire if x["tas"] is not None]
    pire = dict(refus=sum(x["refus"] for x in k.memoire), tas=min((x["tas"] for x in m), default=0), bloc=min((x["bloc"] for x in m), default=0),
                tampon=max((x["tampon"] for x in k.memoire), default=0))
    print("mémoire au pire", pire)
    for i, v in r["variantes"].items():
        print("tirage", hex(i), v, "serveur", r["especes"].get(i))
    accord = "tirages" in r and (set(r["variantes"]) == set(r["tirages"]) and all(
        len(v) == o.nb and len(set(v.values())) == 1 and ESPECES[v["A"]] == r["especes"].get(i) for i, v in r["variantes"].items()))
    ok = (accord and not any("rt_index" in x for x in r["serveur"]) and "panne" not in r and not any(x["ecarts"] for x in k.pas) and len(set(map(tuple, r["fin"]))) == 1
          and not any(x[1] != hex(T.NID) for x in r["restants"]) and all(r["en_quete"])
          and not any("Ignored" in x or "Error" in x for x in r["serveur"])
          and not pire["refus"] and pire["tas"] >= Q.CREUX and pire["bloc"] >= Q.BLOC and pire["tampon"] < S.TAILLE_TAMPON)
    print("RÉUSSI" if ok else "RATÉ", f"étage {o.etage}, {o.nb} consoles,", len(k.pas), "comparaisons,", r.get("fin"))
    return not ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--nb", type=int, default=2, choices=(2, 3, 4))
    ap.add_argument("--etage", type=int, default=7)
    ap.add_argument("--atp", type=int, default=3000)
    ap.add_argument("--classes", default="RAcaseal,FOnewm,RAcaseal,FOmar")
    ap.add_argument("--graine", help="graine de la partie, en hexadécimal : 1031 donne les trois espèces")
    ap.add_argument("--coeurs", default="4,5,6,7")
    return jouer(ap.parse_args())


if __name__ == "__main__":
    raise SystemExit(main())
