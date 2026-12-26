"""Phase 441 (docs/dc/573) : un objet tombé se pose-t-il sur le plancher, même à plus de 100 de haut ?

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/plancher441.py IMAGE.gdi NOM [--ep1] [--seul] [--etages 4] [--variante 16,0] [--coeurs 0-1,2-3]

À chaque étage, les monstres et les caisses sont tués et cassés, placement par placement. Pour chaque objet tombé, le jeu dit
(item_object_drop_to_floor) où est le sol sous ce point, cherché de 100 et de 300. L'objet doit être posé sur le sol trouvé de 300. Là où les deux recherches
donnent un sol, il doit être le même : rien ne change de place sur un sol bas. À deux, l'objet a la même hauteur sur les deux consoles.
--variante : hors ligne seulement. Sur une image sans la correction, l'essai du Vaisseau doit échouer."""
import argparse
import json
import pathlib
import struct
import sys
import traceback
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import appel_local as L  # noqa: E402
import banc_gc_dc as G  # noqa: E402
import butin438 as B  # noqa: E402
import deux346 as D  # noqa: E402
import enligne  # noqa: E402
import etage440  # noqa: E402
import multi  # noqa: E402
import temple359 as T  # noqa: E402
import visite  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Partie  # noqa: E402
from version import journal  # noqa: E402

TOMBER, MARGE = 0x8C074148, 0x8C0741A0                       # item_object_drop_to_floor, et la hauteur qu'elle ajoute (100 à l'origine)
TOLERANCE = 12                                               # l'objet flotte de 4 à 6 au-dessus du sol


def sol(p, x, z, depart):
    """Hauteur du sol sous (x, z), cherché à partir de « depart » ; None s'il n'y en a pas. Le jeu pose un objet factice : la réponse de
    csnVecterUnder est dans une mémoire partagée, réécrite avant qu'on la lise."""
    y = depart - struct.unpack("<f", p.lire(MARGE, 4))[0]
    L.ecrire(p, L.TAMPON, bytes(0x3C) + struct.pack("<3f", x, y, z))
    L.appeler(p, TOMBER, L.TAMPON)
    r = struct.unpack("<f", p.lire(L.TAMPON + 0x40, 4))[0]
    return None if r == y else round(r - 6, 2)


def place(p, o):
    return struct.unpack("<3f", p.lire(o + D.POS, 12))


def etage(o, a, b, t, e):
    ps, vus, r, faites = tuple(p for p in (a, b) if p), set(), [], set()
    for p in ps:
        T.sans_mort_subite(p)
        p.images(120)
    points = sorted(T.arrets(a), key=lambda q: -q[1])[:o.points]          # les planchers hauts d'abord
    for x, y, z in points:
        for p in ps:
            D.aller_sur(p, x, y, z, 30)
        T.vider_ici(ps, t, 6)
        B.casser(a, 2, faites)
        for p in ps:
            p.images(60)
        for adr, num, code in B.au_sol(a):
            if num in vus:
                continue
            vus.add(num)
            x1, y1, z1 = place(a, adr)
            s100, s300 = sol(a, x1, z1, 100), sol(a, x1, z1, 300)
            y2 = None
            if b:
                q = next((place(b, w) for w, n, _c in B.au_sol(b) if n == num), None)
                y2 = q and q[1]
            if s300 is None:                               # aucun sol sous ce point, même de 300 : l'objet reste à sa hauteur de naissance, 0
                bien = s100 is None and y1 == 0
            else:
                bien = 0 <= y1 - s300 <= TOLERANCE and (s100 is None or abs(s100 - s300) < 0.05)       # l'arrondi du plan dépend du départ
            ok = bien and (not b or y2 is not None and abs(y1 - y2) < 0.1)
            r.append(dict(ok=ok, etage=e, code=code, place=[round(v, 1) for v in (x1, y1, z1)], sol100=s100, sol300=s300, chez_b=y2))
            if not ok:
                print("FAUTE", r[-1], flush=True)
    a.photo(f"etage{e}")
    print("étage", e, "points", len(points), "objets", len(r), "sur un plancher haut", sum(x["place"][1] > 100 for x in r),
          "à la hauteur 0 sans sol trouvé de 100", sum(x["sol100"] is None and x["place"][1] == 0 for x in r), "fautes", sum(not x["ok"] for x in r), flush=True)
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--ep1", action="store_true")
    ap.add_argument("--seul", action="store_true")
    ap.add_argument("--etages", default="4")
    ap.add_argument("--variante")
    ap.add_argument("--points", type=int, default=30)
    ap.add_argument("--coeurs", default="0-1,2-3")
    o = ap.parse_args()
    c, r, panne, serveur = o.coeurs.split(","), [], None, []
    with Partie(o.gdi, o.nom + "-a", None, c[0], serveur=not o.seul) as a, \
            (nullcontext() if o.seul else Partie(o.gdi, o.nom + "-b", None, c[-1], chez=a, console=2)) as b, ThreadPoolExecutor(2) as t:
        try:
            if o.seul:
                etage440.hors_ligne(a, o.ep1)
                f = B.C.fiche(a)
                B.C.niveau(f, 200, atp=6000, ata=1900, hp=1500, dfp=500)
                B.C.poser_fiche(a, f)
            else:
                sac = B.sac_de_depart()
                list(t.map(lambda x: B.preparer(x[0], x[1], 6000), ((a, sac), (b, sac[:-1]))))
                (enligne.creer_partie if o.ep1 else creer_ep2)(a)
                multi.rejoindre(b)
                L.installer(b)
            for e in map(int, o.etages.split(",")):
                if o.seul and o.variante:
                    G.dc_aller(a, visite, e, tuple(map(int, o.variante.split(","))))
                else:
                    for p in (a, b):
                        if p:
                            B.arriver(p, e)
                L.installer(a)
                r += etage(o, a, b, t, e)
        except Exception as x:  # noqa: BLE001 — l'état des consoles est utile
            panne = repr(x)
            print("PANNE", panne, traceback.format_exc()[-900:], flush=True)
            for p in (a, b):
                if p and p.p.poll() is None and p.x.poll() is None:
                    p.photo("panne")
        if not o.seul:
            serveur = journal(a, r"Error (processing|in client)|Ignored error")
        (a.d / "resultat.json").write_text(json.dumps(dict(objets=r, panne=panne, serveur=serveur), indent=1, ensure_ascii=False))
    print(*serveur[:10], sep="\n")
    ok = not panne and r and all(x["ok"] for x in r) and not serveur
    print("RÉUSSI" if ok else "RATÉ", sum(x["ok"] for x in r), "sur", len(r))
    return not ok


if __name__ == "__main__":
    sys.exit(main())
