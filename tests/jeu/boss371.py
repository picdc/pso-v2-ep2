"""Phase 371 (docs/dc/569) : un boss de l'épisode 2 à trois ou quatre consoles, arrivées en plein combat, chef éteint avant la fin.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/boss371.py IMAGE.gdi NOM --boss gol|barba|gryphon|olga [--nb 4] [--atp 1300] [--faible 300]
      [--chef eteint|reste] [--coeurs 4,5,6,7]

Bancs à deux repris : gol365, barba366, gryphon367, olga368 (combat, suite des actions du boss, jugement). A crée la partie et entre. B, C et D
rejoignent la partie puis l'arène, l'un après l'autre, pendant que les autres frappent (attaque « faible »). Tous frappent ensuite ; à mi-combat
A s'éteint. Jugé : la suite des actions de chaque console contre celle de B, les points du boss, le drapeau de fin, la mémoire, le serveur."""
import argparse
import contextlib
import importlib
import json
import pathlib
import sys
import threading
import traceback
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import enligne  # noqa: E402
import gol365 as G  # noqa: E402
import multi  # noqa: E402
import piege  # noqa: E402
import quatre370 as Q  # noqa: E402
import sonde370 as S  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from version import journal  # noqa: E402

BANCS = dict(gol=None, barba="barba366", gryphon="gryphon367", olga="olga368")


