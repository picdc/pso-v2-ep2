"""Phase 429 (docs/dc/539) : SEALED J-SWORD posée au sol avec son vrai compteur.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/pose429.py IMAGE.gdi NOM [--ecrans 156,157,158] [--coeurs 0-1,2-3,0-1]

Trois Flycast et un newserv local isolé, partie d'épisode 1, Forêt. A pose l'épée équipée par le menu (START, Items, l'épée, Drop) ;
B la ramasse, l'équipe et la repose par le menu ; C la ramasse, l'équipe et meurt sous les coups d'un monstre ; A la reprend.
Le compteur de victimes du joueur, que lit l'épée, avance par l'outil : les victimes au combat sont vues par descelle419.py.
À chaque pas : l'épée au sol sur les trois consoles, puis le sac de celui qui la ramasse. Attendu : le même compteur partout."""
import argparse
import json
import pathlib
import struct
import sys
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import banc_gc_dc as B  # noqa: E402
import campagne as C  # noqa: E402
import descelle419 as D  # noqa: E402
import echange427 as E  # noqa: E402
import enligne  # noqa: E402
import multi  # noqa: E402
from appel_local import appeler, installer  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from version import journal  # noqa: E402

EQUIPER, PV, PV_MAX, POSITION = 0x8C02231C, 0x330, 0x198, D.POS


def epee(n):
    return "011e0000" + struct.pack(">H", 0x8000 | n).hex()


def poser_menu(p, nom, touches):
    """Le menu du jeu ; une photo par touche."""
    for i, b in enumerate(touches):
        p.bouton(b, apres=60)
        p.photo(f"{nom}-{i}")
    p.images(200)
    for _ in range(3):
        p.bouton("B", apres=30)


def mourir(p):
    """Un point de vie, devant un monstre qui, lui, ne meurt pas."""
    j = E.joueur(p, p.place)
    for k in range(40):
        m = B.dc_monstres(p, j) or C.trouver_monstres(p)
        if not m:
            raise Panne("aucun monstre")
        x, y, z = struct.unpack("<3f", p.lire(m[k // 8 % len(m)][0] + POSITION, 12))
        if C.u16(p, j + PV) > 1:
            C.w16(p, j + PV, 1)
        E.placer(p, x, y, z + 8)
        p.images(80)
        if C.u16(p, j + PV) == 0:
            p.photo("mort")
            return k
    raise Panne("toujours vivant")


def jouer(o):
    r, fautes = {}, []

    def noter(quoi, v, prevu=None):
        r[quoi] = v
        ok = prevu is None or v == prevu
        if not ok:
            fautes.append(quoi)
        print("     " if prevu is None else "OK   " if ok else "FAUTE", quoi, v, "" if ok else f"attendu {prevu}", flush=True)
    e, c = [int(x) for x in o.ecrans.split(",")], o.coeurs.split(",")
    with Partie(o.gdi, o.nom + "-a", e[0], c[0], serveur=True) as a, Partie(o.gdi, o.nom + "-b", e[1], c[1], chez=a, console=2) as b, \
            Partie(o.gdi, o.nom + "-c", e[2], c[2], chez=a, console=3) as d, ThreadPoolExecutor(3) as t:
        tous = (a, b, d)

        def ens(f, *x):
            return [y.result() for y in [t.submit(f, p, *x) for p in tous]]

        def sol():
            ens(lambda p: p.images(120))
            return [[x[4] for x in E.au_sol(p, E.EPEE)] for p in tous]

        def prendre(p, n):
            s = E.au_sol(p, E.EPEE)
            x, y, z = struct.unpack("<3f", p.lire(s[0][0] + POSITION, 12))
            for k, q in enumerate(x for x in tous if x is not p):    # deux joueurs au même endroit se repoussent
                E.placer(q, x + (k * 2 - 1) * 40, y, z + 20)
            if not E.ramasser(p, E.EPEE):
                raise Panne("pas ramassée")
            ens(lambda q: q.images(120))
            noter(f"  sol vide partout après {p.nom_joueur}", [len(E.au_sol(q, E.EPEE)) for q in tous], [0, 0, 0])
            noter(f"  sac de {p.nom_joueur}", [x[12:24] for x in E.sac(p) if x.startswith(E.EPEE)], [epee(n)])

        def equiper(p, n):
            appeler(p, EQUIPER, E.joueur(p, p.place), E.identifiant(p, E.EPEE), o.place_arme)
            p.images(120)
            noter(f"  {p.nom_joueur} l'équipe", E.porte_par(p, p.place), epee(n))

        def victimes(p, n):
            v = E.joueur(p, p.place) + D.VICTIMES
            for _ in range(n):
                C.w16(p, v, C.u16(p, v) + 1)
                p.images(20)
        try:
            fs = [t.submit(E.preparer, a, [(E.objet(E.EPEE, 0, epee(100)), b"", True), E.objet("030000", 5)]),
                  t.submit(E.preparer, b, [E.objet("030000", 5)]), t.submit(E.preparer, d, [E.objet("030000", 5)])]
            [f.result() for f in fs]
            enligne.creer_partie(a)
            for k, p in enumerate(tous):
                p.place, p.nom_joueur = k, "ABC"[k]
                if k:
                    multi.rejoindre(p)
            ens(enligne.aller, 1)
            for p in tous:
                installer(p)
                p.images(200)
            victimes(a, 4)
            noter("A, quatre victimes", E.porte_par(a, 0), epee(104))
            poser_menu(a, "menu-a", o.menu.split(","))
            noter("posée par le menu de A", sol(), [[epee(104)]] * 3)
            ens(lambda p: p.photo("sol-1"))
            noter("A ne la porte plus", [E.porte_par(p, 0) for p in tous], [None] * 3)
            prendre(b, 104)
            equiper(b, 104)
            victimes(b, 3)
            poser_menu(b, "menu-b", o.menu_b.split(","))
            noter("reposée par le menu de B", sol(), [[epee(107)]] * 3)
            prendre(d, 107)
            equiper(d, 107)
            victimes(d, 2)
            noter("coups reçus avant la mort de C", mourir(d))
            d.images(300)
            noter("tombée à la mort de C", sol(), [[epee(109)]] * 3)
            ens(lambda p: p.photo("sol-mort"))
            prendre(a, 109)
            noter("sac de C sans épée", [x for x in E.sac(d) if x.startswith(E.EPEE)], [])
        except Exception as x:  # noqa: BLE001 — l'état des consoles est utile
            r["panne"] = repr(x)
            print("PANNE", repr(x), flush=True)
            for p in tous:
                if p.p.poll() is None:
                    p.photo("panne")
        r["serveur"] = journal(a, r"dropped|split|picked up|created|destroyed|deleted|Error (processing|in client)|Ignored error|not updated|disconnect")[-60:]
        print(*r["serveur"], sep="\n  ")
        (a.d / "resultat.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    print("fautes :", fautes or "aucune")
    return int(bool(fautes) or "panne" in r)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--ecrans", default="156,157,158")
    ap.add_argument("--coeurs", default="0-1,2-3,0-1")
    ap.add_argument("--menu", default="START,A,DOWN,A,A,DOWN,A", help="touches de A : l'épée est la première du sac")
    ap.add_argument("--menu-b", default="START,A,DOWN,A,DOWN,A,DOWN,A", help="touches de B : l'épée est la deuxième")
    ap.add_argument("--place-arme", type=int, default=0)
    return jouer(ap.parse_args())


if __name__ == "__main__":
    sys.exit(main())
