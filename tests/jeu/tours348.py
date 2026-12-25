"""Phase 348 (docs/dc/547) : une quête de la Tour (9223, 9224) à deux humains, avec la comparaison de la phase 346.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/tours348.py IMAGE.gdi NOM [--quete 223] [--ecrans …] [--coeurs 4-5,6-7]

A crée la partie « Ver.2 Episode 2 », B le rejoint au Labo, A prend la quête au guichet. Puis, étage par étage : chacun frappe à son
tour, relevés comparés ; l'Epsilon de la salle 0x1E abattu ; les deux joueurs rentrent. Hopkins et son père : hors de cet essai."""
import argparse
import json
import pathlib
import struct
import sys
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import banc_gc_dc as B  # noqa: E402
import enligne  # noqa: E402
import multi  # noqa: E402
import tour416 as Q  # noqa: E402
import visite  # noqa: E402
from deux346 import Banc, preparer  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from quete390 import EN_QUETE  # noqa: E402
from version import journal  # noqa: E402

ETAGES = {223: (5, 17), 224: (10, 17)}


def distance(p):
    """Distance au sol entre les deux joueurs, vue par la console p : le guichet du chef demande 50 au plus (8C25BE3C)."""
    (xa, _, za), (xb, _, zb) = (struct.unpack("<3f", p.lire(p.r32(multi.JOUEUR + 4 * i) + Q.POS, 12)) for i in (0, 1))
    return round(((xa - xb) ** 2 + (za - zb) ** 2) ** 0.5)


def abri(p, lieu):
    """Loin des monstres, au point d'arrivée : pendant une comparaison, personne ne tient les PV du joueur."""
    j = enligne.moi(p)
    if not int.from_bytes(p.lire(j + 0x330, 2), "little"):
        raise Panne("joueur mort")
    B.dc_ecrire(p, j + Q.POS, lieu)
    B.dc_ecrire(p, j + 0x330, p.lire(j + 0x198, 2) + p.lire(j + 0x332, 2))      # PV au maximum
    p.images(30)


def courir(p, essais=8):
    """La fin de la quête attend que le joueur de chaque console coure (r254) ; tour416.vider ne le fait que pour le premier."""
    for _ in range(essais):
        if Q.registre(p, 254) == 1:
            return
        Q.aller_a(p, 20000.0, 0.0)
        p.touche("keydown", "i")
        p.images(90)
        p.touche("keyup", "i")
        p.images(20)
    raise Panne("r254 absent après la course")


def au_guichet(a, b):
    """Les deux devant le guichet. B fait quelques pas : sa place posée en mémoire ne part au chef que s'il marche."""
    for p, d in ((a, 22), (b, 40)):
        Q.devant(p, Q.cherche(p, "Cloakroom"), d)
    r = [distance(p) for p in (a, b)]
    for x in "ik":
        b.touche("keydown", x)
        b.images(20)
        b.touche("keyup", x)
        b.images(60)
    r += [distance(p) for p in (a, b)]
    print("     distance au chef [A, B] avant les pas", r[:2], "après", r[2:], flush=True)
    return r


def jouer(o):
    e, c = ([int(x) for x in o.ecrans.split(",")] if o.ecrans else [None] * 2), o.coeurs.split(",")
    r = {}
    with Partie(o.gdi, o.nom + "-a", e[0], c[0], serveur=True) as a, Partie(o.gdi, o.nom + "-b", e[1], c[1], chez=a, console=2) as b, \
            ThreadPoolExecutor(2) as t:
        k = Banc(a, b)

        def deux(f, *x):
            return [y.result() for y in [t.submit(f, p, *x) for p in (a, b)]]

        def photos(nom):
            for p in (a, b):
                p.photo(nom)
        try:
            for x in [t.submit(preparer, a, True), t.submit(preparer, b, False)]:
                x.result()
            creer_ep2(a)
            multi.rejoindre(b)
            k.accord("Labo, à deux")
            photos("labo")
            r["avant"] = au_guichet(a, b)
            Q.guichet(a, ["A", "A"])
            a.images(200)
            for i, x in enumerate(o.touches.split(",")):
                a.photo(f"q{i}")
                a.bouton(x, apres=90 if x in "AB" else 20)
            enligne.attendre(a, lambda: all(p.r32(EN_QUETE) and enligne.moi(p) for p in (a, b)), "quête chez les deux", 60)
            deux(lambda p: p.images(500))
            r["quete"] = deux(Q.etat)
            print("     quête", r["quete"], flush=True)
            photos("quete")
            for p in (a, b):
                Q.avancer(p, 14, "intro", une_sur=6)
            k.accord("quête, Labo")
            for f in ETAGES[o.quete]:
                deux(lambda p: enligne.aller(p, f, 500))
                lieu = {p: p.lire(enligne.moi(p) + Q.POS, 12) for p in (a, b)}
                k.accord(f"étage {f}, arrivée")
                photos(f"etage{f}")
                for tour in range(o.tours):
                    r[f"{f}-{tour}"] = []
                    for p in (a, b):
                        r[f"{f}-{tour}"].append(k.coups(p, 4))
                        abri(p, lieu[p])
                    k.accord(f"étage {f}, tour {tour + 1}")
                enligne.aller(b, 0)
                r[f"{f}-sans-B"] = k.coups(a, 3)
                abri(a, lieu[a])
                k.accord(f"étage {f}, B au Labo")
                enligne.aller(b, f)
                k.accord(f"étage {f}, B revenu")
            abri(b, lieu[b])
            r["epsilon"] = Q.vider(a)
            k.accord("Epsilon vaincu")
            photos("tour-vide")
            r["r254_avant"] = deux(Q.registre, 254)
            courir(b)
            r["r254"] = deux(Q.registre, 254)
            print("     r254", r["r254"], flush=True)
            for p in (a, b):
                Q.avancer(p, 3, "fin")
                Q.aller_a(p, 19870.0, 0.0)
                Q.avancer(p, 3, "depart")
            for p in (a, b):
                enligne.attendre(p, lambda: p.r32(visite.ETAGE) == 0 and enligne.moi(p), "retour au Labo")  # noqa: B023
            deux(lambda p: p.images(500))
            for p in (a, b):
                Q.avancer(p, 14, "chef", une_sur=4)
            r["r255"] = deux(Q.registre, 255)                 # quête réussie
            print("     r255", r["r255"], flush=True)
            k.accord("retour au Labo")
            photos("retour")
        except Exception as x:  # noqa: BLE001 — l'état des deux consoles est utile
            r["panne"] = repr(x)
            print("PANNE", repr(x), flush=True)
            for p in (a, b):
                if p.p.poll() is None and p.x.poll() is None:
                    p.photo("panne")
        r["pas"] = k.r
        r["serveur"] = journal(a, r"Error (processing|in client)|Ignored error|not updated|disconnect")[:30]
        print(*r["serveur"], sep="\n")
        (a.d / "resultat.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    ok = "panne" not in r and not any(x["ecarts"] for x in k.r) and r.get("r255") == [1, 1]
    print("RÉUSSI" if ok else "RATÉ", len(k.r), "comparaisons", len(r["serveur"]), "erreurs du serveur")
    return not ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--quete", type=int, default=223, choices=sorted(ETAGES))
    ap.add_argument("--touches", default="A,A,UP,A,A,A,A", help="touches du chef au guichet, une fois tout le monde là")
    ap.add_argument("--tours", type=int, default=2)
    ap.add_argument("--ecrans")
    ap.add_argument("--coeurs", default="4-5,6-7")
    return jouer(ap.parse_args())


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Panne as x:
        sys.exit(f"PANNE {x}")