def jouer(o):
    if BANCS[o.boss]:
        importlib.import_module(BANCS[o.boss])                # change l'arène, le combat et le jugement de gol365
    c, classes, r = o.coeurs.split(","), o.classes.split(","), dict(boss=o.boss, nb=o.nb, memoire=[], ecarts=[])
    with contextlib.ExitStack() as pile, ThreadPoolExecutor(4) as t:
        b = pile.enter_context(Partie(o.gdi, o.nom + "-b", None, c[1], serveur=True, console=1))
        a = pile.enter_context(Partie(o.gdi, o.nom + "-a", None, c[0], chez=b, console=2))
        autres = [b] + [pile.enter_context(Partie(o.gdi, f"{o.nom}-{n}", None, c[i], chez=b, console=i + 1)) for i, n in ((2, "c"), (3, "d"))[:o.nb - 2]]
        noms = dict(zip([a, *autres], "ABCD"))
        s, ps, coupe = {p: [] for p in noms}, [a], None

        def memoire(quoi, qui):
            for p in qui:
                r["memoire"].append(dict(quoi=quoi, qui=noms[p], **S.creux(p)))
                print("     mémoire", r["memoire"][-1], flush=True)

        def tour(n, k):
            for p, y in zip(ps, t.map(lambda p: G.tranche(p, 300), ps)):
                s[p].extend(y)
            d = [G.dragons(p) for p in ps]
            r["ecarts"].append(max(G.ecart_pv(d[0], x) if G.ecart_pv(d[0], x) >= 0 else 9999 for x in d))
            print(f"  {k} {n:3}", d, "écart", r["ecarts"][-1], flush=True)
            return d
        try:
            Q.preparer(a, classes[0], o.atp)
            creer_ep2(a)
            enligne.aller(a, G.ARENE, 0)
            for i in range(3):
                tour(i, "A seul")
            for i, p in enumerate(autres, 1):
                fin = threading.Event()

                def boucle(q):
                    while not fin.is_set():
                        s[q].extend(G.tranche(q, 120))
                for q in ps:
                    Q.force(q, o.faible)
                fils = [t.submit(boucle, q) for q in ps]
                try:
                    Q.preparer(p, classes[i], o.atp)
                    multi.rejoindre(p)
                    memoire(f"{noms[p]} rejoint la partie", [p])
                    enligne.aller(p, G.ARENE, 0)
                finally:
                    fin.set()
                    for f in fils:
                        f.result()
                memoire(f"{noms[p]} arrive", ps)
                ps.append(p)
                if not any(tour(i, f"{noms[p]} arrivé")):
                    raise Panne("boss vaincu avant que tous soient là : baisser --faible")
            memoire("tous là", ps)
            for p in ps:
                p.photo("ensemble")
                Q.force(p, o.atp)
            vide = 0
            for n in range(o.tours):
                d = tour(n, "ensemble")
                if o.chef == "eteint" and coupe is None and (G.mi_combat(s[b]) or n >= o.avant):
                    coupe = {p: len(s[p]) for p in ps}
                    a.p.kill()
                    a.p.wait()
                    ps.remove(a)
                    print("   A s'éteint", flush=True)
                    continue
                vide = vide + 1 if not any(d) else 0
                if n > 1 and vide >= 2:
                    break
            r["fini"], r["tours"] = vide >= 2, n
            r["drapeau"] = [G.DRAPEAU in G.drapeaux(p) for p in ps]
            for p in ps:
                p.photo("fin")
            memoire("fin", ps)
            list(t.map(lambda p: enligne.aller(p, 0), ps))
        except Exception as x:  # noqa: BLE001 — l'état des consoles est utile
            r["panne"] = repr(x)
            print("PANNE", repr(x), traceback.format_exc()[-900:], flush=True)
            for p, n in noms.items():
                if p.p.poll() is None and p.x.poll() is None:
                    with contextlib.suppress(Exception):
                        p.photo("panne")
                        if (piege.lu(p) or {}).get("spc", "ffffffff") != "ffffffff":
                            print("EXCEPTION", n, piege.lu(p), flush=True)
                            piege.memoire(p, p.d / "memoire.bin")
        r["serveur"] = journal(b, r"Error (processing|in client)|Ignored error")[:40]
        r["suites"], r["coupe"] = {noms[p]: x for p, x in s.items()}, coupe and {noms[p]: n for p, n in coupe.items()}
        (b.d / "resultat.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    r["comparaison"] = {}
    if "panne" not in r:                                      # chaque arrivant contre B ; A contre B jusqu'à l'extinction
        r["comparaison"]["AB"] = G.juger("rejoint", r, s[a], s[b][:coupe[b]] if coupe else s[b])
        for p in autres[1:]:
            r["comparaison"]["B" + noms[p]] = G.juger("rejoint", r, s[b], s[p])
    print("comparaison", *r["comparaison"].items(), sep="\n   ")
    m, e = [x for x in r["memoire"] if x["tas"] is not None], r["ecarts"]
    pire = dict(refus=sum(x["refus"] for x in r["memoire"]), tas=min((x["tas"] for x in m), default=None), bloc=min((x["bloc"] for x in m), default=None),
                tampon=max((x["tampon"] for x in r["memoire"]), default=None))
    r["pv_faux"] = [k for k in range(2, len(e)) if all(x > 600 for x in e[k - 2:k + 1])]
    print("mémoire au pire", pire, "; écarts de points qui durent, aux tours", r["pv_faux"])
    print(*r["serveur"][:10], sep="\n")
    ok = ("panne" not in r and r["fini"] and all(r["drapeau"]) and not r["serveur"] and not r["pv_faux"] and all(x[1] is None and x[0] for x in r["comparaison"].values())
          and not pire["refus"] and pire["tas"] >= Q.CREUX and pire["bloc"] >= Q.BLOC and pire["tampon"] < S.TAILLE_TAMPON)
    print("RÉUSSI" if ok else "RATÉ", o.boss, f"{o.nb} consoles, chef : {o.chef}, tours", r.get("tours"), "drapeau", r.get("drapeau"))
    return not ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--boss", choices=tuple(BANCS), required=True)
    ap.add_argument("--nb", type=int, default=4, choices=(2, 3, 4))
    ap.add_argument("--atp", type=int, default=1300)
    ap.add_argument("--faible", type=int, default=300, help="attaque pendant les arrivées")
    ap.add_argument("--avant", type=int, default=12, help="A s'éteint au plus tard à ce tour")
    ap.add_argument("--tours", type=int, default=90)
    ap.add_argument("--chef", choices=("eteint", "reste"), default="eteint")
    ap.add_argument("--classes", default="RAcaseal,FOnewm,RAcaseal,FOmar")
    ap.add_argument("--coeurs", default="4,5,6,7")
    return jouer(ap.parse_args())


if __name__ == "__main__":
    sys.exit(main())
