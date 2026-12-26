"""Phase 364 (docs/dc/562) : un Telepipe ouvert à un étage, utilisé par deux consoles en ligne, aller et retour.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/telepipe364.py IMAGE.gdi NOM [--etages 1,2,…] [--niveau 1] [--ep1] [--coeurs 4-5,6-7]

A ouvre le Telepipe par la fonction du jeu (TTecLuker_create, celle de Ryuker : le jeu cherche la place ; --niveau 10 : au point donné).
Les deux vont en ville par lui, B revient le premier par le Telepipe de A, puis A : le sien se ferme. À chaque pas, l'état que chaque
console garde de A (étage, 0 : aucun) et l'étage de chacun sont relevés."""
import argparse
import json
import pathlib
import struct
import sys
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import appel_local as L  # noqa: E402
import deux346 as D  # noqa: E402
import enligne  # noqa: E402
import multi  # noqa: E402
import piege  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from tour416 import taches  # noqa: E402
from version import journal  # noqa: E402

CREER, ETAT_PIPE, PROPRIO = 0x8C0B4858, 0x7B8, 0xA0      # TTecLuker_create ; joueur ; TObjLuker, l'appareil de la ville
ETAGE = enligne.ETAGE


def pos(p, o):
    return struct.unpack("<3f", p.lire(o + D.POS, 12))


def garde(p):
    """Étage du Telepipe de A, vu par cette console (joueur 0)."""
    j = p.r32(enligne.JOUEUR)
    return p.r32(j + ETAT_PIPE) >> 16 if j else None


def attendre(p, f, quoi, n=60):
    for _ in range(n):
        if piege.lu(p):
            raise Panne(f"exception pendant : {quoi} : {piege.lu(p)}")
        if f():
            return
        p.images(30)
    raise Panne(f"attente trop longue : {quoi} (étage {p.r32(ETAGE)})")


def prendre(p, lieu, but, quoi):
    """Va sur le Telepipe ou sur l'appareil de la ville et appuie sur A jusqu'au changement d'étage."""
    depart = p.r32(ETAGE)
    for _ in range(12):
        if p.r32(ETAGE) != depart:
            break
        x, y, z = lieu()
        D.aller_sur(p, x, y + 1, z, 20)
        p.bouton("A", apres=40)
    attendre(p, lambda: p.r32(ETAGE) == but and enligne.moi(p) and not p.r32(enligne.DEMANDE), quoi)
    p.arrivees = {}
    p.images(240)


def appareil(p):
    """Position de l'appareil de la ville qui mène au Telepipe de A."""
    attendre(p, lambda: any(p.r32(o + PROPRIO) & 0xFFFF == 0 for o in taches(p, "TObjLuker")), "appareil de la ville")
    return pos(p, next(o for o in taches(p, "TObjLuker") if p.r32(o + PROPRIO) & 0xFFFF == 0))


def essai(a, b, t, etage, niveau):
    r = dict(etage=etage, pas=[])

    def noter(quoi):
        r["pas"].append(dict(quoi=quoi, etages=[p.r32(ETAGE) for p in (a, b)], garde=[garde(p) for p in (a, b)],
                             pipes=[len(taches(p, "TTecLuker")) for p in (a, b)]))
        print("   ", r["pas"][-1], flush=True)
    list(t.map(lambda p: enligne.aller(p, etage), (a, b)))
    j = enligne.moi(a)
    q = pos(a, j)
    L.installer(a)
    L.ecrire(a, L.TAMPON, struct.pack("<8f", *q, 0, *q, 0))
    L.appeler(a, CREER, j, L.TAMPON, L.TAMPON + 16, niveau)
    attendre(a, lambda: garde(a), "ouverture du Telepipe")
    lieu = struct.unpack("<3f", a.lire(j + ETAT_PIPE + 8, 12))
    b.images(60)
    noter("ouvert")
    if etage == r["pas"][0]["garde"][0]:
        a.photo(f"pipe-{etage}")
    prendre(a, lambda: lieu, 0, "A en ville")
    prendre(b, lambda: lieu, 0, "B en ville")
    noter("en ville")
    D.aller_sur(b, *appareil(b), 60)
    b.photo(f"ville-{etage}")                              # la fenêtre nomme la destination
    prendre(b, lambda: appareil(b), etage, "B de retour")
    r["ecart_b"] = round(sum((x - y) ** 2 for x, y in zip(pos(b, enligne.moi(b))[::2], lieu[::2])) ** 0.5)
    noter("B de retour")
    b.photo(f"retour-{etage}")
    prendre(a, lambda: appareil(a), etage, "A de retour")
    r["ecart_a"] = round(sum((x - y) ** 2 for x, y in zip(pos(a, enligne.moi(a))[::2], lieu[::2])) ** 0.5)
    b.images(120)
    noter("A de retour")
    attendu = [([etage] * 2, [etage] * 2), ([0, 0], [etage] * 2), ([0, etage], [etage] * 2), ([etage] * 2, [0, 0])]
    r["ok"] = [(x["etages"], x["garde"]) for x in r["pas"]] == attendu and max(r["ecart_a"], r["ecart_b"]) < 40
    print("OK   " if r["ok"] else "FAUTE", "étage", etage, "écarts", r["ecart_a"], r["ecart_b"], flush=True)
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--etages", default="1,2,3,4,5,6,7,8,9,10,11")
    ap.add_argument("--niveau", type=int, default=1)
    ap.add_argument("--ep1", action="store_true")
    ap.add_argument("--coeurs", default="4-5,6-7")
    o = ap.parse_args()
    c, r, panne = o.coeurs.split(","), [], None
    with Partie(o.gdi, o.nom + "-a", None, c[0], serveur=True) as a, Partie(o.gdi, o.nom + "-b", None, c[1], chez=a, console=2) as b, \
            ThreadPoolExecutor(2) as t:
        try:
            list(t.map(lambda p: D.preparer(p, True, 6000), (a, b)))
            (enligne.creer_partie if o.ep1 else creer_ep2)(a)
            multi.rejoindre(b)
            for e in o.etages.split(","):
                r.append(essai(a, b, t, int(e), o.niveau))
        except Exception as x:  # noqa: BLE001 — l'état des deux consoles est utile
            panne = repr(x)
            print("PANNE", panne, flush=True)
            for p in (a, b):
                if p.p.poll() is None:
                    p.photo("panne")
        s = journal(a, r"Error (processing|in client)|Ignored error")
        (a.d / "resultat.json").write_text(json.dumps(dict(essais=r, panne=panne, serveur=s), indent=1, ensure_ascii=False))
    print(*s[:10], sep="\n")
    ok = not panne and not s and all(x["ok"] for x in r)
    print("RÉUSSI" if ok else "RATÉ", sum(x["ok"] for x in r), "étages sur", len(o.etages.split(",")))
    return not ok


if __name__ == "__main__":
    sys.exit(main())
