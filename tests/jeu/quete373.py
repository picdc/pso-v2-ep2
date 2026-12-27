"""Phase 373 (docs/dc/578) : la quête q494 « MAXIMUM ATTACK 2 Ver2 » en ligne, à deux ou quatre consoles ; mémoire à la Jungle Est.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/quete373.py IMAGE.gdi NOM [--nb 2] [--etage 7] [--atp 3000] [--classes …] [--coeurs 4,5,6,7]

Le newserv d'essai a la quête 9494, seule de la catégorie de la Tour (dernière du menu) : fichiers faits par quest416.served, hors du
dépôt. Toute l'équipe est au Labo : on ne rejoint pas une partie dont la quête est commencée. A la prend au guichet. Puis A passe à
l'étage et se bat ; les autres y arrivent un par un pendant le combat ; l'étage est vidé, consoles comparées. Mémoire : sonde370."""
import argparse
import contextlib
import json
import pathlib
import sys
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


def jouer(o):
    c, k, r = o.coeurs.split(","), Q.Banc(o.etage, o.atp), dict(etage=o.etage, nb=o.nb, atp=o.atp, classes=o.classes)
    classes, k.nb = o.classes.split(","), o.nb
    with contextlib.ExitStack() as pile, ThreadPoolExecutor(4) as t:
        b = pile.enter_context(Partie(o.gdi, o.nom + "-b", None, c[1], serveur=True, console=1))
        a = pile.enter_context(Partie(o.gdi, o.nom + "-a", None, c[0], chez=b, console=2))
        autres = [b] + [pile.enter_context(Partie(o.gdi, f"{o.nom}-{n}", None, c[i], chez=b, console=i + 1)) for i, n in ((2, "c"), (3, "d"))[:o.nb - 2]]
        k.noms = dict(zip([a, *autres], "ABCD"))
        try:
            Q.preparer(a, classes[0], o.atp)
            creer_ep2(a)
            for i, p in enumerate(autres, 1):
                Q.preparer(p, classes[i], o.atp)
                multi.rejoindre(p)
            prendre(k, a, autres, t)
            r["carte"] = a.r32(D.VARIANTES + 8 * o.etage)
            enligne.aller(a, o.etage)
            k.ps = [a]
            k.releves("A sur l'étage")
            T.SANS_VAGUE.update(T.sans_vague(a, o.etage))
            points = T.arrets(a)
            print("     carte", r["carte"], "arrêts", len(points), "sans vague", len(T.SANS_VAGUE), flush=True)
            for x in list(points):                         # jusqu'à une vague, laissée vivante : les autres arrivent en plein combat
                D.aller_sur(a, *x, 40)
                a.images(120)
                v = [y for y in D.releve(a)["vivants"].values() if not y["mort"]]
                if v:
                    break
                points.remove(x)
            print("     vague de", len(v), flush=True)
            for i, p in enumerate(autres, 1):
                n = k.noms[p]
                with k.combat(f"{n} vient sur l'étage"):
                    enligne.aller(p, o.etage)
                k.ps.append(p)
                k.releves(f"{n} arrive")
                D.aller_sur(p, *T.struct.unpack("<3f", a.lire(enligne.moi(a) + D.POS, 12)), 200)
                k.accord(f"{n} sur l'étage")
            for p in k.ps:
                p.photo("ensemble")
            for _ in range(4):
                k.vider(t, points, 1.0)
                if not T.restants(D.releve(k.ps[0]), o.etage):
                    break
                points = T.arrets(k.ps[0])
            k.accord("étage vidé")
            r["fin"], r["restants"] = k.pas[-1]["bilans"], T.restants(D.releve(k.ps[0]), o.etage)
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
        (b.d / "resultat.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    print(*r["serveur"][:12], sep="\n")
    m = [x for x in k.memoire if x["tas"] is not None]
    pire = dict(refus=sum(x["refus"] for x in k.memoire), tas=min((x["tas"] for x in m), default=0), bloc=min((x["bloc"] for x in m), default=0),
                tampon=max((x["tampon"] for x in k.memoire), default=0))
    print("mémoire au pire", pire)
    ok = ("panne" not in r and not any(x["ecarts"] for x in k.pas) and len(set(map(tuple, r["fin"]))) == 1
          and not any(x[1] != hex(T.NID) for x in r["restants"]) and all(r["en_quete"])
          and not any("Ignored" in x or "Error" in x for x in r["serveur"])
          and not pire["refus"] and pire["tas"] >= Q.CREUX and pire["bloc"] >= Q.BLOC and pire["tampon"] < S.TAILLE_TAMPON)
    print("RÉUSSI" if ok else "RATÉ", f"q494, étage {o.etage}, {o.nb} consoles,", len(k.pas), "comparaisons,", r.get("fin"))
    return not ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--nb", type=int, default=2, choices=(2, 3, 4))
    ap.add_argument("--etage", type=int, default=7)
    ap.add_argument("--atp", type=int, default=3000)
    ap.add_argument("--classes", default="RAcaseal,FOnewm,RAcaseal,FOmar")
    ap.add_argument("--coeurs", default="4,5,6,7")
    return jouer(ap.parse_args())


if __name__ == "__main__":
    raise SystemExit(main())
